"""여섯째 판 (11:02): 흔들기, 받침 내림/올림, 핀·공구 길, 받침판 살, 길잡이 통"""
src=open('plate4.py').read().split("print('움직이는 것'")[0].replace("q.zmin<320","q.zmin<330");exec(src)
cyl=lambda d,a,b,x,z:cq.Solid.makeCylinder(d/2,b-a,V(x,a,z),V(0,1,0))
for t in(-14.5,0,14.5):
    for n in('motor_swing_plate','motor_swing_collar_1','drum_motor','drum_motor_cradle','motor_swing_spring_tab'): print(t,n,near(R(S[n][0],t),('motor_swing_post','motor_swing_pin_rear'),4),flush=True)
P=(550.,282.);pl=R(S['motor_swing_plate'][0],-14.5);br=S['defl_pulley_bracket'][0].fuse(S['idler_pulley'][0])
for a in(0,5,10,15,20,25): b=R(br,a,P);print('받침 내림',a,'핀 자리 귀까지',round(b.distance(pl),1),near(b,('drive_bracket','defl_pulley_bracket','idler_pulley'),3),flush=True)
for nm,p,d in(('왼 나사',(486,282),12),('오른 나사',(550,282),12),('핀',(575,243),8),('당김 -14.5',(553,255),8),('당김 0',(525,246),8),('당김 +13',(501,232),8),('당김 +13 위',(500,237),8)): print(nm,p,[(n,dd) for dd,v,n in near(cyl(d,388,645,*p),('rear_panel',),9) if dd==0],flush=True)
db=S['drive_bracket'][0]
for z in(242,): 
    for x0,x1 in((455,500),(560,600)):
        sl=db.intersect(cq.Workplane('XY').box(x1-x0,30,.5).translate(((x0+x1)/2,392,z)).val());print('살',z,[[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax)] for q in(a.BoundingBox() for a in sl.Solids())])
def circ(s): return sorted({(round(f.BoundingBox().center.x,1),round(f.BoundingBox().center.z,1),round(f.BoundingBox().xlen,1),round(f.BoundingBox().zlen,1)) for f in s.Faces() if f.geomType()=='CYLINDER' and f.BoundingBox().ylen<5 and 4<f.BoundingBox().xlen<12})
print('판',circ(S['motor_swing_plate'][0]));print('받침판',circ(db))
d=S['aux_fan_shroud'][0];q=d.BoundingBox();print('통',[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)],'부피',round(d.Volume()),'덩이',len(d.Solids()))
for y in(589,592,595,599): 
    sl=d.intersect(cq.Workplane('XY').box(400,.4,400).translate((500,y,130)).val());print('단면 y',y,round(sl.Volume()/.4),[[round(v) for v in(b.xmin,b.xmax,b.zmin,b.zmax)] for b in(a.BoundingBox() for a in sl.Solids())])
print('통 이웃',near(d,(),9));print('팬 이웃',near(S['aux_fan_120'][0],('aux_fan_shroud',),5));print('스프링 이웃',near(S['motor_swing_spring'][0],('motor_swing_spring',),8))
for n,(s,b) in S.items():
    if 'guard' in n: print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],len(s.Solids()))
