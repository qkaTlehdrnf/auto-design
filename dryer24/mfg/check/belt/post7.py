"""일곱째 판: 기둥 힘, 고정 다리가 기대는 혀, 통 (금형)"""
src=open('plate4.py').read().split("print('움직이는 것'")[0];exec(src)
p=S['motor_swing_post'][0]
def sec(s,pl,at,w=.4):
    b={'z':(300,300,w),'y':(300,w,300),'x':(w,300,300)}[pl];o=s.intersect(cq.Workplane('XY').box(*b).translate((575 if pl!='x' else at,555 if pl!='y' else at,90 if pl!='z' else at)).val())
    return [[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)] for q in(a.BoundingBox() for a in o.Solids())]
for z in(22.5,30,60,80,90,100,110,130,150): print('기둥 z',z,sec(p,'z',z))
for y in(516.5,530,560,585,589.5): print('기둥 y',y,sec(p,'y',y))
f=S['aux_fan_shroud'][0]
for z in(60,100,140,210): print('통 z',z,[[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax)] for q in(a.BoundingBox() for a in f.intersect(cq.Workplane('XY').box(300,60,.4).translate((500,593,z)).val()).Solids())])
for n in('aux_fan_shroud','motor_swing_pin_rear','motor_swing_spring','motor_swing_wire_guard','motor_swing_post'): print(n,near(S[n][0],(n,),9))
print('기둥 나사 자리',[ (n,near(S[n][0],(n,),2)) for n in S if 'weldnut' in n][:12])
