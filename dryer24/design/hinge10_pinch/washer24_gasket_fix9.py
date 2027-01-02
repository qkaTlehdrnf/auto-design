import cadquery as cq,shutil,glob,os,sys
from cadquery import Vector as V
O='/root/work/w24f/';shutil.rmtree(O,ignore_errors=True);shutil.copytree('/root/work/w24s',O)
import trimesh
for n in('door_gasket','gasket_clamp_front'):
    m=trimesh.load(O+n+'.stl',force='mesh');m.apply_translation((0,9,0));m.export(O+n+'.stl')
p=cq.importers.importStep('/mnt/project-files/washer/cad/parts/front_panel.step').val();b=p.BoundingBox();print(b.zmin,b.ymin)
bx=cq.Solid.makeBox(106,40,300,V(400,-5,290));bx=bx.moved(cq.Location(V(0,0,b.zmin-34.0)))
a=p.intersect(bx).moved(cq.Location(V(0,9,0)));r=p.cut(bx);cq.exporters.export(cq.Workplane(cq.Compound.makeCompound([a,r])),O+'front_panel.stl',tolerance=.03)
