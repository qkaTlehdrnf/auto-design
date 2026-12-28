import cadquery as cq,math
from cadquery import Vector as V
P='/mnt/project-files/dryer24/'
i=lambda p:cq.importers.importStep(p).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda r,x,y,z0,z1:cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
Y=lambda r,y0,y1:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,530),V(0,1,0))
d=i(P+'design/step_d2_hp10/drawer.step'); S=sorted(d.Solids(),key=lambda s:s.Volume()); front,tank=S[0],S[-1]
inner=max((cq.Solid.makeSolid(sh) for sh in tank.Shells()),key=lambda s:-s.Volume()) if len(tank.Shells())>1 else None
if inner.Volume()<0: inner=inner.fix()
v0=abs(inner.Volume())
# 앞 덩어리 속도 비워 물을 담음 (손잡이 홈 둘레 살 2.5)
fc=B(24.5,142.5,6.5,52.5,662.5,823.5).cut(Y(247.5,0,60)).cut(B(24.5,144.5,0,38.5,800.5,840)); fc=fc.cut(B(0,200,0,60,823.5,900))
base=tank.cut(fc)
cap=lambda z:sum(abs(q.intersect(B(0,200,0,600,600,z)).Volume()) for q in(inner,fc))-abs(inner.intersect(fc).intersect(B(0,200,0,600,600,z)).Volume())
print('속 부피',round(v0/1e3),'앞 칸',round(fc.Volume()/1e3)); 
for z in(806,824): print('물 높이',z,'전',round(inner.intersect(B(0,200,0,600,600,z)).Volume()/1e3),'후',round(cap(z)/1e3))
# 채움 구멍: 길이 가운데 (기울여도 물이 가장 덜 오르는 자리), 얕은 접시 4 mm
FX,FY=95.,298.
t=base.fuse(C(24,FX,FY,818,826).cut(C(22,FX,FY,820,827))).cut(C(22,FX,FY,820,830)).cut(C(7,FX,FY,800,830))
# 따르는 곳: 뒤 윗면, 마개 Ø34
PX_,PYY=112.,512.
t=t.fuse(C(20,PX_,PYY,816,826).cut(C(15,PX_,PYY,800,830))).cut(C(15,PX_,PYY,800,830)).cut(C(18,PX_,PYY,823,830))
capp=C(17.6,PX_,PYY,823.2,825.8).fuse(C(14.7,PX_,PYY,815,823.2)).fuse(B(PX_-3.5,PX_+3.5,PYY-34,PYY-15,825.0,825.8)).fuse(C(4,PX_,PYY-34,823.5,825.8))
t=t.cut(C(4.1,PX_,PYY-34,823.4,830)).cut(B(PX_-3.7,PX_+3.7,PYY-34,PYY-15,824.9,830))
print(t.isValid(),[round(s.Volume()/1e3) for s in t.Solids()],capp.isValid(),round(t.intersect(capp).Volume(),2),t.BoundingBox().zmax)
w=inner.cut(B(0,200,0,600,806,900)); w=w.fuse(fc.cut(B(0,200,0,600,806,900)))
import os; os.makedirs('tk',exist_ok=True)
for n,s in(('tank_body',t),('tank_front',front),('tank_cap',capp),('water',w)):
    cq.exporters.export(cq.Workplane().add(s),f'tk/{n}.step'); cq.exporters.export(cq.Workplane().add(s),f'tk/{n}.stl',tolerance=.03,angularTolerance=.06)
# 손잡이 안감: 천장은 두지 않음 (앞판 위 막대 z 834~849 뒤로 손가락을 걸어 당김)
ln=B(30.2,138.8,1.5,33.8,806.2,829.8).cut(B(31.4,137.6,0,32.6,807.4,840)).cut(front)
print('안감-물통 겹침',ln.intersect(t).Volume())
print('손잡이 안감',ln.isValid(),round(ln.Volume()/1e3,1)); cq.exporters.export(cq.Workplane().add(ln),'tk/grip_liner.stl',tolerance=.03); cq.exporters.export(cq.Workplane().add(ln),'tk/grip_liner.step')
