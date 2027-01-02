import pickle,numpy as np
from scipy import ndimage as nd
T=pickle.load(open('/tmp/w/r11/h.pkl','rb'))
MV='door_inner glass_rest hinge_door door_frame hinge_pin door_bowl'.split()
T={k:(np.array(v,float),np.array(t,int)) for k,(v,t) in T.items()}
X0,X1,Y0,Y1,h=530,690,-95,25,.25
xs=np.arange(X0,X1,h);ys=np.arange(Y0,Y1,h);nx,ny=len(xs),len(ys)
ax=(597.5,-22.)
def seg(n,z):
    v,t=T[n];p=v[t];s=p[:,:,2]-z;out=[]
    m=(s.min(1)<0)&(s.max(1)>0);p=p[m];s=s[m]
    for a,b in zip(p,s):
        q=[]
        for i in range(3):
            j=(i+1)%3
            if b[i]*b[j]<0: f=b[i]/(b[i]-b[j]);q.append((a[i]+f*(a[j]-a[i]))[:2])
        if len(q)==2: out.append(q)
    return np.array(out).reshape(-1,2,2)
def fill(sg):   # 짝홀 채우기, y 줄마다
    g=np.zeros((ny,nx),bool)
    if not len(sg): return g
    a,b=sg[:,0],sg[:,1]
    for i,y in enumerate(ys+1e-4):
        m=(a[:,1]>y)!=(b[:,1]>y)
        if not m.any(): continue
        x=np.sort(a[m,0]+(y-a[m,1])/(b[m,1]-a[m,1])*(b[m,0]-a[m,0]))
        c=np.searchsorted(x,xs);g[i]=c%2==1
    return g
def rot(sg,t):
    c,s=np.cos(t),np.sin(t);q=sg-ax;return np.stack([q[...,0]*c-q[...,1]*s,q[...,0]*s+q[...,1]*c],-1)+ax
res=[]
for z in(530.6,508.3,497.3,486.3):
    F=np.zeros((ny,nx),bool)
    for n in T:
        if n not in MV: F|=fill(seg(n,z))
    M={n:seg(n,z) for n in MV}
    dF=nd.distance_transform_edt(~F)*h
    pf=None;line=[]
    for deg in (0,4,8,12,16,20,24,30,36):
        G=np.zeros((ny,nx),bool)
        for n,s in M.items():
            if len(s): G|=fill(rot(s,np.radians(deg)))
        dG=nd.distance_transform_edt(~G)*h
        e=[]
        for d in(5.6,8.6,12.):
            ok=np.minimum(dF,dG)>=d/2
            lab,k=nd.label(ok);ext=set(np.unique(lab[0]))-{0}   # 앞쪽 바깥과 이어짐
            acc=np.isin(lab,list(ext))
            # 손가락 (지름 d) 이 고정과 문 사이에 낀 자리: 둘 다 d/2+0.6 안, 축 둘레 60 mm
            yy,xx=np.mgrid[0:ny,0:nx];near=np.hypot(xs[xx]-ax[0],ys[yy]-ax[1])<60
            pin=acc&near&(dF<d/2+.6)&(dG<d/2+.6)
            if pin.any():
                i=np.argwhere(pin); # 접촉 방향이 마주 봄?
                gF=np.gradient(dF);gG=np.gradient(dG);cs=(gF[0]*gG[0]+gF[1]*gG[1])[pin]/h/h
                j=cs.argmin()
                if cs[j]<-.5: e.append((d,round(float(xs[i[j][1]]),1),round(float(ys[i[j][0]]),1),round(float(cs[j]),2)))
        if e: line.append((deg,e))
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f_,a_=plt.subplots(1,4,figsize=(22,7))
    for q,deg in zip(a_,(0,8,16,24)):
        G=np.zeros((ny,nx),bool)
        for n,s in M.items():
            if len(s): G|=fill(rot(s,np.radians(deg)))
        im=np.ones((ny,nx,3));im[F]=(.2,.3,.8);im[G]=(.9,.4,.2);q.imshow(im,extent=(X0,X1,Y0,Y1),origin='lower');q.set_xlim(545,620);q.set_ylim(-55,15);q.set_title(f'{z} {deg}')
    plt.tight_layout();plt.savefig(f'z{int(z)}.png',dpi=50)
    print('z',z,'끼는 자리:',line if line else '없음',flush=True)
