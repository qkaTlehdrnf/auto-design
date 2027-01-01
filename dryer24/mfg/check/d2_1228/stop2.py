exec(open('/root/mfg/check/d2_1228/stop.py').read().split("print([ (n")[0])
mv=lambda s,dy,dz:s.translate(V(0,dy,dz)); q=lambda a,b:round(a.intersect(b).Volume(),2)
H=L('hinge_tap_1'); C2=L('hinge_tap_2'); FP=L('front_panel')
ER=B2(585.5,592,5.1,7.6,627.3,628.5); EL=B2(8,14.5,5.1,7.6,638.3,639.5)
print('턱 자리 오른',hit(ER,()),'왼',hit(EL,()))
print('왼 조각 바깥 혀',[bb(s) for s in C2.intersect(B2(7,15,3,9,600,640)).Solids()])
for dz in(0,5,9,10,10.2,10.4,11): print(dz,'오른',q(mv(H,0,dz),ER),q(mv(H,-3,dz),ER),'왼',q(mv(C2,0,dz),EL),'앞판',q(mv(FP,0,dz),ER),q(mv(FP,0,dz),EL))
# 왼 옆판 따기 + 뒤 턱 높임, 떼는 길
SL=L('side_panel_L'); print('뒤 턱',[bb(s) for s in SL.intersect(B2(-1,20,645.35,647,840,850)).Solids()])
N=SL.cut(B2(9,15.9,626,645.35,848,850)).fuse(B2(9,15.8,645.4,646.2,846,848.4))
A=L('top_panel').fuse(L('top_corner_foam_L'),L('top_corner_foam_R')); 
if 'top_slide_hook' in BD: A=A.fuse(L('top_slide_hook'))
R=lambda dx,a,dy,dz=0:A.translate(V(dx,0,0)).rotate(V(0,645.6,849.5),V(1,645.6,849.5),-a).translate(V(0,dy,dz))
for p in((0,0,0),(-2,0,0),(-4.6,0,0),(-4.6,1,0),(-4.6,1,-2),(-4.6,1,-4),(-4.6,4,-4),(-4.6,8,-4),(-4.6,12,-4),(-4.6,12,-6,15)):
    a=R(*p); print(p,'왼',[(round(s.Volume(),2),bb(s)) for s in a.intersect(N).Solids() if s.Volume()>.2],'오른',[(round(s.Volume(),2),bb(s)) for s in a.intersect(L('side_panel_R')).Solids() if s.Volume()>.2])
