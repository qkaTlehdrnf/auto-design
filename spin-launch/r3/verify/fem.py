"""환원 스칼라 퍼텐셜(H=Hs-grad phi) 비선형 정자장, 2D/3D. switch의 벡터 퍼텐셜 코드와 독립.
코일은 격자에 넣지 않고 비오-사바르로 Hs를 적분점에 넣음. 코일 힘 = J x mu0(-grad phi) (레일 반작용장만).
좌표 mm 아님, m. 2D에서는 mesh (x,y)=(X,Z)."""
import numpy as np, sys, json
from netgen.occ import *
from ngsolve import *
from ngsolve.comp import IntegrationRuleSpace
mu0=4e-7*np.pi; PF=.96
XC=-.660; A=.09
LEGS=[(.645,1),(.075,-1),(-.075,-1),(-.645,1)]   # (z, 부호)
def coen(h2):
    H=sqrt(h2+1.); f=lambda J,a: J*(H-a*log(1+H/a))
    return PF*(f(1.45,80.)+f(.6,9000.))+mu0/2*h2
def newton(fes,E,phi,maxit=40,tol=1e-7):
    a=BilinearForm(fes,symmetric=True); a+=E
    e=a.Energy(phi.vec); r=phi.vec.CreateVector(); w=phi.vec.CreateVector(); t=phi.vec.CreateVector()
    for it in range(maxit):
        a.Apply(phi.vec,r); a.AssembleLinearization(phi.vec)
        if tol>1e-6:   # 3D: 직접 분해가 느려 야코비 CG
            from ngsolve.la import CGSolver
            w.data=CGSolver(mat=a.mat,pre=a.mat.CreateSmoother(fes.FreeDofs()),complex=False,printrates=False,precision=1e-6,maxsteps=3000)*r
        else: w.data=a.mat.Inverse(fes.FreeDofs(),inverse='sparsecholesky')*r
        dec=InnerProduct(w,r); (print("it",it,dec,flush=True) if tol>1e-6 else None)
        if abs(dec)<tol*abs(e): break
        s=1.
        while s>1e-4:
            t.data=phi.vec-s*w; en=a.Energy(t)
            if en<e: break
            s/=2
        phi.vec.data=t; 
        e=en
    return it
def rail2d(kind='lane',face=-.805,groove=0.,tb=.7,front=.04):
    """kind lane: 앞면 Z -.9..3.4, 홈 Z .6..1.9, 뒤판 Z -1.3..3.8; base: 단순 사각"""
    R=lambda x0,x1,z0,z1: Rectangle(x1-x0,z1-z0).Face().Move((x0,z0,0))
    if kind=='base': return R(face-.4,face,-.8,.8)
    if kind=='A2': return R(face-.4,face,-1.,1.)
    bz=(-1.3,3.8) if tb>=.6 else (-1.0,3.5)
    s=R(face-front-tb,face-front,*bz)+R(face-front-.001,face,-.9,3.4)
    if groove>0: s=s-R(face-groove,face+.01,.6,1.9)
    return s
class M2:
    def __init__(s,rail,h=.05,order=3):
        rail.faces.name='fe'; rail.faces.maxh=h; rail.edges.maxh=h
        near=Rectangle(.35,5.2).Face().Move((-.80,-1.3,0)); near.faces.maxh=.05
        box=Rectangle(12,14).Face().Move((-7,-6,0)); box.edges.name='far'
        g=Glue([rail,near-rail,box-near-rail]); 
        s.mesh=Mesh(OCCGeometry(g,dim=2).GenerateMesh(maxh=.8,grading=.35)).Curve(1)
        s.fes=H1(s.mesh,order=order,dirichlet='far'); s.phi=GridFunction(s.fes)
        s.ir=IntegrationRuleSpace(s.mesh,order=2*order-1); s.hs=[GridFunction(s.ir) for _ in range(2)]
        g=GridFunction(s.ir); rules=s.ir.GetIntegrationRules()
        g.Interpolate(x); s.px=np.array(g.vec.FV().NumPy()); g.Interpolate(y); s.pz=np.array(g.vec.FV().NumPy())
        u=s.fes.TrialFunction(); H=CF((s.hs[0],s.hs[1]))-grad(u); h2=InnerProduct(H,H)
        s.E=Variation(s.mesh.MaterialCF({'fe':coen(h2)},default=mu0/2*h2)*dx(intrules=rules))
    def solve(s,I,dx_=0.,z=0.,roll=0.,ref=None):
        """dx_: 바깥 이동, roll: y축 둘레(오른손) 회전, 기준점 (XC+dx_, z). 반환: 단위 길이 Fx,Fz, 기준점 모멘트 My"""
        n=4; c=(np.arange(n)+.5)/n-.5; cu=c*A; pts=[];cur=[]
        for zl,sg in LEGS:
            for a in cu:
                for b in cu:
                    X,Z=a,zl+b   # 회전: ry(theta): x'=x cos+z sin, z'=-x sin+z cos
                    pts.append((XC+dx_+X*np.cos(roll)+Z*np.sin(roll),z-X*np.sin(roll)+Z*np.cos(roll))); cur.append(sg*I/n/n)
        P=np.array(pts);C=np.array(cur); hx=np.zeros_like(s.px);hz=np.zeros_like(hx)
        for (a,b),i in zip(P,C):
            ex=s.px-a;ez=s.pz-b;q=i/2/np.pi/(ex*ex+ez*ez+(.4*A/n)**2); hx+=q*ez;hz-=q*ex
        s.hs[0].vec.FV().NumPy()[:]=hx; s.hs[1].vec.FV().NumPy()[:]=hz
        it=newton(s.fes,s.E,s.phi)
        G=np.array([grad(s.phi)(s.mesh(a,b)) for a,b in P])*-mu0
        fx=C*G[:,1]; fz=-C*G[:,0]; rx=P[:,0]-(XC+dx_); rz=P[:,1]-z
        return fx.sum(),fz.sum(),(rz*fx-rx*fz).sum(),it
if __name__=='__main__':
    import time
    b=M2(rail2d('base',face=-.79)); print(b.mesh.GetMaterials(),b.mesh.ne)
    for I in(1.7e6,1.9e6): t=time.time(); print(I,b.solve(I),time.time()-t)
    for h,o in((.05,2),(.03,3)):
        m=M2(rail2d('lane',groove=.024),h,o); t=time.time(); print(h,o,m.mesh.ne,[tuple(np.round(np.array(m.solve(1.9e6,z=z))/1e6,3)) for z in(0,1.25,2.5)],time.time()-t)
