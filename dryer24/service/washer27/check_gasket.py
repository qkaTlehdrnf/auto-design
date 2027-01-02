from sv import *
import numpy as np
T=L('gasket_clamp_tub');print('테',[round(v,1) for v in(T.BoundingBox().ymin,T.BoundingBox().ymax)])
CX,CZ=343,530
fp=L('front_panel')
import trimesh
def rmin(n,y0,y1):
    vs,_=L(n).tessellate(.2);a=np.array([(v.x,v.y,v.z) for v in vs]);r=np.hypot(a[:,0]-CX,a[:,2]-CZ);k=(a[:,1]>=y0)&(a[:,1]<=y1);return round(float(r[k].min()),1),round(float(r[k].max()),1)
for n,y in(('front_panel',(5,20)),('gasket_clamp_tub',(0,99)),('gasket_ring_front',(0,99)),('cw_front_L',(0,99)),('cw_front_R',(0,99)),('tub_front',(60,80)),('drum_front',(60,120))): print(n,rmin(n,*y))
off={'door_gasket','gasket_clamp_tub','gasket_ring_front','hose_gasket'}|{n for n in J if J[n]['g']=='D'}|{s for s in S if S[s]['g']=='D'}
def rod(a,r,rad,y1=70):
    t=math.radians(a);return cq.Solid.makeCylinder(rad,y1+60,V(CX+r*math.cos(t),-60,CZ+r*math.sin(t)),V(0,1,0))
r0=rmin('gasket_clamp_tub',0,99)
for rad in(2.5,1.5):
  r=r0[0]+ (r0[1]-r0[0])/2
  print('봉',rad,'자리',round(r,1),{a:h for a in range(0,360,15) if (h:=hit(rod(a,r,rad),off,ALL))})
# 물 빠짐 호스 조임쇠 (x318,z266~300,y21~80): 문 구멍에서 닿나
for z in(270,285,298): print('아래 호스 z',z,hit(cq.Solid.makeCylinder(4,80,V(318,-60,z),V(0,1,0)),off,ALL))
for n in('cw_front_L','cw_front_R'): print(n,'테까지',round(L(n).distance(T),2))
