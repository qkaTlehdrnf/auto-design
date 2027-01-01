# 덜 끼움 문턱 2차: 끝까지 끼운 통의 앞뒤 흩어짐을 넣고, 공장(S)·서비스(E) 맞춤을 그대로 흉내 냄. 계산, 측정 없음
import numpy as np, itertools as it
m=1e-3; g=(np.arange(8)+.5)/8-.5; X,Y=[a.ravel() for a in np.meshgrid(g*10*m,g*8*m)]
def b1(Br,gap,dz,y):
    Br,gap,dz,y=[np.asarray(a,float)[...,None] for a in np.broadcast_arrays(Br,gap,dz,y)]; o=0
    for zf,q in((2.5*m,1),(-2.5*m,-1)):
        rx=gap*m+5*m-X; ry=y*m-Y; rz=dz*m-zf; o=o+q*Br[...,0]*80e-6/64/4/np.pi*np.sum(rx/(rx**2+ry**2+rz**2)**1.5,-1)
    return np.asarray(o*1e3)
def B(Br,gap,z,y): z=np.asarray(z,float); return [b1(Br,gap,s-z,y)+b1(Br,gap,s-(2*849.2-z),y) for s in(825.2,817.2)]
for y0 in(5,6):
    Z=np.arange(808.5,828.6,.25); a,b=B(1.176,9.5,Z,y0); th=np.degrees(np.arctan2(a,b))%360; R=np.hypot(a,b); i=np.argsort(th); th,R=th[i],R[i]
    def seat(a,b): ang=np.degrees(np.arctan2(a,b))%360; return np.hypot(a,b)/np.interp(ang.ravel(),th,R).reshape(ang.shape)
    # 상대 y: +는 자석이 앞(멀어짐). ys 하우징+센서 ±0.6, yt 통 수축 ±0.5, yf 플로트 ±0.7. Br 선별 ±10 %, 온도 몫 -5 %. 틈 기계 ±0.5, 통 ±0.3. 0점 흘러감 ±0.5 mT
    def k_of(mode,ys,gm,Br,gt,yt,yf0):
        k=seat(*B(1.176,9.5+gm,825.2,y0+ys)) if mode=='S' else seat(*B(Br,9.5+gm+gt,810.0,y0+ys+yt+yf0))
        return np.clip(k,.85,1.15)
    def run(mode,P,d,z):
        ys,yt,yf,yf0,gm,gt,Br,T,d1,d2=P.T
        k=k_of(mode,ys,gm,Br,gt,yt,yf0); a,b=B(Br*T,9.5+gm+gt,z,y0+ys+yt+yf+d); a=a+d1;b=b+d2
        r=seat(a,b)/k; r=np.where((abs(a)<3)&(abs(b)<3),0,r); return r
    lim=[(-.6,.6),(-.5,.5),(-.4,.4),(-.4,.4),(-.5,.5),(-.3,.3),(1.058,1.294),(.95,1.),(-.5,.5),(-.5,.5)]
    C=np.array(list(it.product(*lim))); rng=np.random.default_rng(1); U=np.array([[rng.uniform(*l) for l in lim] for _ in range(20000)])
    zz=np.arange(810,827.1,1.5); zu=rng.uniform(810,827,20000)
    for mode in'SE':
        P=lambda x,n=2: round(100*float(np.mean(x)),n)
        wl=min(run(mode,C,0,z).min() for z in zz); print(y0,mode,'최악에서 거짓 H69 가 0 인 문턱',round(float(wl),3),'빈 통만',round(float(run(mode,C,0,810).min()),3))
        r0=run(mode,U,0,zu); D=np.arange(3,10.1,.5); rd={d:run(mode,U,d,zu) for d in D}; v=rng.uniform(-.9,.9,20000); wc={d:max(run(mode,C,d,z).max() for z in zz) for d in D}
        for t in(.60,.62,.64,.66,.68,.70):
            f=lambda L:max(P((rd[d]>=t)&(d+v>L)) for d in D)
            print('  문턱',t,'헛H69',P(r0<t,3),'있음%',{d:P(rd[d]>=t,1) for d in(3,4,5,6,7,8)},'최악 끝',max([float(d) for d in D if wc[d]>=t],default=0),'있음인데 마개 80 아래: 지금',f(5.4),'1.5 앞',f(6.9),'있음인데 닫힘: 지금',f(7.8),'1.5 앞',f(9.3),flush=True)
