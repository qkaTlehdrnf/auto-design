import cadquery as cq
from cadquery import Vector as V
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda d,x,z,y0=-10,h=30:cq.Solid.makeCylinder(d/2,h,V(x,y0,z),V(0,1,0))
b=cq.importers.importStep('dh/body.step').val()
f=b.intersect(B(-1,601,-4,9,19,842)); 
def ck(n,s): 
    v,t=s.tessellate(.03,.06); import trimesh,numpy as np; m=trimesh.Trimesh([p.toTuple() for p in v],t); m.merge_vertices(); print(n,s.isValid(),len(s.Solids()),round(s.Volume()/1e3,2),round(m.volume/1e3,2),m.is_watertight)
ck('판',f)
f=f.cut(B(579,590,-1,3,782,834)); ck('창',f)
for a in((4.8,60,30),(20,60,95),(3.4,73,95),(12,86,95)): f=f.cut(C(*a))
ck('구멍',f)
tube=C(382.4,300,530,.0,4.8).cut(C(380,300,530,-1,8)); g=f.fuse(tube); ck('버링',g)

P='/mnt/project-files/dryer24/hp10/out/parts/'
t0=cq.importers.importStep(P+'top_panel.step').val(); t=b.intersect(B(-1,601,-4,9,842.2,860))
t=t.fuse(t0.intersect(B(-1,601,8.9,700,849.15,860))).fuse(t0.intersect(B(-1,601,20,700,800,860))); ck('윗판',t)
cq.exporters.export(cq.Workplane().add(g),'dh2/front_panel.step'); cq.exporters.export(cq.Workplane().add(t),'dh2/top_panel.step')
for s,n in((g,'front_panel'),(t,'top_panel')): cq.exporters.export(cq.Workplane().add(s),f'dh2/{n}.stl',tolerance=.03,angularTolerance=.06)
