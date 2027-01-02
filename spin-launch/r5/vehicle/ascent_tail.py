"""궤도 진입 최적화 r1. 관성 궤도면 안의 2D 운동 + 회전 대기(면 밖 바람 포함한 상대속도로 항력 계산).
SSO 500 km(경사 97.4도), 북위 34도, 방출각 30도, 방출 고도 600 m. 단일 사격법 + SLSQP + 다중 시작점.
가정: 단순 2단, 페어링 80 kg(1단 연소 뒤 분리), 받음각 하중 q*alpha 제한. 유도 법칙은 다루지 않음(자세는 직선 함수)."""
import numpy as np
from numba import njit
from scipy.optimize import minimize
MU=3.986004e14; RE=6371e3; G0=9.80665; WE=7.292115e-5
LAT=np.radians(34); INC=np.radians(97.4); HT=5e5
SA=np.cos(INC)/np.cos(LAT)                 # 궤도면 진행방향의 동쪽 성분
UE=WE*RE*np.cos(LAT); WIN=UE*SA; WX=UE*np.sqrt(1-SA*SA)  # 대기 속도: 면 안, 면 밖
VC=np.sqrt(MU/(RE+HT)); FAIR=float(__import__('os').environ.get('FAIR',80))
FEA=__import__('os').environ.get('FEA')   # '1단 구조,2단 구조' kg (추진제 3672/515 kg 기준, 길이에 따라 0.037/0.03 kg/kg)
def efea(ms,ms0,mp0,k):
    mp=(ms-ms0+k*mp0)/(1+k);return 1-mp/ms
TAILM=np.array([float(__import__("os").environ.get("TAILM",0))]); CDT=np.array([float(__import__("os").environ.get("CDT",0))]); QA_MAX=200e3                               # Pa*deg
TB1,TB2=60.,80.; H0=float(__import__("os").environ.get("H0",600)); D=.8; A=np.pi*D*D/4
@njit
def atm(h):
    h=max(h,0.); H=h*RE/(RE+h)
    hb=(0.,11e3,20e3,32e3,47e3,51e3,71e3,84852.); Tb=(288.15,216.65,216.65,228.65,270.65,270.65,214.65,186.95)
    L=(-.0065,0.,.001,.0028,0.,-.0028,-.002,0.); Pb=(101325.,22632.1,5474.89,868.02,110.91,66.939,3.9564,.3734)
    i=0
    for k in range(8):
        if H>=hb[k]: i=k
    T=Tb[i]+L[i]*(H-hb[i])
    P=Pb[i]*np.exp(-0.0341632*(H-hb[i])/Tb[i]) if L[i]==0 else Pb[i]*(Tb[i]/T)**(0.0341632/L[i])
    return P/(287.053*T),(1.4*287.053*T)**.5
@njit
def cd(M):
    if M<.9: return .15
    if M<1.2: return .15+(M-.9)/.3*.2
    return .09+.26*np.exp(-(M-1.2)/1.6)
@njit
def aero(s,kd):
    r=(s[0]**2+s[1]**2)**.5; ux=s[1]/r; uy=-s[0]/r
    a=r/RE; vx=s[2]-WIN*a*ux; vy=s[3]-WIN*a*uy; vz=-WX*a
    v=(vx*vx+vy*vy+vz*vz)**.5; rho,c=atm(r-RE)
    M=v/c; tail=kd>50.; k=kd-100. if tail else kd   # kd>50: 꼬리 치마 전개 상태 표시
    C=k*(cd(M)+(CDT[0] if tail else 0.)); return .5*rho*v*v,v,vx,vy,C,rho,r
@njit
def f(s,T,th,kd):
    q,v,vx,vy,C,rho,r=aero(s,kd); ux=s[1]/r; uy=-s[0]/r; wx=s[0]/r; wy=s[1]/r; g=MU/r**3
    tx=np.cos(th)*ux+np.sin(th)*wx; ty=np.cos(th)*uy+np.sin(th)*wy
    return np.array([s[2],s[3],-g*s[0]+(T*tx-q*A*C*vx/v)/s[4],-g*s[1]+(T*ty-q*A*C*vy/v)/s[4],0.])
@njit
def seg(s,dur,T,md,a,b,k,kd,log,n,t):
    h=dur/k; qam=0.
    for i in range(k):
        t0=a+(b-a)*i/k; t1=a+(b-a)*(i+.5)/k; t2=a+(b-a)*(i+1)/k
        if T>0:
            q,v,vx,vy,C,rho,r=aero(s,kd); th=np.arctan2(vx*s[0]/r+vy*s[1]/r,vx*s[1]/r-vy*s[0]/r)
            qam=max(qam,q*abs(np.degrees(t0-th)))
        k1=f(s,T,t0,kd); s2=s+h/2*k1; s2[4]-=md*h/2; k2=f(s2,T,t1,kd); s3=s+h/2*k2; s3[4]-=md*h/2; k3=f(s3,T,t1,kd)
        s4=s+h*k3; s4[4]-=md*h; k4=f(s4,T,t2,kd)
        s=s+h/6*(k1+2*k2+2*k3+k4); s[4]-=md*h; t+=h
        if n<log.shape[0]:
            log[n,0]=t; log[n,1:6]=s; log[n,6]=T; n+=1
    return s,qam,n,t
@njit
def fly(p,mp,ms1,ms2t,vrel,ang,e1,e2,I1,I2,kd,log):
    """ms1: 1단 총질량, ms2t: 2단 총질량(페이로드/페어링 제외)"""
    tign,a1,a2,tco,b1,b2=p
    # 상대속도 vrel, 고각 ang, 수평 관성속도가 궤도면 안에 오도록 방위 선택
    vh=vrel*np.cos(ang); Vh=WIN+(max(vh*vh-WX*WX,0.))**.5
    s=np.array([0.,RE+H0,Vh,vrel*np.sin(ang),ms1+ms2t+mp+FAIR]); n=0; t=0.
    s[4]+=TAILM[0]; s,_,n,t=seg(s,tign,0.,0.,0.,0.,120,kd+100.,log,n,t); s[4]-=TAILM[0]
    md=ms1*(1-e1)/TB1; s,qa,n,t=seg(s,TB1,md*I1*G0,md,a1,a2,60,kd,log,n,t); s[4]=ms2t+mp
    bo=s.copy()
    s,_,n,t=seg(s,tco,0.,0.,0.,0.,100,kd,log,n,t)
    md=ms2t*(1-e2)/TB2; s,_,n,t=seg(s,TB2,md*I2*G0,md,b1,b2,60,kd,log,n,t)
    r=(s[0]**2+s[1]**2)**.5; vr=(s[0]*s[2]+s[1]*s[3])/r; vt=(s[2]*s[1]-s[3]*s[0])/r
    return np.array([(r-RE-HT)/1e4,vr/50,(vt-VC)/50,qa/QA_MAX]),n,bo
SC=np.array([50.,1,1,200,1,1,100,1.]); LB=np.array([5,-.3,-.5,0,-.8,-1.,5,.6]); UB=np.array([250,1.4,1.2,500,1.2,1.,600,.92])
L0=np.zeros((0,7))
def optimize_(m0=5000.,v=2100.,ang=30.,e=.12,I1=285.,I2=290.,kd=1.,seeds=24,warm=None,fixed=None,rng=0,jit=0,e1=None,e2=None):
    """변수: 자세 6개 + 페이로드 + 1단 비율. fixed=(ms1,ms2t)면 기체 고정, 페이로드만 변함."""
    e1=e if e1 is None else e1; e2=e+.01 if e2 is None else e2; an=np.radians(ang)
    def F(z):
        x=z*SC
        if fixed is None: mm=m0-TAILM[0]; ms1=x[7]*mm; ms2=mm-ms1-FAIR-x[6]
        else: ms1,ms2=fixed
        if FEA:
            A,B_=map(float,FEA.split(','));return fly(x[:6],x[6],ms1,ms2,v,an,efea(ms1,A,3672.,.037)*(e1/e),efea(ms2,B_,515.,.03)*(e2/(e+.01)),I1,I2,kd,L0)[0]
        return fly(x[:6],x[6],ms1,ms2,v,an,e1,e2,I1,I2,kd,L0)[0]
    N=8 if fixed is None else 7
    F0=F; cache={}
    def F(z):
        k=z.tobytes()
        if k not in cache:
            if len(cache)>64: cache.clear()
            cache[k]=F0(z)
        return cache[k]
    full=lambda z: z if N==8 else np.r_[z,.8]
    cons=[dict(type='eq',fun=lambda z:F(full(z))[:3]),dict(type='ineq',fun=lambda z:1-F(full(z))[3])]
    R=np.random.default_rng(rng); bnd=list(zip((LB/SC)[:N],(UB/SC)[:N])); out=[]
    base=np.array([60,.4,.2,200,.1,0,100,.8])
    st=[np.clip(warm*(1+j*R.normal(size=8)),LB,UB)[:N]/SC[:N] for j in ([0.] +[.03]*jit)] if warm is not None else [np.clip(base+R.normal(size=8)*np.array([35,.25,.25,110,.2,.2,40,.05]),LB,UB)[:N]/SC[:N] for _ in range(seeds)]
    for z0 in st:
        try: r=minimize(lambda z:-z[6],z0,method='SLSQP',bounds=bnd,constraints=cons,options=dict(maxiter=200,ftol=1e-7))
        except Exception: continue
        g=F(full(r.x))
        if np.all(np.isfinite(g)) and np.abs(g[:3]).max()<2e-3 and g[3]<1.002: out.append((r.x[6]*SC[6],full(r.x)*SC))
    out.sort(key=lambda o:-o[0]); return out
