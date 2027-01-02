# 24인치 hinge_tap_1 = 27인치 door540/hinge_tap_1.step 을 x −72.5 로 옮기고, 고른 단면 구간 (x580~593.5) 13.5 를 빼서 폭 98 (x494~592) 로 (생산기술 0102c ①: 앞 벽 한 평면 y5.8)
import cadquery as cq
V=cq.Vector
def box(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
a=cq.importers.importStep('/mnt/project-files/dryer27/cad/door540/hinge_tap_1.step').val().translate(V(-72.5,0,0))
L=a.intersect(box(480,580,-5,30,400,660))
R=a.intersect(box(593.5,620,-5,30,400,660)).translate(V(-13.5,0,0))
n=L.fuse(R).clean()
# 01-02 04:15 생산기술 27·32절: M5 탭 입구 C0.5 거둠 (탭 두께 4.3 -> 3.8 이 되어 QA 물림 4.3 미달). 원뿔 자리를 메우고 Ø4.2 다시
for x,z in ((518,442),(518,618),(528,485),(528,575)):
    n=n.fuse(cq.Solid.makeCylinder(2.75,0.6,V(x,5.8,z),V(0,1,0))).cut(cq.Solid.makeCylinder(2.1,2.0,V(x,5.0,z),V(0,1,0)))
n=n.clean()
print('cones',len([f for f in n.Faces() if f.geomType()=='CONE']))
print(len(n.Solids()), round(n.Volume()))
bb=n.BoundingBox(); print([round(v,2) for v in (bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)])
def holes(s):
    out=set()
    for f in s.Faces():
        if f.geomType()=='CYLINDER':
            ax=f._geomAdaptor().Cylinder().Axis(); d=ax.Direction()
            if abs(d.Y())>0.99:
                c=f.Center(); r=f._geomAdaptor().Cylinder().Radius()
                if r<6: out.add((round(c.x,1),round(c.z,1),round(2*r,2)))
    return sorted(out)
b=cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/hinge_tap_1.step').val()
print('new',holes(n)); print('old',holes(b))
cq.exporters.export(n,'/mnt/project-files/dryer24/hp10/hinge10_24/v2/hinge_tap_1_24.step')
