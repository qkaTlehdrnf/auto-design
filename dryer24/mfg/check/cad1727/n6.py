import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
P='/mnt/project-files/dryer24/hp10/out/parts/'; L=lambda n:cq.importers.importStep(P+n+'.step').val()
def near(a,b):
    d=D(a.wrapped,b.wrapped); p=d.PointOnShape1(1); q=d.PointOnShape2(1); return round(d.Value(),2),[round(v,1) for v in(p.X(),p.Y(),p.Z())],[round(v,1) for v in(q.X(),q.Y(),q.Z())]
h=L('harness_drive'); p=L('hp_pallet')
b=lambda y0,y1:cq.Workplane('XY').box(700,y1-y0,400,centered=False).translate((0,y0,0)).val()
for y in(100,150,250,450): print('묶음-받침판 y',y,near(h.intersect(b(y,y+20)),p))
s=p.intersect(b(300,302)); print('받침판 단면 y300',[[round(k,1) for k in(q.BoundingBox().xmin,q.BoundingBox().xmax,q.BoundingBox().zmin,q.BoundingBox().zmax)] for q in s.Solids()])
v=cq.Edge.makeLine(cq.Vector(560,300,60),cq.Vector(600,300,60)); print('z60 x',[(round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1)) for e in v.intersect(p).Edges()],'묶음',[(round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1)) for e in v.intersect(h).Edges()])
t=L('tank_housing'); o=L('hose_overflow'); print('넘침-하우징',near(o,t),'넘침 위끝',[round(k) for k in(o.BoundingBox().zmax,)],'덮개',near(o,L('sump_cover')))
