import cadquery as cq,pickle
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
P='/mnt/project-files/dryer27/cad/door540/'
MV='door_ring door_frame door_trim door_lens hinge_door hinge_glass_pad hinge_barrel_1 hinge_barrel_2 hinge_pin pin_plug_1 pin_plug_2 plug_lock_screw_top plug_lock_screw_bot'.split()
FX='front_panel hinge_fixed finger_guard hinge_tap_1 hinge_bush_1 hinge_bush_2 hinge_washer_x2'.split()
S={};T={}
for n in MV+FX:
    s=cq.importers.importStep(P+n+'.step').val();S[n]=s;b=s.BoundingBox()
    print(n,[round(k,1) for k in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],flush=True)
    v,t=s.tessellate(.08,.15);T[n]=([p.toTuple() for p in v],t)
pickle.dump(T,open('/tmp/w/aw/h.pkl','wb'))
d=lambda a,b:round(D(S[a].wrapped,S[b].wrapped).Value(),3)
for a,b in(('hinge_washer_x2','hinge_fixed'),('hinge_washer_x2','hinge_door'),('hinge_washer_x2','hinge_bush_1'),('hinge_washer_x2','hinge_pin'),('hinge_pin','hinge_fixed'),('hinge_pin','hinge_door'),('plug_lock_screw_top','hinge_pin'),('plug_lock_screw_bot','hinge_pin'),('plug_lock_screw_top','hinge_door'),('pin_plug_1','hinge_pin'),('pin_plug_2','hinge_pin'),('pin_plug_1','hinge_barrel_1'),('pin_plug_1','hinge_door'),('hinge_fixed','front_panel'),('door_lens','door_frame'),('door_lens','hinge_door'),('door_frame','hinge_door'),('finger_guard','hinge_barrel_1'),('finger_guard','hinge_barrel_2')): print(a,b,d(a,b),flush=True)
