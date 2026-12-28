"""(2b) 대안: 안쪽 벽의 적층 전기강판 레일을 썰매 초전도 코일이 끌어당김. 2D 비선형 정자장 FEM(Az, 3각 1차).
좌표 x(바깥 +), z. 레일은 x<0(링 안쪽). 코일은 레이스트랙 직선부 +-I. 힘 = 코일에 걸리는 J x B."""
from common import *
import gmsh, scipy.sparse as sp, scipy.sparse.linalg as sl
JS=2.0; MUR=4000.
Ht=np.r_[0,np.logspace(0,7.3,400)]; Bt=MU0*Ht+JS*2/np.pi*np.arctan(np.pi*(MUR-1)*MU0*Ht/2/JS)
def nu_of(B): return np.where(B<1e-6,1/(MU0*MUR),np.interp(B,Bt,Ht)/np.maximum(B,1e-6))
def mesh(coils,rail,Rd=9.,h=.02):
    """coils: (xc,zc,w,h,sign), rail: (x0,x1,z half)"""
    gmsh.initialize();gmsh.option.setNumber('General.Terminal',0);g=gmsh.model.occ
    dom=g.addDisk(0,0,0,Rd,Rd); obj=[(2,g.addRectangle(rail[0],-rail[2],0,rail[1]-rail[0],2*rail[2]))]
    for c in coils: obj.append((2,g.addRectangle(c[0]-c[2]/2,c[1]-c[3]/2,0,c[2],c[3])))
    _,m=g.fragment([(2,dom)],obj);g.synchronize()
    reg=[[t for _,t in x] for x in m[1:]]
    f=gmsh.model.mesh.field;f.add('Box',1)
    for k,v in dict(VIn=h,VOut=.8,XMin=rail[0]-.1,XMax=.2,YMin=-rail[2]-.15,YMax=rail[2]+.15,Thickness=5).items(): f.setNumber(1,k,v)
    f.setAsBackgroundMesh(1)
    for o in('MeshSizeExtendFromBoundary','MeshSizeFromPoints'): gmsh.option.setNumber('Mesh.'+o,0)
    gmsh.model.mesh.generate(2)
    nt,xy,_=gmsh.model.mesh.getNodes();P=np.zeros((int(nt.max())+1,2));P[nt.astype(int)]=xy.reshape(-1,3)[:,:2]
    E=[];Rg=[]
    for _,s in gmsh.model.getEntities(2):
        _,_,n=gmsh.model.mesh.getElements(2,s);e=n[0].reshape(-1,3).astype(int);E.append(e)
        k=next((i for i,r in enumerate(reg) if s in r),-1);Rg.append(np.full(len(e),k))
    gmsh.finalize();E=np.vstack(E);Rg=np.concatenate(Rg);u,inv=np.unique(E,return_inverse=True);return P[u],inv.reshape(-1,3),Rg
def solve(coils,rail,I,h=.02,it=160,keep=False):
    P,E,Rg=mesh(coils,rail,h=h);x,y=P[E].transpose(2,0,1)
    b=np.c_[y[:,1]-y[:,2],y[:,2]-y[:,0],y[:,0]-y[:,1]];c=np.c_[x[:,2]-x[:,1],x[:,0]-x[:,2],x[:,1]-x[:,0]]
    ar=.5*(b[:,0]*c[:,1]-b[:,1]*c[:,0]);s=np.sign(ar);ar=abs(ar);b=b*s[:,None]/(2*ar[:,None]);c=c*s[:,None]/(2*ar[:,None])
    J=np.zeros(len(E))
    for i,k in enumerate(coils): J[Rg==i+1]=k[4]*I/(k[2]*k[3])
    n=len(P);f=np.bincount(E.ravel(),np.repeat(J*ar/3,3),n);fr=np.where(np.hypot(*P.T)<9*.9999)[0]
    K0=(b[:,:,None]*b[:,None,:]+c[:,:,None]*c[:,None,:])*ar[:,None,None];ii=np.repeat(E,3,1).ravel();jj=np.tile(E,(1,3)).ravel()
    ir=Rg==0;nu=np.full(len(E),1/MU0);nu[ir]=1/(MU0*50);A=np.zeros(n)
    for k in range(it):
        K=sp.csr_matrix(((K0*nu[:,None,None]).ravel(),(ii,jj)),(n,n));An=np.zeros(n);An[fr]=sl.spsolve(K[fr][:,fr].tocsc(),f[fr])
        Bx=-(c*An[E]).sum(1)*-1;Bz=-(b*An[E]).sum(1);e=np.abs(An-A).max()/np.abs(An).max();A=An
        if e<1e-4 and k>4: break
        nu[ir]=np.exp(.75*np.log(nu[ir])+.25*np.log(nu_of(np.hypot(Bx,Bz)[ir])))
    cr=Rg>0;Fx=J*(b*A[E]).sum(1)*ar;Fz=J*(c*A[E]).sum(1)*ar   # J x B
    Bm=np.hypot(Bx,Bz);out=dict(F=Fx[cr].sum(),Fz=Fz[cr].sum(),Bcoil=Bm[cr].max(),it=k,ne=len(E),W=.5*(f@A))
    q=np.hypot(P[E].mean(1)[:,0],P[E].mean(1)[:,1]);out['Baxis']=Bm[q<.1].mean() if (q<.1).any() else np.nan
    if keep: out.update(P=P,E=E,Rg=Rg,B=Bm,A=A)
    return out
def layout(gap,z1=.62,two=False,w=.09,h=.09,xr=-.66,dz=0):
    """xr: 코일 중심 x. 레일 면 = xr - w/2 - 0.035(저온용기) - gap"""
    if two: c=[(xr,1.02*z1*2-.62+dz-0,w,h,1),(xr,.075+dz,w,h,-1),(xr,-.075+dz,w,h,-1),(xr,-(1.02*z1*2-.62)+dz,w,h,1)]
    else: c=[(xr,z1+dz,w,h,1),(xr,-z1+dz,w,h,-1)]
    return c,xr-w/2-.035-gap
def job(a):
    k,I,th,gap,dz,h=a;c,xf=layout(.05,two=True,dz=dz);xf=layout(gap,two=True)[1];r=solve(c,(xf-th,xf,.8),I,h=h);r.pop('W');return a,r
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    jobs=[('th',1.5e6,t,.05,0,.025) for t in(.3,.4)]+[('mesh',1.5e6,.4,.05,0,.0125)]
    jobs+=[('gap',I,.4,g,0,.025) for I in(1.5e6,) for g in(.02,.035,.065,.08,.12,.2,.35,.6,1.)]+[('I',I,.4,.05,0,.025) for I in(1.3e6,1.7e6)]
    jobs+=[('dz',1.5e6,.4,.05,z,.025) for z in(.03,.08)]
    out=[]
    with ProcessPoolExecutor(2) as ex:
        for a,r in ex.map(job,jobs):
            d=dict(kind=a[0],I_MA=a[1]/1e6,th=a[2],gap=a[3],dz=a[4],h=a[5],**{k:float(v) for k,v in r.items()});out.append(d)
            print({k:(round(v/1e6,3) if k in('F','Fz') else round(v,4) if isinstance(v,float) else v) for k,v in d.items()},flush=True)
    save('iron_map',out)
