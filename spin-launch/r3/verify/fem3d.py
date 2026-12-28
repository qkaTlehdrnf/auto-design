from fem import *
import time
"""3D: y=0 대칭(Hy=0, 자연 경계), 반쪽 y>=0. 레이스트랙 끝은 반원. move=True: 와전류로 y방향 자속 차단(고속 한계)"""
from numba import njit
@njit(fastmath=True,cache=True)
def biot(P,S,eps):
    H=np.zeros_like(P); sq=np.sqrt
    for k in range(len(S)):
        x0,y0,z0,x1,y1,z1,i=S[k]; l=sq((x1-x0)**2+(y1-y0)**2+(z1-z0)**2); ex=(x1-x0)/l;ey=(y1-y0)/l;ez=(z1-z0)/l
        for n in range(len(P)):
            a=P[n,0]-x0;b=P[n,1]-y0;c=P[n,2]-z0; t=a*ex+b*ey+c*ez; ra=sq(a*a+b*b+c*c+eps); rb=sq(ra*ra-2*t*l+l*l)
            cx=ey*c-ez*b;cy=ez*a-ex*c;cz=ex*b-ey*a; w=i/12.566370614359172*(t/ra-(t-l)/rb)/(cx*cx+cy*cy+cz*cz+eps)
            H[n,0]+=w*cx;H[n,1]+=w*cy;H[n,2]+=w*cz
    return H
def rail3(kind,face,groove,tb,L=6.5):
    B=lambda x0,x1,z0,z1: Box((x0,0,z0),(x1,L,z1))
    if kind=='base': return B(face-.4,face,-.8,.8)
    bz=(-1.3,3.8) if tb>=.6 else (-1.0,3.5)
    s=B(face-.04-tb,face-.04,*bz)+B(face-.041,face,-.9,3.4)
    if groove>0: s=s-B(face-groove,face+.01,.6,1.9)
    return s
def coilpts(I,z0,n=3,Lo=8.0):
    """각 레이스트랙 필라멘트 n x n, 선분 목록 (P,Q,i)"""
    c=((np.arange(n)+.5)/n-.5)*A; seg=[]
    for zc,sg in((.36,1),(-.36,-1)):
        for a in c:
            for b in c:
                R=.285+b; ye=Lo/2-.045-.285; th=np.linspace(np.pi/2,-np.pi/2,13)
                p=[(0.,R)]+[(ye+R*np.cos(t),R*np.sin(t)) for t in th]+[(0.,-R)]
                full=p+[(-u,v) for u,v in p[::-1][1:]]
                q=np.array([(XC+a,u,z0+zc+v) for u,v in full]); i=sg*I/n/n
                seg.append(np.c_[q[:-1],q[1:],np.full(len(q)-1,i)])
    return np.vstack(seg)
def run(I,z0,kind='lane',face=-.805,groove=.024,tb=.7,move=True,hf=.09,ha=.09):
    r=rail3(kind,face,groove,tb); r.faces.maxh=.3; r.solids.maxh=.3
    r.faces.Max(X).maxh=hf; r.solids.name='fe'
    lo,hi=z0-1.,z0+1.
    near=Box((face,0,lo),(-.55,4.4,hi))-r; near.solids.maxh=ha
    box=Box((-5,0,z0-5),(4,9,z0+5)); box.faces.name="far"; box.faces.Min(Y).name="sym"
    g=Glue([r,near,box-near-r]) 
    mesh=Mesh(OCCGeometry(g).GenerateMesh(maxh=1.2,grading=.4))
    fes=H1(mesh,order=2,dirichlet="far"); print("ne",mesh.ne,"ndof",fes.ndof,flush=True); phi=GridFunction(fes); ir=IntegrationRuleSpace(mesh,order=3)
    Xq=[]; t=GridFunction(ir)
    for c in(x,y,z): t.Interpolate(c); Xq.append(np.array(t.vec.FV().NumPy()))
    P=np.array(Xq).T; S=coilpts(I,z0); H=np.zeros_like(P); eps=(.4*A/3)**2
    H=biot(P,S,eps)
    hs=[GridFunction(ir) for _ in range(3)]
    for k in range(3): hs[k].vec.FV().NumPy()[:]=H[:,k]
    h=CF(tuple(hs))-grad(fes.TrialFunction()); full=InnerProduct(h,h); per=h[0]*h[0]+h[2]*h[2]
    fe=coen(per)+.02*mu0/2*h[1]*h[1] if move else coen(full)
    E=Variation(mesh.MaterialCF({'fe':fe},default=mu0/2*full)*dx(intrules=ir.GetIntegrationRules()))
    it=newton(fes,E,phi,tol=3e-5)
    # 힘: y>=0 선분을 잘게 나눔
    F=np.zeros(3);M=np.zeros(3);G=grad(phi)
    for s in S:
        if s[1]<-1e-9 or s[4]<-1e-9: continue
        e=s[3:6]-s[:3]; k=max(1,int(np.linalg.norm(e)/.06))
        for j in range(k):
            p=s[:3]+e*(j+.5)/k; Br=-mu0*np.array(G(mesh(*p))); f=s[6]*np.cross(e/k,Br); F+=f
    return dict(I=I,z=z0,kind=kind,groove=groove,tb=tb,move=move,Fx=2*F[0],Fz=2*F[2],ne=mesh.ne,ndof=fes.ndof,it=it)
