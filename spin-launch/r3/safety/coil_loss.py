"""코일 유닛 소실 때 썰매 거동: 옆 이동 + 요(yaw) 2자유도. 힘 지도는 accel/results.json의 2D 간격별 힘을 필요한 힘으로 정규화.
가정: 유닛 전류 지수 감쇠(시정수 tau), 힘 ~ I^1.13(포화 영역, accel/verify), 유닛 사이 자기 결합 무시, 강체."""
import json,numpy as np,sys
from numba import njit
from scipy.optimize import least_squares
R=1000.;V=2100.;M=9800.;L=8.;J=8.0e4;FC=M*V*V/R;PE=1.13
rr=json.load(open('../../accel/results.json'))['iron_map']
g=np.array([[d['gap'],-d['F']] for d in rr if d['kind']=='gap' or(d['kind']=='th' and d['th']==.4)]);g=g[g[:,0].argsort()]
slope=(g[1,1]-g[0,1])/(g[1,0]-g[0,0]);X=np.r_[0,g[:,0],2.];Y=np.r_[g[0,1]-slope*g[0,0],g[:,1],0.];Y=Y/np.interp(.05,X,Y)
@njit(cache=True)
def phi(q,X,Y): return np.interp(q,X,Y)
def static(N,g0,lost,boost=1.,gmin=.012,U=0.):
    """힘과 모멘트가 모두 맞는 정적 평형(간격, 요). U=정상 유닛이 낼 수 있는 제어력 합 [N], 부족분에만 사용"""
    y=(np.arange(N)+.5)/N*L-L/2;w=np.full(N,FC/N/np.interp(g0,X,Y));w[list(lost)]=0;w=w*boost**PE
    f=lambda p:[(np.sum(w*np.interp(p[0]+p[1]*y,X,Y))-FC)/FC,np.sum(w*np.interp(p[0]+p[1]*y,X,Y)*y)/FC/L]
    s=least_squares(f,[.03,0],bounds=([0.,-.02],[.2,.02]));p=s.x;ok=np.abs(s.fun).max()<2e-3
    e=min(p[0]-p[1]*4,p[0]+p[1]*4);return dict(balance=bool(ok),gap_mid_mm=p[0]*1e3,gap_end_min_mm=e*1e3)
@njit(cache=True)
def sim(N,g0,lost,tau,boost,tb,umax,track,ds,X,Y,T,dt=1e-5,delay=.5e-3,lag=.5e-3,wc=1.6,stop_out=.15,stop_in=.005,tl=.3):
    y=np.zeros(N)
    for k in range(N): y[k]=(k+.5)/N*L-L/2
    f0=FC/N/phi(np.array([g0]),X,Y)[0];kn=FC*(phi(np.array([g0-.01]),X,Y)[0]-phi(np.array([g0+.01]),X,Y)[0])/.02/phi(np.array([g0]),X,Y)[0]
    w=np.sqrt(kn/M);kp=kn*(1+wc*wc);kd=2*.8*wc*w*M
    kt=kn*np.sum(y*y)/N;wt=np.sqrt(kt/J);kpt=kt*(1+wc*wc);kdt=2*.8*wc*wt*J
    n=int(T/dt);nd=int(delay/dt);x=vx=th=vt=0.;u=np.zeros(N);hx=np.zeros(n);ht=np.zeros(n);H=np.zeros((n//20,3));rx=rt=0.;px=pt=dx=dth=0.;gg=np.zeros(N)
    for i in range(n):
        t=i*dt;s0=t*V
        yy=np.zeros(N)
        for k in range(N):
            q=(s0+y[k]+8)/ds;j=int(q);yy[k]=track[j]+(q-j)*(track[j+1]-track[j]);gg[k]=g0+x+th*y[k]-yy[k]
        hx[i]=gg.mean()-g0;ht[i]=np.sum((gg-gg.mean())*y)/np.sum(y*y)
        ex=hx[max(i-nd,0)];et=ht[max(i-nd,0)]
        if i%10==0:
            dx=.7*dx+.3*(ex-px)/(10*dt);px=ex;dth=.7*dth+.3*(et-pt)/(10*dt);pt=et
        dec=np.exp(-max(t-tl,0)/tau);bo=1+(boost-1)*(1-np.exp(-max(t-tl-.01,0)/tb))
        rx+=np.sum(u)/kn*dt*8;rt+=np.sum(u*y)/kt*dt*8
        cf=-(kp*(ex-rx)+kd*dx);cm=-(kpt*(et-rt)+kdt*dth)
        FF=MM=0.;ph=phi(gg,X,Y)
        for k in range(N):
            a=dec if lost[k] else 1.
            c=min(max(cf/N+cm*y[k]/np.sum(y*y),-umax/N),umax/N)*(dec if lost[k] else 1.);u[k]+=(c-u[k])*dt/lag
            ff=-f0*(a if lost[k] else bo)**PE*ph[k]+u[k];FF+=ff;MM+=ff*y[k]
        ax=(FC+FF)/M;vx+=ax*dt;x+=vx*dt;vt+=MM/J*dt;th+=vt*dt
        if i%20==0: H[i//20,0]=gg.mean();H[i//20,1]=gg[0]-0;H[i//20,2]=gg[-1]
        if gg.min()<stop_in or gg.max()>stop_out: return 0,t,H[:i//20],(vx+vt*4 if gg.max()>stop_out else vx-abs(vt)*4)
    return 1,T,H,vx
def track(rms=1e-3,step=3e-4,seed=1,T=1.6,ds=.21):
    rng=np.random.default_rng(seed);N=int(V*T/ds)+200;f=np.fft.rfftfreq(N,ds);S=np.where((f>1/200)&(f<1/2),1/np.maximum(f,1e-9),0)
    y=np.fft.irfft(S*np.exp(2j*np.pi*rng.random(len(f))),N);y*=rms/y.std();return y+np.repeat(rng.normal(0,step,N//29+1),29)[:N],ds
if __name__=='__main__':
    tr,ds=track();out=[]
    for N in (8,12,16):
        for g0 in (.05,.065,.08):
            for nl in (1,2,3):
                for bst in (1.,1.1):
                    for um in (4e6,8e6):
                        lost=np.zeros(N,bool);lost[:nl]=True
                        # 최악: 앞 끝에서 이웃한 유닛
                        ok,t,H,v=sim(N,g0,lost,.3,bst,.3,um,tr,ds,X,Y,1.4)
                        # 가운데 소실
                        lm=np.zeros(N,bool);m=(N-nl)//2;lm[m:m+nl]=True
                        ok2,t2,H2,v2=sim(N,g0,lm,.3,bst,.3,um,tr,ds,X,Y,1.4)
                        out.append(dict(N=N,g0_mm=g0*1e3,lost=nl,boost=bst,umax_MN=um/1e6,end_ok=int(ok),end_min_gap=float(H[1500:].min()*1e3) if ok else None,end_t_ms=(t-.3)*1e3,mid_ok=int(ok2),mid_min_gap=float(H2[1500:].min()*1e3) if ok2 else None,mid_t_ms=(t2-.3)*1e3,static_end=static(N,g0,range(nl),bst),static_mid=static(N,g0,range(m,m+nl),bst)))
    json.dump(out,open('coil_loss.json','w'),indent=1,default=float)
    print('norm map',np.round(np.interp([0,.01,.02,.03,.05,.065,.08,.1,.12],X,Y),3))
    print('N g0 lost boost umax | end ok/gap/t | mid ok/gap/t | static end, mid')
    for o in out: print(o['N'],int(o['g0_mm']),o['lost'],o['boost'],int(o['umax_MN']),'|',o['end_ok'],o['end_min_gap'] and round(o['end_min_gap']),round(o['end_t_ms']),'|',o['mid_ok'],o['mid_min_gap'] and round(o['mid_min_gap']),round(o['mid_t_ms']),'|',o['static_end']['balance'],round(o['static_end']['gap_end_min_mm']),o['static_mid']['balance'],round(o['static_mid']['gap_mid_mm']))
    # 전부 소실: 바깥 정지면까지 거리별 도달 시간과 충돌 속도
    for so in (.07,.09,.15,1.0):
        for tau in (.1,.3,1.):
            a=sim(8,.05,np.ones(8,bool),tau,1.,.3,4e6,tr,ds,X,Y,1.4,1e-5,.5e-3,.5e-3,1.6,so);print('total loss: outer stop at gap',so,'tau',tau,'ok',a[0],'t ms',round((a[1]-.3)*1e3,1),'v_perp',round(a[3],1))
