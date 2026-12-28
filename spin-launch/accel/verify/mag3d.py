"""독립 검증: 2D/3D 비선형 정자장 유한요소(NGSolve, 벡터 퍼텐셜, 뉴턴법). 대칭: y=0, z=0.
코일 2개(레이스트랙, 전체 길이 8.0 m, 끝 반원 포함), 다리 중심 z=+-75,+-645 mm, x=-660 mm, 단면 90x90.
레일: 0.4 x 1.6 m, y로 적층(판은 x-z면), 점적률 0.96. 레일의 1 km 곡률은 무시."""
import sys, json, numpy as np, time
from ngsolve import *
from netgen.occ import *
ngsglobals.msg_level=0
MU0=4e-7*np.pi; SF=.96
# 무방향성 규소강판 대표 곡선(포화 자화 약 2.0 T), 10 kA/m 이상은 포화식으로 연장
Bm=[0,.3,.6,.9,1.1,1.25,1.35,1.45,1.55,1.65,1.75,1.83]; Hm=[0,35,50,80,120,200,350,900,2200,4500,7500,10000]
Bs=[]; Hs=[]
for H in np.logspace(4.15,7,40):
    J=2.0-(2.0-(1.83-MU0*1e4))*(1e4/H)**1.0; Bs.append(MU0*H+J); Hs.append(H)
Bi=np.r_[Bm,Bs]; Hi=np.r_[Hm,Hs]
bh=BSpline(2,[0]+list(Bi),list(Hi)); en=bh.Integrate()
def energy(B,bn): # 점적률 보정, bn=적층 방향 성분
    b=sqrt(1e-10+InnerProduct(B,B))/SF
    return SF*en(b)+(0.5*(1-SF)/MU0*bn*bn if bn is not None else 0)
XR=-.66; W=.09; INV='sparsecholesky'
def solve2d(I,gap,th=.4,zh=.8,h=.02):
    xf=XR-W/2-.035-gap
    air=MoveTo(-8,0).Rectangle(16,8).Face(); rail=MoveTo(xf-th,0).Rectangle(th,zh).Face(); rail.faces.maxh=h; rail.faces.name='rail'
    cs=[]
    for k,z in enumerate((.075,.645)):
        c=MoveTo(XR-W/2,z-W/2).Rectangle(W,W).Face(); c.faces.maxh=.01; c.faces.name=f'c{k}'; cs.append(c)
    air=air-rail-cs[0]-cs[1]; air.faces.name='air'; 
    air.edges.name='far'; g=Glue([air,rail]+cs)
    for e in g.edges:
        c=e.center
        e.name='z0' if abs(c[1])<1e-6 else ('far' if abs(c[0])>7.9 or c[1]>7.9 else 'in')
    m=Mesh(OCCGeometry(g,dim=2).GenerateMesh(maxh=.4,grading=.25))
    f=H1(m,order=3,dirichlet='far'); u,v=f.TnT(); J=m.MaterialCF({'c0':-I/W**2,'c1':I/W**2},default=0)
    a=BilinearForm(f,symmetric=True)
    a+=SymbolicEnergy(.5/MU0*grad(u)*grad(u),definedon=m.Materials('air|c0|c1')); a+=SymbolicEnergy(energy(grad(u),None),definedon=m.Materials('rail')); a+=SymbolicEnergy(-J*u)
    s=GridFunction(f); it=newton(a,s,f)
    # B=(Bx,Bz)=(-dA/dz? , ) : J_y, F = J x B = J*grad(A_y)
    F=[2*Integrate(J*grad(s)[0],m,definedon=m.Materials(c)) for c in('c0','c1')]
    return dict(F=sum(F),legs_Fx=[x/2 for x in F],legs_Fz=[Integrate(J*grad(s)[1],m,definedon=m.Materials(c)) for c in('c0','c1')],it=it,ndof=f.ndof)
def newton(a,s,f,pre=None):
    r=s.vec.CreateVector();w=s.vec.CreateVector();old=s.vec.CreateVector();e0=None
    for it in range(60):
        a.AssembleLinearization(s.vec); a.Apply(s.vec,r)
        if pre is None: inv=a.mat.Inverse(f.FreeDofs(),INV)
        else: inv=solvers.CGSolver(a.mat,pre.mat,maxiter=600,tol=1e-6)
        w.data=inv*r; err=abs(InnerProduct(w,r))**.5; e0=e0 or err
        E=a.Energy(s.vec); old.data=s.vec; t=1.
        while True:
            s.vec.data=old-t*w
            if a.Energy(s.vec)<=E+1e-9*abs(E) or t<1e-4: break
            t/=2
        if err<1e-4*e0: return it+1
    return -1
def solve3d(I,gap,th=.4,zh=.8,ltot=8.,hr=.08,hc=.045,order=2,keep=False,railL=6.5,kY=0.,he=None):
    xf=XR-W/2-.035-gap; yc=ltot/2-.33; zc=.36
    Yb=11.
    air=Box((-7,0,0),(7,Yb,7)); rail=Box((xf-th,0,0),(xf,railL,zh)); rail.maxh=hr; rail.solids.name='rail'
    if he: rail=Glue([Box((xf-th,0,0),(xf,2.8,zh)),Box((xf-th,2.8,0),(xf,5.2,zh)),Box((xf-th,5.2,0),(xf,railL,zh))]); rail.solids.maxh=hr; rail.solids[1].maxh=he; rail.solids.name='rail'
    x0=XR-W/2
    def boxy(z,n): b=Box((x0,0,z-W/2),(x0+W,yc,z+W/2)); b.solids.name=n; b.maxh=hc; return b
    c0=boxy(.075,'c0'); c1=boxy(.645,'c1')
    wp=WorkPlane(Axes((x0,yc,zc),n=X,h=Y)); 
    ring=Cylinder(Pnt(x0,yc,zc),X,r=.33,h=W)-Cylinder(Pnt(x0,yc,zc),X,r=.24,h=W)
    end=ring*Box((x0,yc,-1),(x0+W,yc+1,2)); end.solids.name='ce'; end.maxh=hc
    prb=Box((-.35,0,0),(.35,5,.35)); prb.maxh=.15; prb.solids.name='veh'
    body=air-rail-c0-c1-end-prb; body.solids.name='air'
    g=Glue([body,rail,c0,c1,end,prb])
    for f_ in g.faces:
        c=f_.center
        f_.name='y0' if abs(c[1])<1e-7 else('z0' if abs(c[2])<1e-7 else('far' if abs(c[0])>6.99 or c[1]>Yb-.01 or c[2]>6.99 else 'in'))
    m=Mesh(OCCGeometry(g).GenerateMesh(maxh=1.2,grading=.35)); m.Curve(2)
    f=HCurl(m,order=order,dirichlet='y0|far',nograds=True)
    u=f.TrialFunction(); r=sqrt((y-yc)**2+(z-zc)**2+1e-12); j=I/W**2
    # 위(z=.645) +y 방향, 끝에서 -z로 돌아 아래(z=.075) -y 방향
    J=m.MaterialCF({'c0':(0,-j,0),'c1':(0,j,0),'ce':CF((0,j*(z-zc)/r,-j*(y-yc)/r))},default=(0,0,0))
    a=BilinearForm(f,symmetric=True); cu=curl(u)
    a+=SymbolicEnergy(.5/MU0*InnerProduct(cu,cu)+.5*1e-4/MU0*InnerProduct(u,u),definedon=m.Materials('air|c0|c1|ce|veh'))
    a+=SymbolicEnergy(energy(cu,cu[1])+.5*kY/MU0*cu[1]*cu[1]+.5*1e-4/MU0*InnerProduct(u,u),definedon=m.Materials('rail')); a+=SymbolicEnergy(-InnerProduct(J,u))
    pre=Preconditioner(a,'bddc'); s=GridFunction(f); t0=time.time(); it=newton(a,s,f,pre if INV=='cg' else None)
    B=curl(s); K=Cross(J,B); out=dict(I_MA=I/1e6,gap=gap,th=th,zh=zh,order=order,ne=m.ne,ndof=f.ndof,newton=it,sec=round(time.time()-t0))
    P={}
    for c in('c0','c1','ce'): P[c]=[float(q) for q in Integrate(K,m,definedon=m.Materials(c),order=6)]
    out['Fx_MN']=4*sum(P[c][0] for c in P)/1e6
    out['quarter_parts_MN']={c:[q/1e6 for q in P[c]] for c in P}
    # 맥스웰 응력으로 다시: 레일 앞 공기 평면(x = 틈 가운데)
    xm=(xf+x0)/2; ys=np.linspace(.02,8,160); zs=np.linspace(.01,3,120); S=0; BX=[]
    for yy in ys:
        for zz in zs:
            b=B(m(xm,yy,zz)); S+=(b[0]**2-b[1]**2-b[2]**2)/2/MU0
    out['Fx_maxwell_MN']=-4*S*(ys[1]-ys[0])*(zs[1]-zs[0])/1e6
    nb=Norm(B); pk=0
    for (dx,z_) in[(a_,b_) for a_ in(.003,.02,.045,.07,.087) for b_ in(.033,.055,.075,.1,.117,.603,.62,.645,.67,.687)]:
        for yy in(0.02,1,2.5,3.5): pk=max(pk,nb(m(x0+dx,yy,z_)))
    for th_ in np.linspace(-1.5,1.5,13):
        for rr in(.243,.26,.285,.31):
            for dx in(.003,.045,.087): pk=max(pk,nb(m(x0+dx,yc+rr*np.cos(th_),zc+rr*np.sin(th_))))
    out['Bpeak_coil_T']=pk
    out['Baxis_T']={str(yy):nb(m(0.,yy,.001)) for yy in(0.01,1,2,3,4,4.8)}
    out['Bbody_near_T']=max(nb(m(-.4,yy,zz)) for yy in(.01,1,2,3,4) for zz in(.001,.1,.2))
    out['Bstray_T']={k:nb(m(*p)) for k,p in dict(outer_wall_1p2m=(1.2,.01,.01),above_1p6m=(-.4,.01,1.6),behind_rail=(xf-th-.1,.01,.36),behind_rail_0p5m=(xf-th-.5,.01,.36)).items()}
    out['By_rail_mean_abs_T']=Integrate(Norm(B[1]),m,definedon=m.Materials('rail'))/(th*railL*zh)
    if keep: out['_']=(m,B,xf,s)
    return out
if __name__=='__main__':
    SetNumThreads(2)
    which=sys.argv[1]
    with TaskManager():
        if which=='2d':
            r=[]
            for I,g in((1.3e6,.05),(1.5e6,.05),(1.7e6,.05),(1.7e6,.045),(1.7e6,.06),(1.67e6,.05)):
                d=solve2d(I,g); d=dict(I_MA=I/1e6,gap=g,**d); r.append(d); print(d,flush=True)
            json.dump(r,open('r2d.json','w'),indent=1)
        else:
            t=time.time(); d=solve3d(1.7e6,.05,order=2,hr=.14,hc=.07); print(d,time.time()-t)
