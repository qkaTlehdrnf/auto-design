import cadquery as cq,shutil,glob,trimesh,sys
from cadquery import Vector as V
g=glob.glob('/root/work/w15/**/front_panel.step',recursive=True);print(g)
p=cq.importers.importStep(g[0]).val();bx=cq.Solid.makeBox(145.8,60,560,V(440,-5,250))
for s in(4,8):
    O=f'/root/work/w27x{s}/';shutil.rmtree(O,ignore_errors=True);shutil.copytree('/root/work/w27r',O)
    m=trimesh.load(O+'door_gasket.stl',force='mesh');m.apply_translation((0,s,0));m.export(O+'door_gasket.stl')
    cq.exporters.export(cq.Workplane(cq.Compound.makeCompound([p.intersect(bx).moved(cq.Location(V(0,s,0))),p.cut(bx)])),O+'front_panel.stl',tolerance=.03)
