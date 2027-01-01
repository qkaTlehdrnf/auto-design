from plate8 import *
n='drum_motor_cradle';print(n,bb(S[n][1]),near(S[n][0],(n,)))
for y in(512,513.5,514.8,517,519,521,523,526,528): print(' y',y,sec(n,'y',y))
for x in(505,520,532.5,545,560,575,583): print(' x',x,sec(n,'x',x))
c=S[n][0].intersect(cq.Workplane('XY').box(20,40,60).translate((532.5,520,150)).val());print('혀 둘레',[bb(a.BoundingBox()) for a in c.Solids()])
p=S['motor_swing_post'][0]
print('기둥 덩이',[(bb(a.BoundingBox()),round(a.Volume())) for a in p.Solids()])
for a in(('왼 살',571.5),('벽 가운데',578),('오른 살',584.5),('혀',586.5)): print(a[0],sec('motor_swing_post','x',a[1],.2))
for y in(500,510,517,550,569,575,580,587): print('기둥 y',y,sec('motor_swing_post','y',y,.2))
import json
F=json.load(open('/mnt/project-files/dryer24/hp10/out/fasteners.json'))
for f in F:
    if any(k in json.dumps(f) for k in('post','auxfan','link','shroud','cap_','hat')): print(f.get('name'),f.get('spec','')[:50],f.get('p'),f.get('thread_into'),str(f.get('clamps'))[:120])
g=S['motor_swing_wire_guard'][0];print('막이',[bb(a.BoundingBox()) for a in g.Solids()])
for z in(110,140,169): print(z,sec('motor_swing_wire_guard','z',z))
for k in S:
    if 'hv' in k or 'pclip' in k or 'sleeve' in k or 'break' in k or 'shield' in k: print(k,bb(S[k][1]),near(S[k][0],(k,),5,5))
