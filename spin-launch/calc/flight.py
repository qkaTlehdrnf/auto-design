"""비회전 구형 지구 2D 궤도 진입 시뮬레이션과 페이로드 최적화.
목표: 500 km 원궤도, 관성속도 7613 m/s + 60 m/s (한국 위도에서 SSO로 갈 때 지구 자전 손해분, 대략값).
2단 고체급(Isp 진공 285/290 s, 단별 구조비 0.12/0.13). 궤도 진입 뒤 남는 단은 분리."""
import numpy as np, json, sys
from numba import njit
from scipy.optimize import differential_evolution, minimize
MU=3.986004e14; RE=6371e3; G0=9.80665
@njit(cache=True)
def atm(h):
    if h<0: h=0.
    H=h*RE/(RE+h)
    hb=(0.,11e3,20e3,32e3,47e3,51e3,71e3,84852.); Tb=(288.15,216.65,216.65,228.65,270.65,270.65,214.65,186.95)
    L=(-.0065,0.,.001,.0028,0.,-.0028,-.002,0.); Pb=(101325.,22632.1,5474.89,868.02,110.91,66.939,3.9564,.3734)
    i=0
    for k in range(8):
        if H>=hb[k]: i=k
    T=Tb[i]+L[i]*(H-hb[i])
    P=Pb[i]*np.exp(-0.0341632*(H-hb[i])/Tb[i]) if L[i]==0 else Pb[i]*(Tb[i]/T)**(0.0341632/L[i])
    return P/(287.053*T), (1.4*287.053*T)**.5
@njit(cache=True)
def cd(M):
    if M<0.9: return .15
    if M<1.2: return .15+(M-.9)/.3*.2
    return .09+.26*np.exp(-(M-1.2)/1.6)   # 가는 원뿔(세장비 약 4), 꼬리 항력 포함 추정
@njit(cache=True)
def deriv(s,T,th,A):
    x,y,vx,vy,m=s; r=(x*x+y*y)**.5; v=(vx*vx+vy*vy)**.5
    rho,c=atm(r-RE); q=.5*rho*v*v; Dg=q*A*cd(v/c)
    ux,uy=y/r,-x/r          # 동쪽(진행) 단위벡터
    wx,wy=x/r,y/r
    tx=np.cos(th)*ux+np.sin(th)*wx; ty=np.cos(th)*uy+np.sin(th)*wy
    g=MU/r**3
    return np.array([vx,vy,-g*x+(T*tx-Dg*vx/v)/m,-g*y+(T*ty-Dg*vy/v)/m,0.])
@njit(cache=True)
def seg(s,t,dur,T,mdot,th0,th1,A,dt,log,n):
    k=max(1,int(np.ceil(dur/dt))); h=dur/k
    for i in range(k):
        f=i/k; a0=th0+(th1-th0)*f; a1=th0+(th1-th0)*(i+.5)/k; a2=th0+(th1-th0)*(i+1)/k
        k1=deriv(s,T,a0,A); k2=deriv(s+h/2*k1,T,a1,A); k3=deriv(s+h/2*k2,T,a1,A); k4=deriv(s+h*k3,T,a2,A)
        s=s+h/6*(k1+2*k2+2*k3+k4); s[4]-=mdot*h; t+=h
        if n<log.shape[0]:
            log[n,0]=t; log[n,1:6]=s; log[n,6]=T; n+=1
        if (s[0]**2+s[1]**2)**.5<RE: break
    return s,t,n
@njit(cache=True)
def fly(p,m0,v0,h0,A,mp,log):
    ang,tign,a1,a2,tco,b1,b2,f1=p
    e1,e2,I1,I2,tb1,tb2=.12,.13,285.,290.,60.,80.
    ms1=f1*m0; m2=m0-ms1; ms2=m2-mp
    s=np.array([0.,RE+h0,v0*np.cos(ang),v0*np.sin(ang),m0]); n=0;t=0.
    s,t,n=seg(s,t,tign,0.,0.,0.,0.,A,.25,log,n)
    pr=ms1*(1-e1); md=pr/tb1
    s,t,n=seg(s,t,tb1,md*I1*G0,md,a1,a2,A,1.,log,n); s[4]=m2
    s,t,n=seg(s,t,tco,0.,0.,0.,0.,A,2.,log,n)
    pr=ms2*(1-e2); md=pr/tb2
    s,t,n=seg(s,t,tb2,md*I2*G0,md,b1,b2,A,1.,log,n)
    r=(s[0]**2+s[1]**2)**.5; vr=(s[0]*s[2]+s[1]*s[3])/r; vt=(s[2]*s[1]-s[3]*s[0])/r
    return r-RE,vr,vt,n
VT=7613.+60.
B=[(np.radians(15),np.radians(75)),(15,200),(-.5,1.2),(-.8,1.),(0,400),(-.8,.8),(-1,.6),(.5,.9)]
def solve(m0=5000.,v0=2100.,h0=600.,D=.8,seed=1,amax=None,quick=False):
    A=np.pi*D*D/4; log=np.zeros((1,7))
    bd=[list(b) for b in B]+[[5.,700.*m0/5000]]
    if amax: bd[0][1]=np.radians(amax)
    lo=np.array([b[0] for b in bd]);hi=np.array([b[1] for b in bd])
    def cost(q):
        if np.any(q<lo) or np.any(q>hi): return 1e3   # 경계 밖 금지
        h,vr,vt,_=fly(q[:8],m0,v0,h0,A,q[8],log)
        if not np.isfinite(h+vr+vt): return 1e3
        e=abs(h-5e5)/5e3+abs(vr)/20+abs(vt-VT)/20
        return -q[8]/50*(5000/m0)+3*max(0,e-.05)
    r=differential_evolution(cost,bd,maxiter=500 if quick else 900,popsize=14,seed=seed,tol=1e-9,polish=False)
    r2=minimize(cost,r.x,method='Nelder-Mead',options=dict(maxiter=20000,maxfev=20000,xatol=1e-7,fatol=1e-7))
    q=r2.x if r2.fun<r.fun else r.x
    log=np.zeros((6000,7)); h,vr,vt,n=fly(q[:8],m0,v0,h0,A,q[8],log)
    return q,(h,vr,vt),log[:n]
def job(a):
    v0,m0,D,amax,seed=a; q,e,l=solve(m0,v0,600.,D,seed,amax,True); return a,q.tolist(),e
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    np.random.seed(0); solve(m0=5000.,quick=True) if False else None
    cases=[(2100.,30.)]*6+[(1500.,30.)]*3+[(2700.,30.)]*3+[(2100.,45.)]*3
    jobs=[(v,5000.,.8,a,s+1) for s,(v,a) in enumerate(cases)]
    best={}
    with ProcessPoolExecutor(4) as ex:
        for a,q,e in ex.map(job,jobs):
            k='v%d_a%d'%(a[0],a[3]); ok=abs(e[0]-5e5)<1000 and abs(e[1])<5 and abs(e[2]-VT)<5
            print(k,'mp=%.0f'%q[8],ok,flush=True)
            if ok and (k not in best or q[8]>best[k]['q'][8]): best[k]=dict(v0=a[0],q=q,err=e)
    json.dump(best,open('flight_best.json','w'),indent=1,default=float)
    q=np.array(best['v2100_a30']['q']); log=np.zeros((6000,7)); fly(q[:8],5000.,2100.,600.,np.pi*.16,q[8],log)
    log=log[log[:,0]>0]; np.savetxt('traj.csv',log,delimiter=',',header='t,x,y,vx,vy,m,T')
    r=np.hypot(log[:,1],log[:,2]); v=np.hypot(log[:,3],log[:,4]); rho=np.array([atm(h)[0] for h in r-RE])
    qd=.5*rho*v*v; qs=1.74e-4*np.sqrt(rho/.05)*v**3
    print('maxq MPa',qd[:200].max()/1e6,'정체점 열유속 MW/m2',qs[:200].max()/1e6,'열부하 MJ/m2',np.trapezoid(qs,log[:,0])/1e6)
    i=np.argmax(log[:,6]>0); print('점화 t h v',log[i,0],r[i]-RE,v[i],'params',np.round(q,3),'ang',np.degrees(q[0]))
