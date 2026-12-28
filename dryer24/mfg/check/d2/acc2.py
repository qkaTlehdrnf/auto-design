"""다듬은 D2 형상 재검사: 핀 길, 받침 나사 뒤쪽 공구, 본체 나눔, 띠 틈"""
import cadquery as cq,glob,os
C=cq.Compound.makeCompound
P={os.path.basename(f)[:-5]:C(cq.importers.importStep(f).vals()) for f in glob.glob('step_d2/*.step')}
for n in('body','hinge_door','hinge_fixed','hinge_pin','door_ring','door_trim','finger_guard','band_control','band_drawer','control_skin','drawer','kick_flap'):
    s=P[n];b=s.BoundingBox();print(f'{n:13s} solids {len(s.Solids())} valid {s.isValid()} {s.Volume()/1e3:.1f} cm3 x{b.xmin:.1f}~{b.xmax:.1f} y{b.ymin:.1f}~{b.ymax:.1f} z{b.zmin:.1f}~{b.zmax:.1f}')
cy=lambda r,x,y,z0,z1:cq.Solid.makeCylinder(r,z1-z0,cq.Vector(x,y,z0),cq.Vector(0,0,1))
b=P['hinge_pin'].BoundingBox(); L=b.zmax-b.zmin
def hits(t,skip=()): return {n:round(t.intersect(s).Volume(),1) for n,s in P.items() if n not in skip and t.intersect(s).Volume()>.3}
print('핀 길이',round(L,1),'핀 지나는 길',hits(cy(3.5,525,-22,b.zmin-L-5,b.zmax),('hinge_pin',)))
print('핀 미는 공구 Ø8 (문 닫힘) z 250~470',hits(cy(4,525,-22,250,429)))
for x,z in((502,482),(546,482),(502,578),(546,578)):
    t=cq.Solid.makeCylinder(6,120,cq.Vector(x,6,z),cq.Vector(0,1,0)); h=cq.Solid.makeCylinder(2.5,14,cq.Vector(x,-7,z),cq.Vector(0,1,0))
    print('받침 나사',x,z,'뒤 공구 길',hits(t),'나사 자리에 있는 판',hits(h))
    f=cq.Solid.makeCylinder(6,120,cq.Vector(x,-127,z),cq.Vector(0,1,0)); print('   앞 공구 길(문 떼고)',{k:v for k,v in hits(f).items() if not k.startswith('door')})
for a,c in(('band_control','control_skin'),('band_drawer','drawer'),('band_control','band_drawer'),('band_control','body')): print(a,c,'틈',round(P[a].distance(P[c]),2),'겹침',round(P[a].intersect(P[c]).Volume(),1))
