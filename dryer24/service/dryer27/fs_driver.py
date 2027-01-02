from fs_acc import *
G=["front_bulkhead","front_lip_ring","front_felt_seal","roller_bracket_1","roller_bracket_2","tank_housing","lint_housing","drum_roller_2","roller_spacer_f_2","roller_spacer_r_2","lint_felt_bridge","harness_sensor","front_felt_foam","moisture_bars"]
M=('fire_sense_holder','fire_sense_screw','fire_sense_foam','ntc_fire','ntc_air_out','thermal_fuse')
skip=[n for n in J if n not in G]
for nm,b in(('뒤로 라쳇 (x521~541, y67~200, 높이 18)',cq.Solid.makeBox(20,133,18,V(520.5,67,270))),('뒤로 얇은 렌치 (x521~533)',cq.Solid.makeBox(12,133,18,V(520.5,67,270))),('아래로 (x521~541, z160~288)',cq.Solid.makeBox(20,18,128,V(520.5,66,160))),('비스듬한 봉',None)):
    if b:print(nm,hit(b,skip))
for a in(10,20,30,40):
  import math
  for ax,d in(('뒤',V(math.cos(math.radians(a)),math.sin(math.radians(a)),0)),('아래',V(math.cos(math.radians(a)),0,-math.sin(math.radians(a))))):
    print(ax,a,hit(cq.Solid.makeCylinder(3.5,120,V(520.5,75,279),d),skip))
b=L('roller_bracket_2')
for z in(262,270,279,288):
    s=b.intersect(cq.Solid.makeBox(170,70,1,V(515,55,z)));print(z,[[round(v) for v in(q.BoundingBox().xmin,q.BoundingBox().xmax,q.BoundingBox().ymin,q.BoundingBox().ymax)] for q in s.Solids()])
