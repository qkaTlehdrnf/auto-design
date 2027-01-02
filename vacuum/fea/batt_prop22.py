"""22판: 겉 냉각 H, 알루미늄 열 퍼짐판 (al), 열 먹는 심 (endo: 석고처럼 정한 온도에서 열을 먹음), 끝 살 떼기 (nohold) 더함. 
셀 하나가 탈 때 (13판, QA 지적 반영): 0.5 mm 격자, 셀 자기 발열 (Kim 2007 네 반응, LCO/흑연 값: SEI, 음극, 양극, 전해질), 니켈 판, 1,800초.
python3 batt_prop.py '[{"trig":5,"tb":2.0}]'"""
import numpy as np, numba as nb, json, sys
D=(2e-3,.5e-3,.5e-3); O=(-164.,-38.,97.); n=(45,152,156)
x,y,z=[np.arange(n[i])*D[i]*1e3+O[i]+D[i]*500 for i in range(3)]; X,Y,Z=np.meshgrid(x,y,z,indexing='ij'); roof=174.6+(X+74)*.149
def build(tb,pitch,hw,bar,tv=None,web=1.,al=0,endo=0,liner=0):
    PV=pitch if tv is None else 23.3; tv=tv or tb; z0=115.2 if PV==pitch else 115.0
    m=np.zeros(n,np.int8); ins=(abs(Y)<hw)&(Z>101.8)&(Z<roof); m[ins]=1
    m[ins&((abs(Y)>hw-2)|(Z<103.6)|(Z>roof-1.5)|(X<-162)|(X>-76))]=2
    m[(abs(Y)<34)&(Z>97)&(Z<101.8)&(X>-160)]=2
    H=((X>-157.5)&(X<-151.5))|((X>-96)&(X<-90)); m[(m==1)&H&(Z<151)]=2
    c=np.zeros(n,np.int8); k=0; zc=(z0,z0+pitch)
    for cz in zc:
        for cy in (-PV,0,PV):
            k+=1; q=((Y-cy)**2+(Z-cz)**2<10.6**2)&(X>-159)&(X<-89); m[q]=3; c[q]=k
    m[(abs(Y)<25.4)&(X>-157)&(X<-88)&(Z>152.5)&(Z<154)]=2
    if bar:
        zm=z0+pitch/2; q=((abs(abs(Y)-PV/2)<tv/2+.01)|(abs(Z-zm)<tb/2+.01))&(Z<150)&(X>-159)&(X<-89)&(m!=3)&(m!=0)
        nar=np.zeros(n,bool)
        if PV!=pitch: H=((X>-157.5)&(X<-155.1))|((X>-92.9)&(X<-90)); nar[:]=False      # 13판: 셀 끝 쪽 2.5 만 살
        for cz in zc*(PV==pitch): nar|=(abs(Z-cz)<7.5)&(abs(abs(Y)-pitch/2)<3)
        for cy in (-pitch,0,pitch)*(PV==pitch): nar|=(abs(Y-cy)<7.5)&(abs(Z-zm)<3)
        m[q&(nar|~H)&~(ins&(abs(Y)>hw-2))]=4
        if PV!=pitch: m[q&H&~(ins&(abs(Y)>hw-2))]=5      # 받침 안 셀 사이 살 (web=살 두께/2 mm)
    zm=z0+pitch/2; cav=(abs(Y)<hw-2)&(Z>103.6)&(Z<roof-1.5)&(X>-162)&(X<-76)
    if al: m[(abs(Z-zm)<al/2+.01)&(abs(Y)<hw-1)&(X>-151)&(X<-96)&((m==4)|(m==1)|(m==2))]=7      # 셀 줄 사이 판, 옆벽까지
    if liner: m[(abs(Y)>hw-2-liner)&(abs(Y)<hw-2)&(Z>103.6)&(Z<150)&(X>-159)&(X<-89)&(m!=3)]=7      # 옆벽 안쪽 판
    if endo:
        d=np.full(n,99.)
        for cz in zc:
            for cy in (-PV,0,PV): d=np.minimum(d,np.sqrt((Y-cy)**2+(Z-cz)**2)-10.6)
        e=((m==1)|(m==4))&(d>.5)&(X>-151)&(X<-96)&(Z<149)&(Z>104.6)
        if endo==1: e&=(abs(Z-zm)<8)&(abs(Y)<20)      # 가운데 두 자리만
        m[e&(d>1.0)]=6
    return m,c
def cond(k,ax):
    A=np.take(k,range(k.shape[ax]-1),ax); B=np.take(k,range(1,k.shape[ax]),ax); d=D[ax]; g=np.where((A>0)&(B>0),1/(d/2/np.maximum(A,1e-9)+d/2/np.maximum(B,1e-9))/d,0)
    return np.pad(g,[(1,1) if i==ax else (0,0) for i in range(3)])
@nb.njit(parallel=True,fastmath=True)
def step(T,Tn,GX,GY,GZ,ext,irc,q,dt,Ta,N):
    a,b,c=T.shape
    for _ in range(N):
        for i in nb.prange(a):
            for j in range(b):
                for l in range(c):
                    if irc[i,j,l]==0: continue
                    t=T[i,j,l]; s=q[i,j,l]+ext[i,j,l]*(Ta-t)
                    if i>0: s+=GX[i,j,l]*(T[i-1,j,l]-t)
                    if i<a-1: s+=GX[i+1,j,l]*(T[i+1,j,l]-t)
                    if j>0: s+=GY[i,j,l]*(T[i,j-1,l]-t)
                    if j<b-1: s+=GY[i,j+1,l]*(T[i,j+1,l]-t)
                    if l>0: s+=GZ[i,j,l]*(T[i,j,l-1]-t)
                    if l<c-1: s+=GZ[i,j,l+1]*(T[i,j,l+1]-t)
                    Tn[i,j,l]=t+dt*irc[i,j,l]*s
        T,Tn=Tn,T
def react(T,S,h):
    """네 반응, 한 걸음 h 초 (지수 적분으로 안정). S=[sei,음극,tsei,양극,전해질]. W/m3"""
    K=T+273.15; r=8.314; e=lambda A,E:A*np.exp(-E/r/K); q=0
    d=S[0]*(1-np.exp(-np.minimum(50,e(1.667e15,1.3508e5)*h))); S[0]-=d; q=q+257e3*6.104e2*d
    d=S[1]*(1-np.exp(-np.minimum(50,e(2.5e13,1.3508e5)*np.exp(-S[2]/.033)*h))); S[1]-=d; S[2]+=d; q=q+1714e3*6.104e2*d
    d=(1-S[3])*(1-np.exp(-np.minimum(50,e(6.667e13,1.396e5)*S[3]*h))); S[3]+=d; q=q+314e3*1.221e3*d
    d=S[4]*(1-np.exp(-np.minimum(50,e(5.14e25,2.74e5)*h))); S[4]-=d; q=q+155e3*4.069e2*d
    return q/h
def run(trig,tb=1.,gap=.6,hw=36.5,bar=.03,body=.33,stay=.3,Qt=86e3,T0=45.,Ta=35.,kair=.12,tend=1800,Gni=.012,chain=(1,2,3,6,5,4),far=False,gend='both',cpb=2e5,heat=True,tv=None,web=1.,H=4.,al=0,endo=0,liner=0,LE=5.2e8,TL=120.,ke=.3,nosp=0,pitch_=None,tag=''):
    pitch=pitch_ or 21.2+tb+gap; m,c=build(tb,pitch,hw,bar,tv,1.,al,endo,liner)
    if nosp: m[(m==2)&((X>-157.5)&(X<-151.5)|((X>-96)&(X<-90)))&(Z>104)&(Z<150)&(abs(Y)<hw-2)]=1
    kw=.22*web+(bar or 0)*(1-web)
    kx=np.choose(m,[0,kair,.22,28.,bar or 0,kw,ke,200.]); kr=np.choose(m,[0,kair,.22,1.,bar or 0,kw,ke,200.]); rc=np.choose(m,[1.,6e4,1.7e6,2.66e6,cpb,1.7e6*web+cpb*(1-web),1.5e6,2.43e6]); LAT=np.where(m==6,LE,0.); ev=m==6; rcs=rc[ev]; lat=LAT[ev]; L0_=lat.sum()*D[0]*D[1]*D[2]
    G=[cond(k,a) for a,k in enumerate((kx,kr,kr))]; p=np.pad(m,1); I=slice(1,-1); ext=np.zeros(n)
    for a,k in enumerate((kx,kr,kr)):
        for s in (slice(0,-2),slice(2,None)):
            sl=[I,I,I]; sl[a]=s; ext+=(p[tuple(sl)]==0)*np.where(m>0,1/(1/H+D[a]/2/np.maximum(k,1e-9))/D[a],0)
    irc=np.where(m>0,1/rc,0); dV=D[0]*D[1]*D[2]
    dg=G[0][:-1]+G[0][1:]+G[1][:,:-1]+G[1][:,1:]+G[2][:,:,:-1]+G[2][:,:,1:]+ext; dt=.9/(dg*irc).max()
    T=np.full(n,T0); T[m==0]=Ta; Tn=T.copy(); t=0; rec=[]; q0=np.zeros(n); v=c==trig; q0[v]=Qt*body/(v.sum()*dV)/10
    gas=(m==1)&((X>-89)|(Z>150)|((X<-159) if gend=='both' else False)); near=np.zeros(n,bool)
    for a in range(3):
        for s in (1,-1): near|=np.roll(gas,s,a)
    near&=(m>=2)&(m<6)&(c!=trig)
    if gend=='front_plate': near&=(c==0)          # 구멍 난 막이 판이 옆 셀 끝을 가림
    q0[near]+=Qt*(1-body)*stay/(near.sum()*dV)/10
    N=max(2,int(1/dt)//2*2); h=N*dt; cv=(c>0)&(c!=trig); S=[np.full(cv.sum(),v_) for v_ in (.15,.75,.033,.04,1.)]; cc=c[cv]
    ends=[((c==k)&(X<-155),(c==k)&(X>-93)) for k in range(7)]; lk=[(chain[i],chain[i+1],0 if far else i%2) for i in range(5)]; Es=np.zeros(7); run_=None
    while t<tend:
        q=q0.copy() if t<10 else np.zeros(n)
        if heat: w=react(T[cv],S,h); q[cv]+=w; Es+=np.bincount(cc,w,7)*dV*h
        for i,j,e in lk:
            A,B=(ends[i][1],ends[j][0]) if far else (ends[i][e],ends[j][e]); f=Gni*(T[A].mean()-T[B].mean()); q[A]-=f/(A.sum()*dV); q[B]+=f/(B.sum()*dV)
        step(T,Tn,*G,ext,irc,q,dt,Ta,N); t+=h
        if L0_>0: te=T[ev]; e_=np.minimum(np.maximum(te-TL,0)*rcs,lat); lat=lat-e_; T[ev]=te-e_/rcs
        rec.append([t]+[T[c==k].mean() for k in range(1,7)]+[T[cv].max()])
        if max(rec[-1][k] for k in range(1,7) if k!=trig)>220 or T[cv].max()>400: run_=round(t); break
    r=np.array(rec); o=[k for k in range(1,7) if k!=trig]; i,j=np.unravel_index(r[:,o].argmax(),r[:,o].shape)
    p_=int(T[cv].argmax()); return dict(이름=tag,H=H,판=al,심=endo,심열kJ=round(float(L0_)/1e3,1),쓴열kJ=round(float(L0_-lat.sum()*dV)/1e3,1),심부피cm3=round(float(ev.sum()*dV)*1e6,1),받침살=web,불난셀=trig,막이두께=tb,막이k=bar,겉반폭=hw,남는몫=stay,몸몫=body,니켈=Gni,가스=gend,번짐초=run_,옆셀평균최고=round(float(r[:,o].max()),1),어느셀=o[j],때=round(float(r[i,0])),한점최고=round(float(r[:,7].max()),1),자기발열kJ=round(float(Es.max())/1e3,2))
if __name__=='__main__':
    for kw in json.loads(sys.argv[1]): print(run(**kw),flush=True)
