"""5자유도(x 간격, z, 롤, 피치, 요) 독립 동역학. 썰매를 y 8개 띠로 나눠 띠마다 레일 단면(d)과 위치가 다름. SI."""
import numpy as np, json, sys
from numba import njit, prange, set_num_threads
import glob
import os
P='./'
FK=int(os.environ.get('FK','0'))   # 0 꺼짐, 1 위로 최대로 붙음, 2 아래로 최대로 붙음, 3 반대 지령, 4 높이 센서 값이 멈춤
TI=float(os.environ.get('TI','0')) # 고장 난 한 벌을 떼어 내고 나머지 한 벌이 넘겨받을 때까지 걸리는 시간 [s]
def load(g):
    r=json.load(open(P+'map_full_%g.json'%g)); Z=np.array([q['z'] for q in r]); R=np.array([q['rows'] for q in r]) # z,case,(d,r,I,Fx,Fz,My)
    F=R[:,:,3:]; zz=np.concatenate([Z,2.5-Z[-2::-1]]); out=np.zeros((len(zz),4,3))
    # case: 0 기준, 1 dx-25, 2 dx+30, 3 롤 5mrad. 위쪽은 거울 대칭(Fz, My 부호 반대, 롤 반대)
    n=len(Z); f=F[:,:4].copy()
    f[-1,:3,1]=0; f[-1,:3,2]=0
    out[:n]=f; m=f[-2::-1].copy(); m[:,:3,1:]*=-1
    base=f[-2::-1,0]; dr=f[-2::-1,3]-base; b2=base.copy(); b2[:,1:]*=-1
    m[:,3,0]=b2[:,0]-dr[:,0]; m[:,3,1]=b2[:,1]+dr[:,1]; m[:,3,2]=b2[:,2]+dr[:,2]
    out[n:]=m; expo=np.log(F[:,0,0]/F[:,4,0])/np.log(1.9/1.65)
    return zz,out,expo.mean()
zz,M0,e0=load(0); _,M24,e24=load(24)
zg=np.linspace(-.45,2.95,69); G=np.zeros((2,69,4,3))
for k,M in enumerate((M0,M24)):
    for a in range(4):
        for b in range(3): G[k,:,a,b]=np.interp(zg,zz,M[:,a,b])
EXPO=(e0+e24)/2
LEFF=7.66; NS=8; ys=(np.arange(NS)+.5)/NS*8-4
m_=float(os.environ.get('MASS','10974')); V=2100.; R_=1200.; FC=m_*V*V/R_; g_=9.81
CX=-.52          # 무게중심에서 코일 기준점까지 x (발사체 200 mm 바깥 이동 뒤 추정)
PL=json.load(open('extra2d.json'))['plateB'] if glob.glob('extra2d.json') else [[-.4,.031,0],[-.1,.14,0],[.2,.543,0],[.5,4.31,0],[.8,7.06,0],[1.,8.33,0],[1.25,9.89,0]]
PZ=np.array([q[0] for q in PL]);PB=np.array([q[1] for q in PL])*(1.72/1.9)**2; PS=100.
@njit
def strip(z,dx,rol,dep):
    u=(z+.45)/.05; u=min(max(u,0.),67.999); i=int(u); f=u-i; w=min(max(dep/.024,0.),1.)
    r0=0.;r1=0.;r2=0.; res=np.zeros(3)
    for c in range(3):
        v=0.
        for k in range(2):
            wk=w if k==1 else 1-w
            if wk==0: continue
            q=G[k]; b=q[i,0,c]*(1-f)+q[i+1,0,c]*f; m=q[i,1,c]*(1-f)+q[i+1,1,c]*f; p=q[i,2,c]*(1-f)+q[i+1,2,c]*f; ro=q[i,3,c]*(1-f)+q[i+1,3,c]*f
            # dx 2차 보간(-.025,0,.03)
            c1=((p-b)/.03*.025+(b-m)/.025*.03)/.055; c2=((p-b)/.03-(b-m)/.025)/.055
            v+=wk*(b+c1*dx+c2*dx*dx+(ro-b)*rol/.005)
        res[c]=v
    return res
@njit
def sim(seed,mode,pdeath,both,delay,Tz,tilt,Llock,plate,rec):
    """mode 비트: 1=회로 2/12 상실, 2=센서 고장, 4=지령 없음. both: 0 정상, 1 1벌 정지, 2 둘 다 정지. 반환 z끝,vz,최대x,최소x,최대롤,피치,요, 닿음시각, 끝 속도"""
    np.random.seed(seed); dt=1e-4; Ltr=2310.; Lr=252.; Ltot=Ltr+Llock
    Izz=71e3*(1+.2*(2*np.random.rand()-1)); Ixx=71e3*(1+.2*(2*np.random.rand()-1)); Iyy=3.5e3*(1+.2*(2*np.random.rand()-1))
    kI=1+.01*np.random.randn(); kz=1+.15*(2*np.random.rand()-1)
    # 기준 전류: A 고정 구간 중심에서 원심력과 같게
    f=strip(-.1,0.,0.,.024); s0=FC/(-f[0]*LEFF)
    q=np.zeros(5); v=np.zeros(5); q[1]=-.13+.01*np.random.randn(); q[0]=.0005*np.random.randn()
    nd=max(1,int(round(delay/dt))); buf=np.zeros((nd+1,4)); VB=np.zeros((nd+1,3)); act=np.zeros(3) # Fc1,Fc2,Mr
    rough=np.zeros(NS); ro=.0005; ar=np.exp(-V*dt/5.); ea=np.sqrt(1-ar*ar)
    # 요철은 앞 띠에서 뒤 띠로 전달: 버퍼
    hist=np.zeros(int(8/(V*dt))+4); hp=0
    u1=0.;u2=0.; t=0.; s=0.; td=pdeath; tl=.02+.6*0; tq=np.random.rand()*(Ltot/V); ts=np.random.rand()*(Ltot/V)
    target=2.6; z0=q[1]; abort=False; mx=-1.;mn=1.;mr=0.;mp=0.;my=0.;tc=-1.; ie=np.zeros(2); fz1=0.;fz2=0.; vy=V; frozen=np.zeros(2); decided=False; k=0; fzp=0.
    N=int((Ltot/V+.0)/dt); zf=0.; vf=0.; pk=0.; pr=0.
    while s<Ltot and k<N*2:
        # 레일
        loss=1.
        if mode&1 and t>tq: loss=1-(2/12.)*(1-np.exp(-(t-tq)/.3))
        cur=(s0*kI)*(loss)**EXPO
        hist[hp%hist.size]=ro*0 if k==0 else hist[(hp-1)%hist.size]*ar+ro*ea*np.random.randn(); hp+=1
        F0=0.;Fz=0.;Mt=0.;Mx=0.;Mz=0.; rho=q[2]
        rx=CX*np.cos(rho); rz=-CX*np.sin(rho)
        for j in range(NS):
            yj=ys[j]; sj=s+yj+4
            dep=0. if sj<Ltr else min((sj-Ltr)/Lr,1.)*.024
            lag=int((4-yj)/(V*dt)); rg=hist[(hp-1-lag)%hist.size] if lag<hp else 0.
            dx=q[0]-q[4]*yj+(rx-CX)-rg; z=q[1]+q[3]*yj+rz
            f=strip(z,dx,rho,dep); w=cur*LEFF/NS
            fx=f[0]*w; ff=f[1]*w*kz+f[0]*w*tilt*1.0
            # 레일 앞면이 tilt만큼 기울어 아래로 당김
            F0+=fx;Fz+=ff;Mt+=f[2]*w;Mx+=yj*ff;Mz+=-yj*fx
            if plate>0. and sj>Ltr+Lr+PS:
                zz=min(max(z,-.4),2.9); zz=zz if zz<1.25 else 2.5-zz
                b2=np.interp(zz,PZ,PB)*cur; c=plate*b2*8./NS
                Fz-=c*(v[1]+v[3]*yj); Mx-=yj*c*(v[1]+v[3]*yj)
                vy-=plate*b2*V*.45/m_*dt/NS  # 끝단 항력 개략(아래 README)
        # 벽 코일
        flt=both==1 and t>=td and t<td+TI
        if not flt: zf=q[1]; vf=v[1]
        zq=zf if FK==4 else q[1]; vq=vf if FK==4 else v[1]
        a1=both<1 or t<td; a2=both<2 or t<td
        cap=0.; 
        if a1: cap+=.8e6
        if a2: cap+=.8e6 if not a1 else 0.
        if mode&4: cap=0.
        if cap>0:
            if both==1 and t>td+max(.02,TI) and not decided:
                decided=True; brake=v[1]*abs(v[1])/(2*50.)
                if q[1]+brake<1.25: target=-.13; abort=True
            tau=(t-tl)/Tz
            if not abort and tau>0:
                tau=min(tau,1.); zr=z0+(target-z0)*(10*tau**3-15*tau**4+6*tau**5); vr=(target-z0)*30*tau**2*(1-tau)**2/Tz; ar_=(target-z0)*(60*tau-180*tau**2+120*tau**3)/Tz**2
            elif abort:
                zr=-.13; vr=0.;ar_=0.
            else: zr=z0;vr=0.;ar_=0.
            if abort: # 제동 뒤 되돌림: 속도 제한 추종
                vr=max(min((zr-zq)*6.,4.),-4.); fw=m_*14.*(vr-vq)
            else: fw=m_*(ar_+14*(vr-vq)*1.4+100*(zr-zq))
            fw+=-Fz+m_*g_
            # 벽 코일 네 벌(각 0.4 MN), 한 벌 고장을 끝까지 못 알아챔. 지령은 네 벌에 똑같이 나눔
            c4=min(max(fw/4,-.4e6),.4e6); fb=c4
            if both==1 and t>=td: fb=0. if FK==0 else (.4e6 if FK==1 else (-.4e6 if FK==2 else -c4))
            fw=3*c4+fb
        else: fw=0.
        # 간격, 롤 제어 (지연)
        r=buf[(k)%(nd+1)].copy()  # nd 스텝 전 측정
        n1=.0001*np.random.randn();n2=.0001*np.random.randn()
        xf=q[0]-q[4]*2.7+n1; xb=q[0]+q[4]*2.7+n2
        if mode&2 and t>ts and t<ts+.005: xf=frozen[0]
        else: frozen[0]=xf
        buf[(k+nd)%(nd+1)]=np.array([xf,xb,rho+.0001*np.random.randn(),0.])
        r=buf[(k+nd+1)%(nd+1)] if k>nd else buf[(k+nd)%(nd+1)]
        # 속도는 1 ms 저역 미분
    
        ddx=(v[0]-v[4]*2.7); ddb=(v[0]+v[4]*2.7)
        VB[k%(nd+1),0]=ddx+.02*np.random.randn();VB[k%(nd+1),1]=ddb+.02*np.random.randn();VB[k%(nd+1),2]=v[2]+.02*np.random.randn()
        vb=VB[(k+1)%(nd+1)] if k>nd else VB[k%(nd+1)]
        Kp=265e6;Kd=1.35e6
        dc=0. if s+4<Ltr else min((s+4-Ltr)/Lr,1.)*.024
        ff0=(-strip(q[1]+rz,0.,0.,dc)[0]*cur*LEFF-FC)*.5*.97 # 지도 앞먹임(높이, 전류), 3% 오차
        ie[0]+=r[0]*dt;ie[1]+=r[1]*dt
        c1=-Kp*r[0]-Kd*vb[0]-3e9*ie[0]+ff0; c2=-Kp*r[1]-Kd*vb[1]-3e9*ie[1]+ff0
        cm=-1.6e8*r[2]-6e5*vb[2]
        CL=6e6 if mode&8 else 4e6; c1=min(max(c1,-CL),CL);c2=min(max(c2,-CL),CL);cm=min(max(cm,-2.5e6),2.5e6)
        al=dt/(dt+.0003); act[0]+=al*(c1-act[0]);act[1]+=al*(c2-act[1]);act[2]+=al*(cm-act[2]); pk=max(pk,abs(act[0]),abs(act[1])); pr=max(pr,abs(act[2]))
        FX=F0+FC*(vy/V)**2+act[0]+act[1]; FZ=Fz+fw-m_*g_
        MR=Mt+rz*(F0+act[0]+act[1])-rx*(Fz+fw)+act[2]
        # 평형 롤: 기준 상태의 정상 모멘트는 배치로 상쇄했다고 봄(중력)
        MZ=Mz-(act[0]-act[1])*2.7
        a=np.array([FX/m_,FZ/m_,MR/Iyy,Mx/Ixx,MZ/Izz])
        v+=a*dt; q+=v*dt; t+=dt; s+=vy*dt; k+=1
        e=abs(q[4])*4; hi=q[0]+e; lo=q[0]-e
        mx=max(mx,hi);mn=min(mn,lo);mr=max(mr,abs(rho));mp=max(mp,abs(q[3]));my=max(my,abs(q[4]))
        if rec.shape[0]>1 and k%10==0 and k//10<rec.shape[0]:
            rec[k//10,0]=t;rec[k//10,1:6]=q;rec[k//10,6]=fw;rec[k//10,7]=act[0]+act[1]
        if hi>.060 or lo<-.065 or abs(rho)>.05 or abs(q[3])>.2: tc=t; break
    return np.array([q[1],v[1],mx,mn,mr,mp,my,tc,vy,v[3],q[3],pk,pr])

@njit(parallel=True)
def many(n,seed0,mode,tlo,thi,both,delay,Tz,tilt,Llock,plate):
    o=np.zeros((n,14)); z=np.zeros((1,8))
    for i in prange(n):
        np.random.seed(seed0+i+500000); td=tlo+(thi-tlo)*np.random.rand()
        o[i,:13]=sim(seed0+i,mode,td,both,delay,Tz,tilt,Llock,plate,z); o[i,13]=td
    return o
S0=(FC/(-strip(-.1,0.,0.,.024)[0]*LEFF))
_z=np.linspace(-.45,2.95,681); 
def pot(tilt):
    f=np.array([strip(a,0.,0.,.024) for a in _z]); Fz=(f[:,1]+f[:,0]*tilt)*S0*LEFF-m_*g_
    return -np.concatenate([[0],np.cumsum((Fz[1:]+Fz[:-1])/2*np.diff(_z))])/m_
def classify(o,tilt):
    U=pot(tilt); iA=np.argmin(U[:300]); iB=380+np.argmin(U[380:]); im=iA+np.argmax(U[iA:iB])
    E=np.interp(o[:,0],_z,U)+o[:,1]**2/2; hit=o[:,7]>=0; amp=np.zeros(len(o)); c=np.empty(len(o),object)
    for i in range(len(o)):
        if hit[i]: c[i]='충돌/이탈'; continue
        if E[i]>=U[im]: c[i]='미결정'; continue
        A=o[i,0]<_z[im]; w=np.where(U[:im]<=E[i])[0] if A else im+np.where(U[im:]<=E[i])[0]
        am=max(abs(_z[w[0]]-_z[iA if A else iB]),abs(_z[w[-1]]-_z[iA if A else iB])) if len(w) else 0
        c[i]=('A' if A else ('B' if am<.1 else 'B 흔들림')); amp[i]=am
    return c,amp
