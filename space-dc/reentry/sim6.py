"""폐기 재진입 6자유도: 300 km 원궤도 -> 분사 3회 -> 대기 진입. 자세: 분사축 +X = 속도 반대(화살 자세). RCS PD + 데드밴드, 자유분자류 판 모델, NRLMSIS 밀도"""
import sys,json,numpy as np
from numba import njit
sys.path.insert(0,'../calc'); import params as P, pymsis; RPK=1.10
S=json.load(open('../calc/sizing.json')); m0=S['mass']['dry']+S['mass']['prop_chem']; A=S['attitude']; J0=np.array([A['Ix'],A['Iy'],A['Iz']])
H=np.arange(60,420,2.)
def prof(f,ap):
    lon=np.arange(0,360,45.); lat=np.array([-75,-45,-15,15,45,75.]); r=np.asarray(pymsis.calculate(np.datetime64('2035-03-21T12:00'),lon,lat,H,f107s=f,f107as=f,aps=[[ap]*7])); return np.log(np.nanmean(r[...,0],axis=(0,1,2)))
R={'극소':prof(70,4),'평균':prof(140,10),'극대':prof(220,18)}
# 판: 중심 x,y,z / 법선축 / 면적
PL=np.array([[0,sy*2.75,sz*13.6,0,120.] for sy in(1,-1) for sz in(1,-1)]+[[-4.,sy*11.6,0,2,120.] for sy in(1,-1)]+[[-3.95,0,0,1,2.4*7.3*.7],[-3.95,0,0,2,2.4*7.3*.7],[-3.95,0,0,0,4.5]],float)
@njit(cache=True)
def qrot(q,v):  # 몸체->관성
    w,x,y,z=q; return np.array([(1-2*(y*y+z*z))*v[0]+2*(x*y-w*z)*v[1]+2*(x*z+w*y)*v[2],2*(x*y+w*z)*v[0]+(1-2*(x*x+z*z))*v[1]+2*(y*z-w*x)*v[2],2*(x*z-w*y)*v[0]+2*(y*z+w*x)*v[1]+(1-2*(x*x+y*y))*v[2]])
@njit(cache=True)
def aero(vb,rho,xcg,PL,cp):
    V=np.sqrt((vb**2).sum()); u=-vb/V; q=rho*V*V; F=np.zeros(3);T=np.zeros(3); fw=0.
    for k in range(len(PL)):
        a=int(PL[k,3]); s=abs(u[a]); n=np.zeros(3); n[a]=np.sign(u[a]); f=q*PL[k,4]*(s*u+.10*s*n+.05*u*(1-s))
        r=np.array([PL[k,0]-xcg+cp[0],PL[k,1]+cp[1],PL[k,2]+cp[2]]); F+=f; T+=np.cross(r,f); 
        if k==0: fw=np.sqrt((f**2).sum())
    return F,T,fw
@njit(cache=True)
def run(lr,H,PL,m0,J,xcg,burns,kr,Fm,off,mis,cp,err0,ctrl,dt0,tmax,hstop,MU,RE,n4,tf,td):
    # 상태: 2차원 궤도면을 3차원 xyz (z=궤도 법선)
    r=np.array([RE+300e3,0,0.]); v=np.array([0,np.sqrt(MU/r[0]),0.]); m=m0; wb=np.zeros(3); t=0.
    # 초기 자세: X=-v, Y=반경 방향, Z = X x Y 로 맞춘 행렬 -> 쿼터니언
    def tgt(r,v):
        X=-v/np.sqrt((v**2).sum()); N=np.array([0.,0.,1.]); Z=np.cross(X,N); return X,N,Z   # Y=궤도 법선, Z=아래쪽 근처
    X,Y,Z=tgt(r,v); M=np.zeros((3,3)); M[:,0]=X;M[:,1]=Y;M[:,2]=Z
    q=np.zeros(4)
    d=np.array([1+M[0,0]+M[1,1]+M[2,2],1+M[0,0]-M[1,1]-M[2,2],1-M[0,0]+M[1,1]-M[2,2],1-M[0,0]-M[1,1]+M[2,2]]); j=int(np.argmax(d)); g=2*np.sqrt(d[j])
    if j==0: q=np.array([g/4,(M[2,1]-M[1,2])/g,(M[0,2]-M[2,0])/g,(M[1,0]-M[0,1])/g])
    elif j==1: q=np.array([(M[2,1]-M[1,2])/g,g/4,(M[0,1]+M[1,0])/g,(M[0,2]+M[2,0])/g])
    elif j==2: q=np.array([(M[0,2]-M[2,0])/g,(M[0,1]+M[1,0])/g,g/4,(M[1,2]+M[2,1])/g])
    else: q=np.array([(M[1,0]-M[0,1])/g,(M[0,2]+M[2,0])/g,(M[1,2]+M[2,1])/g,g/4])
    q=q+err0; q/=np.sqrt((q**2).sum()); wb[1]=np.sqrt(MU/r[0]**3)
    out=np.zeros((60000,9)); s=0; rcs=0.; dv=0.; ib=0; bt=0.; k=0; lost=0.; Tx=np.array([12.5,33.,33.]); maxe=0.; ei=np.zeros(3); wbr=0.; th=0.; ang_prev=0.; rev=0.; rp=False
    while t<tmax and s<60000:
        R=np.sqrt((r**2).sum()); h=(R-RE)/1e3; dt=dt0 if h>200 else dt0/2
        if h<hstop: break
        # 분사 시각: 궤도각이 지정 각 도달
        a=np.arctan2(r[1],r[0]); 
        if a<ang_prev-3.: rev+=1
        ang_prev=a; tot=a+2*np.pi*rev
        on=False
        if ib<len(burns):
            if tot>=burns[ib,0]-burns[ib,2]/2 : on=True
        rho=np.exp(np.interp(h,H,lr))*kr
        qi=np.array([q[0],-q[1],-q[2],-q[3]]); vb=qrot(qi,v); Fb,T,fw=aero(vb,rho,xcg,PL,cp)
        # 화살 자세 오차 (몸체축): 작은 회전 벡터
        X,Y,Z=tgt(r,v); xb=qrot(qi,X); yb=qrot(qi,Y); zb=qrot(qi,Z)
        e=.5*(np.cross(np.array([1.,0,0]),xb)+np.cross(np.array([0.,1,0]),yb)+np.cross(np.array([0.,0,1]),zb))
        off_ang=np.arccos(max(-1.,min(1.,xb[0]))); maxe=max(maxe,off_ang if lost==0 else 0.)
        wr=qrot(qi,np.array([0.,0.,np.sqrt(MU/R**3)]))
        # 중력경사
        rb=qrot(qi,r/R); T=T+3*MU/R**3*np.cross(rb,J*rb)
        if on:
            nn=4*n4; ex=0.
            if tf>=0 and bt>=tf:
                if not rp:   # 남은 분사를 추력 절반으로 다시 계획 (시작을 앞당기고, 진행 중 분사는 원호 손실만큼 더 줌)
                    rp=True; burns[ib,1]=dv+(burns[ib,1]-dv)*RPK
                    for j in range(ib+1,len(burns)): burns[j,2]*=2; burns[j,1]*=1.03
                nn,ex=(3.,Fm*.354) if bt<tf+td else (2.,0.)   # 1기 꺼짐 -> td 초 뒤 마주 보는 추력기도 끔
            F=Fm*nn; T=T+np.array([0.,ex,ex]); Fb=Fb+np.array([F,0,0]); T=T+np.cross(np.array([0.,off[0],off[1]]),np.array([F,0,0]))+mis*Fm; m-=F/(225*9.80665)*dt; dv+=F/m*dt; bt+=dt
            if dv>=burns[ib,1]: ib+=1; dv=0.
        # 제어: 원하는 토크 -> 추력기 한계, 데드밴드 1도, 최소 펄스
        if ctrl:
            for i in range(3):
                wn=.012; ei[i]=max(-.35,min(.35,ei[i]+e[i]*wn*.3*dt)) if on else ei[i]*(1-dt*.002); c=J[i]*(wn*wn*(e[i]+ei[i])+1.6*wn*(wr[i]-wb[i])); db=J[i]*wn*wn*.0175
                if abs(c)>db:
                    c=max(-Tx[i],min(Tx[i],c)); T[i]+=c; arm=2.5 if i==0 else 3.3; rcs+=abs(c)/arm/(220*9.80665)*dt
        if lost==0 and off_ang>.7: lost=h
        if wbr==0 and fw>37.: wbr=h
        wd=(T-np.cross(wb,J*wb))/J; wb=wb+wd*dt
        dq=.5*np.array([-q[1]*wb[0]-q[2]*wb[1]-q[3]*wb[2],q[0]*wb[0]+q[2]*wb[2]-q[3]*wb[1],q[0]*wb[1]-q[1]*wb[2]+q[3]*wb[0],q[0]*wb[2]+q[1]*wb[1]-q[2]*wb[0]])
        q=q+dq*dt; q/=np.sqrt((q**2).sum())
        ac=-MU*r/R**3+qrot(q,Fb)/m; v=v+ac*dt; r=r+v*dt; t+=dt; k+=1
        if k%20==0: out[s]=(t,h,np.degrees(off_ang),rcs,m,np.sqrt((T**2).sum()),1. if on else 0.,tot,np.sqrt((wb**2).sum())); s+=1
    return out[:s],r,v,lost,wbr,rcs,maxe,bt,m,ib
def case(lr,kr=1.,Fm=110.,off=(0,0),mis=(0,0,0),cp=(0,0,0),err=(0,0,0,0),ctrl=True,burns=((3.0,15.),(3.0+2*np.pi,15.),(3.0+4*np.pi,50.)),dt=.25,hstop=110.,tmax=6e4,n4=1.,tf=-1.,td=2.):
    B=np.array([(a,d,d*m0/(4*Fm*n4)*1.16e-3) for a,d in burns]); J=J0*np.array([.97,.95,.95])
    return run(lr,H,PL,m0,J,A['xcg'],B,kr,Fm,np.array(off,float),np.array(mis,float),np.array(cp,float),np.array(err,float),ctrl,dt,tmax,hstop,P.MU,P.RE,n4,tf,td)
if __name__=='__main__':
    for td in(0.,2.,5.,10.,20.,1e9):
        for tf in(60.,700.,1200.):
            o,r,v,lost,wbr,rcs,me,bt,m,ib=case(R['평균'],off=(.01,.01),mis=(.03,.03,.03),tf=tf,td=td); print('추력기 1기 꺼짐',tf,'s, 대응 지연',td,'분사',ib,'RCS kg',round(rcs,1),'상실 고도',round(lost,1),'최대오차도',round(np.degrees(me),1),'종료 h',round(o[-1,1],1))
    for nm in R:
        for c in(True,False):
            o,r,v,lost,wbr,rcs,me,bt,m,ib=case(R[nm],off=(.01,.01),mis=(.03,.03,.03),ctrl=c); hs=o[:,1]; print(nm,'제어' if c else '무제어','분사',ib,'회, 시간(h)',round(o[-1,0]/3600,2),'연소 분',round(bt/60,1),'RCS kg',round(rcs,1),'40도 초과 고도',round(lost,1),'최대오차도',round(np.degrees(me),1),'날개 파손 고도',round(wbr,1),'종료 h',round(hs[-1],1),'속도',round(np.linalg.norm(v)),'하강각',round(np.degrees(np.arcsin(v@r/np.linalg.norm(v)/np.linalg.norm(r))),2),'도착각',round(o[-1,7]/np.pi,3))
