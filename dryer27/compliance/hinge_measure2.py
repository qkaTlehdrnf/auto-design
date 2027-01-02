import cadquery as cq,math
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
P='/mnt/project-files/dryer27/cad/door540/'
N='hinge_fixed hinge_bush_1 hinge_bush_2 hinge_contact_x2 hinge_pin hinge_door plug_lock_screw_top plug_lock_screw_bot pin_plug_1 pin_plug_2 hinge_tap_1 hinge_tap_2 front_panel blank_cover tap_box_screw_M3 hinge_screws_M5x4 finger_guard guard_sleeve_x2 latch_hook door_frame hinge_barrel_1 hinge_barrel_2 door_lens'.split()
S={n:cq.importers.importStep(P+n+'.step').val() for n in N}
bb=lambda s:[round(k,2) for k in(s.BoundingBox().xmin,s.BoundingBox().xmax,s.BoundingBox().ymin,s.BoundingBox().ymax,s.BoundingBox().zmin,s.BoundingBox().zmax)]
for n in N: print(n,bb(S[n]),len(S[n].Solids()),flush=True)
for s in S['hinge_contact_x2'].Solids(): print(' ring',bb(s))
d=lambda a,b:round(D(S[a].wrapped,S[b].wrapped).Value(),3)
for a,b in[('hinge_contact_x2','hinge_pin'),('hinge_contact_x2','hinge_fixed'),('hinge_contact_x2','hinge_bush_1'),('hinge_contact_x2','hinge_bush_2'),('hinge_pin','hinge_fixed'),('hinge_pin','hinge_door'),('hinge_fixed','hinge_door'),('plug_lock_screw_top','hinge_pin'),('plug_lock_screw_bot','hinge_pin'),('plug_lock_screw_top','hinge_door'),('pin_plug_1','hinge_pin'),('pin_plug_2','hinge_pin'),('hinge_fixed','front_panel'),('tap_box_screw_M3','hinge_fixed'),('tap_box_screw_M3','front_panel'),('tap_box_screw_M3','hinge_tap_1'),('tap_box_screw_M3','hinge_screws_M5x4'),('tap_box_screw_M3','finger_guard'),('guard_sleeve_x2','hinge_screws_M5x4'),('guard_sleeve_x2','hinge_fixed'),('hinge_screws_M5x4','hinge_tap_1'),('latch_hook','door_frame'),('hinge_door','door_frame'),('finger_guard','hinge_barrel_1'),('finger_guard','hinge_barrel_2'),('door_lens','hinge_door')]: print(a,b,d(a,b),flush=True)
def cyl(n,rmax=7,box=None):
    o=set()
    for f in S[n].Faces():
        if f.geomType()=='CYLINDER':
            c=f._geomAdaptor().Cylinder();a=c.Axis();r=c.Radius();l=a.Location();v=a.Direction();b=f.BoundingBox()
            if r<=rmax: o.add((round(r,2),'xyz'[max(range(3),key=lambda i:abs([v.X(),v.Y(),v.Z()][i]))],round(l.X(),1),round(l.Y(),1) if abs(v.Y())<.5 else None,round(l.Z(),1) if abs(v.Z())<.5 else None,round(b.zmin,1),round(b.zmax,1)))
    return sorted(o,key=str)
for n in('hinge_fixed','hinge_tap_1','hinge_tap_2','blank_cover','hinge_pin','latch_hook'): print(n,*cyl(n),sep='\n  ')
print('front_panel',*[c for c in cyl('front_panel') if c[1]=='y'],sep='\n  ')
