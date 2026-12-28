"""링 주행 중 간격 제어기 고장. 간격 x와 요 psi 2자유도 강체, 표준 레일. SI.
앞뒤 두 자리에 각각 독립 채널 N개, 전체 제어력 합 UT. 한 채널 고장을 TI초 뒤 떼어 낸다(9는 못 알아챔).
고장: 0 꺼짐, 1 바깥으로 최대, 2 안쪽으로 최대, 3 반대 지령, 4 앞자리 간격 센서 멈춤(다수결 없음), 5 제어 전원 전체 상실
nl: 고장과 같은 순간에 잃는 코일 회로 수(12개 중), tau: 전류가 줄어드는 시정수"""
import numpy as np, json, sys
from numba import njit, prange, set_num_threads
set_num_threads(4)
M=11130.;R=1200.;LAM=.196;PE=1.6;LS=2.7   # PE: 자기력이 전류의 몇 제곱에 비례하는지(가정)
@njit
def sim(seed,V,N,UT,fk,TI,nl,tau,T):
    np.random.seed(seed);dt=2e-5;FC=M*V*V/R;J=71e3*(1+.2*(2*np.random.rand()-1));ys=(np.arange(8)+.5)-4
    ub=UT/2/N;x=5e-4*np.random.randn();vx=0.;p=0.;w=0.;act=np.zeros((2,N));ie=np.zeros(2);nd=25
    B=np.zeros((nd+1,4));t0=.15+.05*np.random.rand();n=int((t0+T)/dt);nh=int(8./(V*dt))+3;H=np.zeros(nh)
    ar=np.exp(-V*dt/5.);ea=np.sqrt(1-ar*ar);cor=1+.01*np.random.randn();fr=0.;fv=0.;mx=0.;sat=0;r=np.zeros(4)
    for k in range(n):
        t=k*dt;flt=t>=t0 and t<t0+TI;iso=t>=t0+TI
        H[k%nh]=H[(k-1)%nh]*ar+5e-4*ea*np.random.randn()
        a=1.
        if nl>0 and t>=t0: a=1-nl/12.*(1-np.exp(-(t-t0)/tau))
        F=0.;Mz=0.
        for j in range(8):
            lag=int((4-ys[j])/(V*dt));g=x-p*ys[j]-(H[(k-lag)%nh] if lag<=k else 0.)
            f=-FC/8*cor*a**PE*np.exp(-g/LAM);F+=f;Mz-=ys[j]*f
        B[k%(nd+1),0]=x-p*LS+1e-4*np.random.randn();B[k%(nd+1),1]=x+p*LS+1e-4*np.random.randn()
        B[k%(nd+1),2]=vx-w*LS+.02*np.random.randn();B[k%(nd+1),3]=vx+w*LS+.02*np.random.randn()
        for q in range(4): r[q]=B[(k+1)%(nd+1),q] if k>nd else 0.
        if fk==4:
            if flt: r[0]=fr;r[2]=fv
            else: fr=r[0];fv=r[2]
        S=0.;D=0.
        for h in range(2):
            ie[h]+=r[h]*dt;lim=3e9*abs(ie[h])
            if lim>UT/2: ie[h]=np.sign(ie[h])*UT/2/3e9
            c=-265e6*r[h]-1.35e6*r[2+h]-3e9*ie[h];na=N-1 if (iso and h==0 and fk<4) else N;tot=0.
            for m in range(N):
                u=min(max(c/na,-ub),ub) if na>0 else 0.
                if h==0 and m==0 and fk<4:
                    if flt: u=0. if fk==0 else (ub if fk==1 else (-ub if fk==2 else -u))
                    if iso: u=0.
                if fk==5 and t>=t0: u=0.
                act[h,m]+=dt/3e-4*(u-act[h,m]);tot+=act[h,m]
            S+=tot;D+=(-LS*tot if h==0 else LS*tot)
        vx+=(FC+F+S)/M*dt;w+=(Mz+D)/J*dt;x+=vx*dt;p+=w*dt
        e=max(abs(x-4*p),abs(x+4*p));mx=max(mx,e)
        if e>.060: return 1.,t-t0,e
    return 0.,T,mx
@njit(parallel=True)
def many(n,V,N,UT,fk,TI,nl,tau,T):
    o=np.zeros((n,3))
    for i in prange(n): o[i]=np.array(sim(1000+i,V,N,UT,fk,TI,nl,tau,T))
    return o
def go(n,V,N,UT,fk,TI,nl=0,tau=.3,T=1.):
    o=many(n,V,N,UT,fk,TI,nl,tau,T);b=o[:,0]>0;ok=o[~b,2]
    d=dict(V=V,N=N,UT_MN=UT/1e6,fault=fk,TI_ms=TI*1e3 if TI<9 else 'never',lost=nl,tau=tau,n=n,fail=int(b.sum()),t_touch_min_ms=float(o[b,1].min()*1e3) if b.any() else None,move_max_mm=float(ok.max()*1e3) if len(ok) else None)
    out.append(d);return d
if __name__=='__main__':
    out=[];P=lambda *a:print(*a,flush=True);n=500;c=lambda d:'%d%s'%(d['fail'],'' if d['move_max_mm'] is None else '(%.0f)'%d['move_max_mm'])
    P('정상',[go(n,2100.,N,12e6,0,9.) if 0 else c(go(n,2100.,N,12e6,9,0.)) for N in(2,3,4)])
    for V in(700.,1400.,2100.): P('전원 상실 V',V,go(n,V,2,12e6,5,0.)['t_touch_min_ms'])
    for V in(2100.,1400.):
      for N in(2,3,4):
        for f in(0,1,2,3): P('V',V,'N',N,'고장',f,{('%g'%(t*1e3)):c(go(n,V,N,12e6,f,t)) for t in(.001,.002,.003,.005,.01,.02,.05,9.)})
      P('센서 멈춤',V,{('%g'%(t*1e3)):c(go(n,V,4,12e6,4,t)) for t in(.001,.002,.003,.005,.01,.02,.05,9.)})
    json.dump(out,open('gapctl.json','w'),indent=0,ensure_ascii=False)
