from sv4 import *
import numpy as np
CX,CZ=300,440
def pts(n):
    vs,_=L(n).tessellate(.1);a=np.array([(v.x,v.y,v.z) for v in vs]);return np.hypot(a[:,0]-CX,a[:,2]-CZ),np.degrees(np.arctan2(a[:,2]-CZ,a[:,0]-CX))%360,a[:,1]
r,t,y=pts('gasket_clamp_tub')
for lo in range(0,360,30):
    k=(t>=lo)&(t<lo+30)
    if k.any():print(lo,[round(float(v),1) for v in(r[k].min(),r[k].max(),y[k].min(),y[k].max())])
for z in(440,450,300):
    s=L('gasket_clamp_tub').intersect(cq.Solid.makeBox(40,40,.5,V(470,50,z)))
    print('단면',z,[[round(v,1) for v in(q.BoundingBox().xmin-CX,q.BoundingBox().xmax-CX,q.BoundingBox().ymin,q.BoundingBox().ymax)] for q in s.Solids()])
off=tuple(n for n in J if J[n]['g']=='D')+('door_gasket','gasket_clamp_tub','gasket_clamp_front')
for n in('cw_front_L','cw_front_R','front_panel'):print(n,'테까지',round(L(n).distance(L('gasket_clamp_tub')),2))
for rad,rr in((2.5,181.6),(2.5,180),(2,182.1)):
    y1=66;b={}
    for a in range(0,360,45):
        q=math.radians(a);h=hit(cq.Solid.makeCylinder(rad,y1+60,V(CX+rr*math.cos(q),-60,CZ+rr*math.sin(q)),V(0,1,0)),off)
        if h:b[a]=h
    print('봉',rad,rr,b)
# 고무: 앞 홈에서 뺀 뒤 드럼 쪽, 구멍으로 나오나
print('고무',pts('door_gasket')[0].min(),pts('door_gasket')[0].max())
