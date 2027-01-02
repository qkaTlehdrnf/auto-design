from sv import *
D=[n for n in J if J[n]['g']=='D']+[s for s in S if S[s]['g']=='D']
off={'door_gasket','gasket_clamp_tub','gasket_ring_front','hose_gasket'}|set(D)
def cyl(p,d,rad,l):return cq.Solid.makeCylinder(rad,l,V(*p),V(*d))
h=L('hose_gasket');print('호스 살 부피',h.Volume(),'고무까지',h.distance(L('door_gasket')),'수조까지',h.distance(L('tub_front')))
vs,_=h.tessellate(.5)
for y0 in range(20,80,10):
    z=[v.z for v in vs if y0<=v.y<y0+10]
    if z:print(y0,round(min(z)),round(max(z)))
for tgt in((318,73,274),(318,73,280),(318,30,300),(330,73,278)):
  for deg in(15,20,25,30,40):
    t=math.radians(deg);o=hit(cyl(tgt,(0,-math.cos(t),math.sin(t)),3.5,150),off,ALL)
    print(tgt,deg,o)
# 아래에서 (발판 덮개 열고) 
for p in((318,70,110),(318,30,110),(330,50,110)): print('아래에서',p,hit(cyl(p,(0,0,1),8,150),off,ALL))
# 접지 나사 드라이버
p=S['scr_earth_door']['p'];print('접지 나사',p,hit(cyl((p[0],p[1]-3,p[2]),(0,-1,0),4,90),{'scr_earth_door'}|(set(D)-{'hinge_fixed','hinge_pin','finger_guard','guard_sleeve_x2'}),ALL+['hinge_fixed']))
cx,cy=597.5,-22
for a in(90,107):
  for n in D:
    if n in('hinge_fixed','hinge_pin','finger_guard'):continue
    x=L(n).rotate(V(cx,cy,0),V(cx,cy,1),a);q=cyl((p[0],p[1]-3,p[2]),(0,-1,0),4,90).intersect(x).Volume()
    if q>1:print(a,n,round(q))
lk=L('door_lock')
for d in((0,15,0),(0,30,0),(40,10,0),(60,20,0),(120,30,0),(0,10,60)):print('잠금',d,hit(lk.translate(V(*d)),{'door_lock','door_lock_roof'}|off,ALL))
