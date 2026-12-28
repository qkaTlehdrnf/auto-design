"""유닛별 소실 비율과 시점을 따로 주는 판. (a) 끝 유닛 소실 + 대칭 짝 끄기, (b) 전체 길이 겹침 회로(요 모멘트 없음)."""
import json,numpy as np
from numba import njit
from coil_loss import *
@njit(cache=True)
def sim2(N,g0,frac,t0,tau,umax,track,ds,X,Y,T=1.4,dt=1e-5,delay=.5e-3,lag=.5e-3,wc=1.6,smin=.005,smax=.15):
    y=np.zeros(N)
    for k in range(N): y[k]=(k+.5)/N*L-L/2
    p0=phi(np.array([g0]),X,Y)[0];f0=FC/N/p0;kn=FC*(phi(np.array([g0-.01]),X,Y)[0]-phi(np.array([g0+.01]),X,Y)[0])/.02/p0
    w=np.sqrt(kn/M);kp=kn*(1+wc*wc);kd=2*.8*wc*w*M;kt=kn*np.sum(y*y)/N;wt=np.sqrt(kt/J);kpt=kt*(1+wc*wc);kdt=2*.8*wc*wt*J
    n=int(T/dt);nd=int(delay/dt);x=vx=th=vt=0.;u=np.zeros(N);hx=np.zeros(n);ht=np.zeros(n);H=np.zeros((n//20,3));rx=rt=0.;px=pt=dx=dth=0.;gg=np.zeros(N);a=np.ones(N);am=0.
    for i in range(n):
        t=i*dt
        for k in range(N):
            q=(t*V+y[k]+8)/ds;j=int(q);gg[k]=g0+x+th*y[k]-(track[j]+(q-j)*(track[j+1]-track[j]))
            a[k]=1-frac[k]*(1-np.exp(-max(t-t0[k],0)/tau))
        hx[i]=gg.mean()-g0;ht[i]=np.sum((gg-gg.mean())*y)/np.sum(y*y);ex=hx[max(i-nd,0)];et=ht[max(i-nd,0)]
        if i%10==0:
            dx=.7*dx+.3*(ex-px)/(10*dt);px=ex;dth=.7*dth+.3*(et-pt)/(10*dt);pt=et
        rx+=np.sum(u)/kn*dt*8;rt+=np.sum(u*y)/kt*dt*8;cf=-(kp*(ex-rx)+kd*dx);cm=-(kpt*(et-rt)+kdt*dth);ph=phi(gg,X,Y);FF=MM=0.
        for k in range(N):
            c=min(max(cf/N+cm*y[k]/np.sum(y*y),-umax/N),umax/N)*a[k];u[k]+=(c-u[k])*dt/lag;ff=-f0*a[k]**PE*ph[k]+u[k];FF+=ff;MM+=ff*y[k]
        ac=(FC+FF)/M;vx+=ac*dt;x+=vx*dt;vt+=MM/J*dt;th+=vt*dt
        if i%20==0: H[i//20,0]=gg.mean();H[i//20,1]=gg.min();H[i//20,2]=gg.max()
        if gg.min()<smin or gg.max()>smax: return 0,t,H[:i//20]
    return 1,T,H
def run(N,g0,frac,t0,um,tau=.3,seeds=(1,2,3)):
    r=[]
    for s in seeds:
        tr,ds=track(seed=s);ok,t,H=sim2(N,g0,frac,t0,tau,um,tr,ds,X,Y);r.append((ok,H[1500:,1].min()*1e3 if ok else 0,(t-.3)*1e3,H))
    ok=min(q[0] for q in r);return dict(ok=int(ok),min_gap_mm=min(q[1] for q in r) if ok else None,fail_ms=None if ok else min(q[2] for q in r if not q[0])),r[0][3]
if __name__=='__main__':
    out=[]
    for N in (8,12,16):
        for g0 in (.05,.065):
            for nl in (1,2):
                for lagp in (.005,.02,.05):
                    f=np.zeros(N);t0=np.full(N,.3);f[:nl]=1;f[N-nl:]=1;t0[N-nl:]=.3+lagp
                    for tau in (.1,.3): o,_=run(N,g0,f,t0,8e6,tau);out.append(dict(kind='대칭 짝 끄기',N=N,g0=g0*1e3,lost=nl,partner_lag_ms=lagp*1e3,tau=tau,**o));print(out[-1],flush=True)
    for Nc in (8,12,16):
        for g0 in (.05,.065):
            for nl in (1,2,3):
                for tau in (.1,.3): o,_=run(8,g0,np.full(8,nl/Nc),np.full(8,.3),8e6,tau);out.append(dict(kind='전체 길이 겹침 회로',N=Nc,g0=g0*1e3,lost=nl,tau=tau,**o));print(out[-1],flush=True)
    json.dump(out,open('coil_loss2.json','w'),indent=1,ensure_ascii=False,default=float)
