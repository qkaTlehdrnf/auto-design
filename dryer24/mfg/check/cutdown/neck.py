import cadquery as cq,glob,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;r=lambda n:cq.importers.importStep(D+n+'.step').val()
w=r('rear_bulkhead');d=r('rear_duct')
def sec(s,y):
    c=s.intersect(cq.Solid.makeBox(620,.2,600,V(-10,y,250)));return [[round(v) for v in(b.xmin,b.xmax,b.zmin,b.zmax)]+[round(q.Volume()/.2)] for q in c.Solids() for b in[q.BoundingBox()]]
for y in(587,589.5,600,620,639,641.5): print(y,sec(d,y)[:12])
for z in range(252,325,8):
    print(z,''.join('#' if w.intersect(cq.Solid.makeBox(.5,30,.5,V(x,565,z))).Volume()>.01 else '.' for x in range(290,460,10)))
# 옆으로 나온 것 (y 빼기에 걸리는 면): z 나 x 구멍
import collections
for f in d.Faces():
    if f.geomType()=='CYLINDER':
        a=f._geomAdaptor().Cylinder().Axis().Direction()
        if abs(a.Y())<.9: b=f.BoundingBox();print('옆 구멍·기둥',round(f._geomAdaptor().Cylinder().Radius(),1),[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
