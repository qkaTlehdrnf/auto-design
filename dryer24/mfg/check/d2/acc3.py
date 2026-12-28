import cadquery as cq,glob,os
C=cq.Compound.makeCompound
P={os.path.basename(f)[:-5]:C(cq.importers.importStep(f).vals()) for f in glob.glob('step_d2/*.step')}
for n in('body','door_ring','drawer'):
    for s in P[n].Solids():
        b=s.BoundingBox();print(n,round(s.Volume(),1),'mm3',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
hole=cq.Solid.makeCylinder(4.5,50,cq.Vector(525,-22,430),cq.Vector(0,0,1))
for r,h,nm in((4.75,2.8,'둥근머리'),(5.0,0.8,'접시머리')):
  for x,z in((502,482),(546,482)):
    t=cq.Solid.makeCylinder(r,h,cq.Vector(x,-h,z),cq.Vector(0,1,0))
    print(nm,x,z,{n:(round(t.intersect(s).Volume(),1),round(t.distance(s),2)) for n,s in P.items() if n in('door_bowl','door_gasket','door_ring','finger_guard','hinge_door','hinge_fixed')})
