import cadquery as cq,glob,math
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
bb=lambda s:[round(v,2) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
S={n[:-5]:L(n) for n in glob.glob('*.step')}
for n in('front_panel','top_panel','control_skin','band_control','band_drawer','drawer','kick_flap','blank_cover','finger_guard','hinge_fixed','hinge_tap_1','hinge_tap_2','controller_pcb','ui_carrier_fr','key_mat','knob','knob_seat','flap_magnet_1','sensor_plug','latch_plug','door_seal_soft','latch_hook'): print(n,bb(S[n]),len(S[n].Solids()),round(S[n].Volume()/1000,1))
F=S['front_panel']
def ray(s,x,z,y0=-60,y1=60):
    return [(round(e.BoundingBox().ymin,2),round(e.BoundingBox().ymax,2)) for e in cq.Edge.makeLine(cq.Vector(x,y0,z),cq.Vector(x,y1,z)).intersect(s).Edges()]
print('앞판 x=60 세로:'); last=None
for z in range(19,846):
    r=ray(F,60,z)
    if r!=last: print(z,r); last=r
print('x=300'); last=None
for z in list(range(19,340,1))+list(range(715,846)):
    r=ray(F,300,z)
    if r!=last: print(z,r); last=r
# 평면 원통 면 목록
for f in sorted(F.Faces(),key=lambda f:-f.Area()):
    if f.Area()>60: b=f.BoundingBox(); print(f.geomType(),round(f.Area()),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
