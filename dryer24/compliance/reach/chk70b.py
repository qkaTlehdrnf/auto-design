exec(open('/tmp/chk1.py').read().split("import pickle")[0])
import cadquery as cq
B=lambda s:[round(v,2) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
cy=lambda r,a,b:cq.Workplane('YZ').center(30,843.5).circle(r).extrude(b-a).translate((a,0,0)).val()
tip=cy(2,9.6,17.6); q=S['hose_fill'].intersect(tip); print('호스',B(S['hose_fill']),'나사 끝과 겹침',round(q.Volume(),2),B(q) if q.Volume()>0 else '')
for h in(2.0,2.5,3.0,3.5): print('머리+와셔',h,'통과',round(S['water_tank'].distance(cy(4,17.6,17.6+h)),2))
C=lambda x,z,r0,r1,a,b:(lambda f:f(r1).cut(f(r0)))(lambda r:cq.Workplane('XZ').center(x,z).circle(r).extrude(-(b-a)).translate((0,a,0)).val())
for x,z in((528,485),(528,575),(523,454),(523,606)):
  print((x,z),'머리 밑 막이 (r2.9~4.7, y-1~0)',round(S['finger_guard'].intersect(C(x,z,2.9,4.7,-1,0)).Volume(),1),'경첩 앞면',B(S['hinge_fixed'].intersect(C(x,z,2.9,4.7,-5,9)))[2:4],'막이',B(S['finger_guard'].intersect(C(x,z,2.9,6.5,-10,9)))[2:4])
for a,b in(('hinge_fixed','front_panel'),('hinge_tap_1','front_panel'),('hinge_tap_2','front_panel'),('blank_cover','front_panel')): print(a,b,round(S[a].distance(S[b]),3),round(S[a].intersect(S[b]).Volume(),2))
h=S['blank_cover']; q=h.intersect(cq.Workplane().box(70,20,360).translate((90,15.05,530)).val()); print('덮개 다리',[B(s) for s in q.Solids()])
print('고압선 덮개 앞쪽',[B(s) for s in S['harness_drive_cover'].intersect(cq.Workplane().box(30,6,20).translate((450,3,35)).val()).Solids()])
