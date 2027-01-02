"""셀 하나가 탈 때 옆 셀 온도 (0.5 mm 격자 Y·Z, 2 mm X, 유한체적). python3 batt_prop.py
열: 21700 5.0 Ah 시험 최댓값 107.6 kJ (UCL/NREL, LG M50 못으로 찌름) -> 4.0 Ah 86 kJ. 셀 몸에 남는 몫 33 % (시험 17~33 %), 나온 것 가운데 안에 남는 몫은 가정.
시작 45 C (충전 끝 위 한도), 방 35 C, 바깥 h 10."""
import numpy as np, numba as nb, json, sys
D=(2e-3,.5e-3,.5e-3); O=(-164.,-37.,97.); n=(45,148,156)
x,y,z=[np.arange(n[i])*D[i]*1e3+O[i]+D[i]*500 for i in range(3)]; X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
roof=174.6+(X+74)*.149
def build(bar,tb,ends):
    """bar: 막이 k (None=없음), tb 두께, ends: 끝 칸막이"""
    m=np.zeros(n,np.int8); ins=(abs(Y)<36.5)&(Z>101.8)&(Z<roof); m[ins]=1
    m[ins&((abs(Y)>34.5)|(Z<103.6)|(Z>roof-1.5)|(X<-162)|(X>-76))]=2
    m[(abs(Y)<34)&(Z>97)&(Z<101.8)&(X>-160)]=2
    m[(m==1)&(((X>-157.5)&(X<-151.5))|((X>-96)&(X<-90)))&(Z<150)]=2
    c=np.zeros(n,np.int8); k=0
    for cz in (115.2,138.0):
        for cy in (-22.8,0,22.8):
            k+=1; q=((Y-cy)**2+(Z-cz)**2<10.6**2)&(X>-159)&(X<-89); m[q]=3; c[q]=k
    m[(abs(Y)<25.4)&(X>-157)&(X<-88)&(Z>152.5)&(Z<154)]=2
    if bar:
        q=(((abs(abs(Y)-11.5)<tb/2)|(abs(Z-126.5)<tb/2)))&(Z<150)&(X>-159)&(X<-89)&(m!=3)
        if not ends: q&=~(((X>-157.5)&(X<-151.5))|((X>-96)&(X<-90)))
        if ends=='slot':   # 12판 CAD: 받침 안에서는 셀이 마주 보는 좁은 데만 막이
            nar=np.zeros(n,bool)
            for cz in (115.2,138.0): nar|=(abs(Z-cz)<7.5)&(abs(abs(Y)-11.5)<2)
            for cy in (-22.8,0,22.8): nar|=(abs(Y-cy)<7.5)&(abs(Z-126.5)<2)
            q&=nar|~(((X>-157.5)&(X<-151.5))|((X>-96)&(X<-90)))
        m[q]=4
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
                    t=T[i,j,l]
                    if irc[i,j,l]==0: continue
                    s=q[i,j,l]+ext[i,j,l]*(Ta-t)
                    if i>0: s+=GX[i,j,l]*(T[i-1,j,l]-t)
                    if i<a-1: s+=GX[i+1,j,l]*(T[i+1,j,l]-t)
                    if j>0: s+=GY[i,j,l]*(T[i,j-1,l]-t)
                    if j<b-1: s+=GY[i,j+1,l]*(T[i,j+1,l]-t)
                    if l>0: s+=GZ[i,j,l]*(T[i,j,l-1]-t)
                    if l<c-1: s+=GZ[i,j,l+1]*(T[i,j,l+1]-t)
                    Tn[i,j,l]=t+dt*irc[i,j,l]*s
        T,Tn=Tn,T
def run(trig,bar=None,rcb=2e5,tb=1.,ends='',body=.33,stay=.15,Qt=86e3,T0=45.,Ta=35.,kair=.12,tend=600):
    m,c=build(bar,tb,ends); H=10.
    kx=np.choose(m,[0,kair,.22,28.,bar or 0]); kr=np.choose(m,[0,kair,.22,1.,bar or 0]); rc=np.choose(m,[1.,6e4,1.7e6,2.66e6,rcb])
    G=[cond(k,a) for a,k in enumerate((kx,kr,kr))]; p=np.pad(m,1); I=slice(1,-1); ext=np.zeros(n)
    for a,k in enumerate((kx,kr,kr)):
        for s in (slice(0,-2),slice(2,None)):
            sl=[I,I,I]; sl[a]=s; ext+=(p[tuple(sl)]==0)*np.where(m>0,1/(1/H+D[a]/2/np.maximum(k,1e-9))/D[a],0)
    irc=np.where(m>0,1/rc,0); dV=D[0]*D[1]*D[2]
    dg=G[0][:-1]+G[0][1:]+G[1][:,:-1]+G[1][:,1:]+G[2][:,:,:-1]+G[2][:,:,1:]+ext; dt=.9/(dg*irc).max()
    T=np.full(n,T0); T[m==0]=Ta; Tn=T.copy(); t=0; rec=[]
    q0=np.zeros(n); v=c==trig; q0[v]=Qt*body/(v.sum()*dV)/10          # 10초 동안 태움
    # 안에 남는 가스 열: 두 끝 칸의 셀 끝면, 벽, 기판 겉에 고르게 (위 칸 포함)
    gas=m==1; gas&=(X<-159)|(X>-89)|(Z>150); near=np.zeros(n,bool)
    for a in range(3):
        for s in (1,-1): near|=np.roll(gas,s,a)
    near&=(m>=2)&(c!=trig); q0[near]+=Qt*(1-body)*stay/(near.sum()*dV)/10
    N=max(2,int(1/dt)//2*2); 
    while t<tend:
        q=q0 if t<10 else np.zeros(n); step(T,Tn,*G,ext,irc,q,dt,Ta,N); t+=N*dt
        rec.append([t]+[T[c==k].mean() for k in range(1,7)]+[max(T[c==k].max() for k in range(1,7) if k!=trig),T[m==2].max()])
    r=np.array(rec); o=[k for k in range(1,7) if k!=trig]; i,j=np.unravel_index(r[:,o].argmax(),r[:,o].shape)
    return dict(불난셀=trig,막이k=bar,두께=tb,몸몫=body,남는몫=stay,불난셀최고=round(r[:,trig].max()),옆셀평균최고=round(r[:,o].max(),1),어느셀=o[j],때_초=round(r[i,0]),옆셀한점최고=round(r[:,7].max(),1),dt=round(dt,4))
if __name__=='__main__':
    out=[]
    for kw in json.loads(sys.argv[1]):
        r=run(**kw); out.append(r); print(r,flush=True)
