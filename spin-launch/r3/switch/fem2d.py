"""두 차로 레일의 2D 비선형 정자장 해석(대칭 없음). r2 코일을 z로 dz 옮기며 힘 Fx, Fz, 롤 모멘트를 구한다.
좌표는 baseline: x=링 바깥, z=위. 레일 윤곽 = 돌출면(앞면 x=xf)과 홈(깊이 d), 홈 뒤 두께 th."""
import sys; sys.path.insert(0,'../../accel/verify')
from mag3d import *
XF0=XR-W/2-.035-.05                     # 간격 50 mm일 때 레일 앞면 = -0.79
LEG=((.645,1),(.075,-1),(-.075,-1),(-.645,1))
def rail_poly(zlo,zhi,d,ridges,th=.4):
    """ridges: [(z0,z1)] 앞면이 xf인 구간. d=0이면 매끈"""
    if d==0 or ridges is None: return [(XF0-th,zlo,XF0,zhi)]
    return [(XF0-d-th,zlo,XF0-d,zhi)]+[(XF0-d,a,XF0,b) for a,b in ridges]
def solve(rects,I,dz=0.,dx=0.,phi=0.,h=.03,ho=2):
    """rects: 레일 사각형들. dx: 썰매 바깥 이동(+면 간격 커짐), phi 롤(rad, 위쪽이 -x로)"""
    F=[MoveTo(a,b).Rectangle(c-a,e-b).Face() for a,b,c,e in rects]
    rail=F[0]
    for f_ in F[1:]: rail=rail+f_
    rail.faces.maxh=h; rail.faces.name='rail'; cs=[]
    for k,(z,s) in enumerate(LEG):
        xc=XR+dx-phi*z; zc=z+dz
        c=MoveTo(xc-W/2,zc-W/2).Rectangle(W,W).Face(); c.faces.maxh=.02; c.faces.name=f'c{k}'; cs.append(c)
    air=MoveTo(-8,-8).Rectangle(16,17).Face()-rail
    for c in cs: air=air-c
    air.faces.name='air'; g=Glue([air,rail]+cs)
    for e in g.edges:
        c=e.center; e.name='far' if abs(c[0])>7.9 or c[1]>8.9 or c[1]<-7.9 else 'in'
    m=Mesh(OCCGeometry(g,dim=2).GenerateMesh(maxh=.5,grading=.3))
    f=H1(m,order=ho,dirichlet='far'); u,v=f.TnT(); J=m.MaterialCF({f'c{k}':s*I/W**2 for k,(z,s) in enumerate(LEG)},default=0)
    a=BilinearForm(f,symmetric=True)
    a+=SymbolicEnergy(.5/MU0*grad(u)*grad(u),definedon=m.Materials('air|c0|c1|c2|c3')); a+=SymbolicEnergy(energy(grad(u),None),definedon=m.Materials('rail')); a+=SymbolicEnergy(-J*u)
    s=GridFunction(f); it=newton(a,s,f); d=grad(s); al=m.Materials('c0|c1|c2|c3')
    Fx=Integrate(J*d[0],m,definedon=al); Fz=Integrate(J*d[1],m,definedon=al)
    # 롤 모멘트(썰매 자석 중심 기준): M = (z-dz)*Fx - (x-XR)*Fz, +는 위쪽을 +x로
    Mr=Integrate(J*((y-dz)*d[0]-(x-XR-dx)*d[1]),m,definedon=al)
    return dict(Fx=Fx/1e6,Fz=Fz/1e6,M=Mr/1e6,it=it,ndof=f.ndof)
