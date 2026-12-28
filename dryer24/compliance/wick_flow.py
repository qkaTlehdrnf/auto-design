import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
def G(L=15.,t=3.,a=(0,8.),b=(8.8,15.),h=.05):
    nx,ny=round(L/h),round(t/h);n=nx*ny;I=np.arange(n).reshape(ny,nx)
    x=(np.arange(nx)+.5)*h;R=[];Cc=[];V=[];d=np.zeros(n);q=np.zeros(n)
    for p,r in((I[:,1:],I[:,:-1]),(I[1:],I[:-1])):
        p=p.ravel();r=r.ravel();R+=[p,r];Cc+=[r,p];V+=[-np.ones(p.size)]*2;np.add.at(d,p,1);np.add.at(d,r,1)
    A=(x>a[0])&(x<a[1]);B=(x>b[0])&(x<b[1])
    d[I[0,A]]+=2;q[I[0,A]]+=2;d[I[0,B]]+=2
    M=sp.csr_matrix((np.concatenate(V+[d]),(np.concatenate(R+[np.arange(n)]),np.concatenate(Cc+[np.arange(n)]))),(n,n))
    p=sl.spsolve(M,q);return float((2*(1-p[I[0,A]])).sum())
k=1.5625e-11;W=.03
def show(nm,g):
    f=k*W*g
    print(f"{nm}: 모양값 {g:.3f}, 공기200 {f*200/1.8e-5*3.6e6:.1f} L/h, 프로판200 {f*200/8e-6*3.6e6:.1f} L/h ({f*200/8e-6*3600/5.7*100:.2f} %), 물150 {f*150/1e-3*3.6e9:.0f} mL/h")
show('의도 (끝에서 끝)',3/15)
show('지금 CAD',G())
for c in(2,2.5,3):
    show(f'양 끝 {c} mm 만 열고 가운데 덮음',G(a=(0,c),b=(15-c,15)))
