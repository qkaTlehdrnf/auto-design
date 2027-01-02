from sv4 import *
import numpy as np
CX,CZ=300,440
def rr(n,y0=-99,y1=999):
    vs,_=L(n).tessellate(.2);a=np.array([(v.x,v.y,v.z) for v in vs]);r=np.hypot(a[:,0]-CX,a[:,2]-CZ);k=(a[:,1]>=y0)&(a[:,1]<=y1);a=a[k];r=r[k];return [round(float(v),1) for v in(r.min(),r.max(),a[:,1].min(),a[:,1].max())]
for n,y in(('gasket_clamp_tub',(-99,999)),('gasket_clamp_front',(-99,999)),('front_panel',(5,30)),('cw_front_L',(0,60)),('cw_front_L',(60,99)),('tub_front',(60,90))):
    try:print(n,rr(n,*y))
    except Exception as e:print(n,e)
D=[n for n in J if J[n]['g']=='D'];print('문 묶음',D)
off=tuple(D)+('door_gasket','gasket_clamp_tub','gasket_clamp_front')
c=rr('gasket_clamp_tub');y1=c[2]-1
def rod(a,r,rad):
    t=math.radians(a);return cq.Solid.makeCylinder(rad,y1+60,V(CX+r*math.cos(t),-60,CZ+r*math.sin(t)),V(0,1,0))
for rad,r in((2.5,(c[0]+c[1])/2),(1.5,(c[0]+c[1])/2)):
    print('봉',rad,round(r,1),{a:h for a in range(0,360,15) if (h:=hit(rod(a,r,rad),off))})
print('--- 유리')
pb=L('hinge_pin').BoundingBox();cx=(pb.xmin+pb.xmax)/2;cy=(pb.ymin+pb.ymax)/2
rot=lambda s,a:s.rotate(V(cx,cy,0),V(cx,cy,1),a)
near=[n for n in J if n not in D and L(n).BoundingBox().ymin<60 and L(n).BoundingBox().xmax>430]
for a in(90,107):
  for n in S:
    if n.startswith('scr_bowl'):
      p=S[n]['p'];ax=S[n]['ax'];y=p[1]-ax[1]*3.5
      q=[cq.Solid.makeCylinder(3.5,80,V(p[0],y,p[2]),V(0,-ax[1],0)),cq.Solid.makeCylinder(16,100,V(p[0],y-ax[1]*80,p[2]),V(0,-ax[1],0))]
      o=hit(q[0],(),1,D);b=[hit(rot(t,a),(),1,near) for t in q]
      if o or any(b):print(a,n,o,b)
print('축',S['scr_bowl_1']['ax'])
U=('door_inner','door_bowl','bowl_pad')
sgn=-S['scr_bowl_1']['ax'][1]
print('테',[hit(L('door_inner').translate(V(0,sgn*d,0)),('door_inner',),1,D) for d in(2,10,40)])
print('유리',[hit(L('door_bowl').translate(V(0,sgn*d,0)),U,1,D) for d in(2,10,40,80)])
for a in(90,107):print('본체',a,[hit(rot(L(n).translate(V(0,sgn*d,0)),a),(),1,near) for n in U for d in(20,80)])
print('--- 잠금');lk=L('door_lock');b=lk.BoundingBox();print([round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
print('나사',drv('scr_lock_418',skip=off),drv('scr_lock_462',skip=off))
for d in((0,12,0),(0,20,0),(30,20,0),(60,20,0),(80,20,0),(80,-20,0),(100,-40,0)):print(d,hit(lk.translate(V(*d)),off+('door_lock',)))
