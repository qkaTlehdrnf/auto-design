from sv import *
q=S['scr_tub_314'];p,a=q['p'],q['ax'];print(p,a)
for r in(4,5,6.5):
  for n in('tub_rear','belt','motor','motor_pulley'):
    c=cq.Solid.makeCylinder(r,420,V(p[0],p[1]-4,p[2]),V(0,1,0)).intersect(L(n))
    if c.Volume()>1:b=c.BoundingBox();print(r,n,round(c.Volume()),[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
# 나머지 나사 Ø13 소켓
o=[s for s in S if s.startswith('scr_tub')]
off={'rear_panel','belt','pulley','motor','motor_pulley','scr_motor_481','scr_motor_583','pcb_box','pcb_main','pcb_lid'}|{s for s in S if not s.startswith('scr_tub')}
for s in o:
    p=S[s]['p'];h=hit(cq.Solid.makeCylinder(4,420,V(p[0],p[1]-4,p[2]),V(0,1,0)),off|{s},ALL,3)
    if h:print(s,h)
