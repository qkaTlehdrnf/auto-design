# 단면 그림 + 막대 물림: pkl ax ay out  moving-names  z-list deg-list
import pickle,numpy as np,sys
from scipy import ndimage as nd
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
pk,ax0,ay0,out,mv,zs,dg=sys.argv[1:8];ax=(float(ax0),float(ay0));D=pickle.load(open(pk,'rb'));MV=mv.split();SOFT=('door_seal_soft','door_gasket')
zs=[float(z) for z in zs.split(',')];dg=[float(d) for d in dg.split(',')]
h=.25;X0,X1,Y0,Y1=ax[0]-60,ax[0]+75,-90,25;xs=np.arange(X0,X1,h);ys=np.arange(Y0,Y1,h);nx,ny=len(xs),len(ys)
T={n:m[0][m[1]] for n,(p,m) in D.items() if n not in SOFT}
def seg(n,z):
    p=T[n];s=p[:,:,2]-z;m=(s.min(1)<0)&(s.max(1)>0);o=[]
    for a,b in zip(p[m],s[m]):
        q=[(a[i]+b[i]/(b[i]-b[(i+1)%3])*(a[(i+1)%3]-a[i]))[:2] for i in range(3) if b[i]*b[(i+1)%3]<0]
        if len(q)==2:o.append(q)
    return np.array(o).reshape(-1,2,2)
def fill(sg):
    g=np.zeros((ny,nx),bool)
    if not len(sg):return g
    a,b=sg[:,0],sg[:,1]
    for i,y in enumerate(ys+1e-4):
        m=(a[:,1]>y)!=(b[:,1]>y)
        if m.any():x=np.sort(a[m,0]+(y-a[m,1])/(b[m,1]-a[m,1])*(b[m,0]-a[m,0]));g[i]=np.searchsorted(x,xs)%2==1
    return g
def rot(s,t):
    c,q=np.cos(t),np.sin(t);p=s-ax;return np.stack([p[...,0]*c-p[...,1]*q,p[...,0]*q+p[...,1]*c],-1)+ax
f,A=plt.subplots(len(zs),len(dg),figsize=(5*len(dg),4.3*len(zs)),squeeze=False);yy,xx=np.mgrid[0:ny,0:nx]
for r,z in enumerate(zs):
    F=np.zeros((ny,nx),bool)
    for n in T:
        if n not in MV:F|=fill(seg(n,z))
    M=[seg(n,z) for n in MV if n in T];dF=nd.distance_transform_edt(~F)*h
    for c,a in enumerate(dg):
        G=np.zeros((ny,nx),bool)
        for s in M:
            if len(s):G|=fill(rot(s,np.radians(a)))
        dG=nd.distance_transform_edt(~G)*h;e=[]
        for d in(5.6,8.6,12.):
            lab,k=nd.label(np.minimum(dF,dG)>=d/2);ext=set(np.unique(lab[0]))-{0};acc=np.isin(lab,list(ext))
            pin=acc&(np.hypot(xs[xx]-ax[0],ys[yy]-ax[1])<65)&(dF<d/2+.6)&(dG<d/2+.6)
            if pin.any():
                gF=np.gradient(dF);gG=np.gradient(dG);cs=(gF[0]*gG[0]+gF[1]*gG[1])[pin]/h/h;i=np.argwhere(pin);j=cs.argmin()
                if cs[j]<-.5:e.append((d,round(float(xs[i[j][1]])),round(float(ys[i[j][0]])),round(float(cs[j]),1)))
        print(z,a,e,flush=True)
        im=np.ones((ny,nx,3));im[F]=(.2,.3,.8);im[G]=(.9,.4,.2);q=A[r][c];q.imshow(im,extent=(X0,X1,Y0,Y1),origin='lower');q.set_title(f'z{z} {a}')
plt.tight_layout();plt.savefig(out,dpi=45)
