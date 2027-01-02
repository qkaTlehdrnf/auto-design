"""배터리 팩 3D 열 해석 (1 mm 격자 유한체적, 이방성 셀, 시간 진행). python3 batt_thermal.py
최악: 방 35 C, 최대 모드로 다 쓸 때까지. 셀 축 X 28, 반지름 1.0 W/mK, rho*cp 2.66e6 (문헌 일반값, 공급사 확인 필요). 바깥 h=10 (복사 포함)."""
import numpy as np, numba as nb, json
DX=1e-3; X0,Y0,Z0=-164,-37,97; n=(90,74,63)
x=np.arange(n[0])+X0+.5; y=np.arange(n[1])+Y0+.5; z=np.arange(n[2])+Z0+.5
X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
mat=np.zeros(n,np.int8)                                    # 0 밖 1 공기 2 플라스틱 3 셀
ins=(abs(Y)<36.5)&(Z>101.8)&(Z<159.5); mat[ins]=1
wall=ins&((abs(Y)>34.5)|(Z<103.6)|(Z>157.7)|(X<-162)|(X>-76)); mat[wall]=2
mat[(abs(Y)<34)&(Z>97)&(Z<102)&(X>-160)]=2
mat[ins&(((X>-157.5)&(X<-151.5))|((X>-96)&(X<-90)))&(Z<150)]=2
cell=np.zeros(n,np.int8); k=0
for cz in (115.2,138.0):
    for cy in (-22.8,0,22.8):
        k+=1; c=((Y-cy)**2+(Z-cz)**2<10.6**2)&(X>-159)&(X<-89); mat[c]=3; cell[c]=k
mat[(abs(Y)<26)&(X>-157)&(X<-88)&(Z>152)&(Z<154)]=2
kx=np.choose(mat,[0,.045,.22,28.]); kr=np.choose(mat,[0,.045,.22,1.0]); rc=np.choose(mat,[1.,1200.,1.7e6,2.66e6]); rc[mat==1]=6e4   # 공기 열용량은 시간 간격 때문에 키움 (전체의 1 % 미만)
def cond(k,ax):
    """이웃 칸 사이 전도 계수 / dx^2 (한쪽이 밖이면 0)"""
    A=np.take(k,range(k.shape[ax]-1),ax); B=np.take(k,range(1,k.shape[ax]),ax); g=np.where((A>0)&(B>0),1/(DX/2/np.maximum(A,1e-9)+DX/2/np.maximum(B,1e-9))/DX,0)
    return np.pad(g,[(1,1) if i==ax else (0,0) for i in range(3)])
H=10.; kx=kx*(mat>0); kr=kr*(mat>0); GX,GY,GZ=cond(kx,0),cond(kr,1),cond(kr,2)
p=np.pad(mat,1); I=slice(1,-1); ext=sum((p[s_]==0)*np.where(mat>0,1/(1/H+DX/2/np.maximum(k,1e-9))/DX,0) for s_,k in (((slice(0,-2),I,I),kx),((slice(2,None),I,I),kx),((I,slice(0,-2),I),kr),((I,slice(2,None),I),kr),((I,I,slice(0,-2)),kr),((I,I,slice(2,None)),kr)))
@nb.njit(parallel=True,fastmath=True)
def step(T,Tn,GX,GY,GZ,ext,irc,q,dt,Ta,N):
    a,b,c=T.shape
    for m in range(N):
        for i in nb.prange(a):
            for j in range(b):
                for l in range(c):
                    t=T[i,j,l]; s=q[i,j,l]+ext[i,j,l]*(Ta-t)
                    if i>0: s+=GX[i,j,l]*(T[i-1,j,l]-t)
                    if i<a-1: s+=GX[i+1,j,l]*(T[i+1,j,l]-t)
                    if j>0: s+=GY[i,j,l]*(T[i,j-1,l]-t)
                    if j<b-1: s+=GY[i,j+1,l]*(T[i,j+1,l]-t)
                    if l>0: s+=GZ[i,j,l]*(T[i,j,l-1]-t)
                    if l<c-1: s+=GZ[i,j,l+1]*(T[i,j,l+1]-t)
                    Tn[i,j,l]=t+dt*irc[i,j,l]*s
        T,Tn=Tn,T
def run(P,Ta,R0=.015,Ah=4.0,lim=None):
    T=np.full(n,Ta,float); Tn=T.copy(); dt=.013; vol=(cell>0).sum()*DX**3; soc=1.; t=0; rec=[]; Pt=P; tl=None
    q=np.zeros(n); E=0
    while soc>.03:
        Tc=T[cell>0].mean(); Tm=T[cell>0].max()
        if lim and Tm>lim-5: Pt=max(150,P*(1-(Tm-(lim-5))/5*.6));  tl=tl or t
        R=R0*max(.7,1-.006*(Tc-25))*(1+.6*max(0,(.15-soc)/.15)); V0=3.35+.8*soc; I=(6*V0-np.sqrt((6*V0)**2-4*(6*R+.008)*Pt))/(2*(6*R+.008)); Q=6*I*I*R+.008*I*I*0
        q[cell>0]=Q/vol
        step(T,Tn,GX,GY,GZ,ext,1/rc,q,dt,Ta,300)
        t+=300*dt; soc-=I*300*dt/3600/Ah; E+=Pt*300*dt; rec.append((round(t,1),round(soc,3),round(I,1),round(Q,1),round(T[cell>0].max(),1),round(T[mat==2].max(),1),round(Pt)))
        if 6*(V0-I*R)<6*2.7: break
    sides=[round(T[(mat==2)&(X<-163)].max(),1),round(T[(mat==2)&(Z>158)].max(),1)]
    return dict(출력W=P,끝출력W=rec[-1][6],방=Ta,분=round(t/60,1),셀최고C=rec[-1][4],끝전류A=rec[-1][2],겉면C=sides,꺼낸Wh=round(E/3600,1),제한=lim,제한시작분=tl and round(tl/60,1)),rec
if __name__=='__main__':
    import sys
    C={'1안 450W 방35 새것':(450,35.),'1안 450W 방35 헌것(저항 1.6배, 용량 80 %)':(450,35.,.024,3.2),
       '2안 380W 방25 새것 65C 제한':(380,25.,.015,4.0,65.),'2안 380W 방35 새것 65C 제한':(380,35.,.015,4.0,65.),'2안 380W 방35 헌것 65C 제한':(380,35.,.024,3.2,65.)}
    try: out=json.load(open('batt_thermal.json'))
    except Exception: out={}
    for nm,a in C.items():
        if nm in out: continue
        r,rec=run(*a[:4],lim=a[4]) if len(a)==5 else run(*a); r={k:(v.item() if hasattr(v,'item') else [float(q) for q in v] if isinstance(v,list) else v) for k,v in r.items()}
        out[nm]=dict(r,기록=[[float(q) for q in w] for w in rec[::20]]); print(nm,r,flush=True); json.dump(out,open('batt_thermal.json','w'),ensure_ascii=False)
