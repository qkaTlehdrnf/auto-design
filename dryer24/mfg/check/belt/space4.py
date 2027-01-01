import re
src=open('plate4.py').read().split("print('움직이는 것'")[0];exec(src)
c=S['pipe_discharge'][0]
cyl=lambda d,a,b,x,z:cq.Solid.makeCylinder(d/2,b-a,V(x,a,z),V(0,1,0))
for x in(482,486,490,494):
    for z in(276,282,288): print('왼 나사',x,z,{n:d for d,v,n in near(cyl(1,386,640,x,z),('rear_panel','drive_bracket','defl_pulley_bracket'),3)},flush=True)
# 모터 훑은 자리
sw=[R(S[n][0],t) for n in('drum_motor','drum_motor_cradle') for t in(-14.5,-7,0,7,14.5)]
sk=('motor_swing_spring','motor_swing_spring_legs','drive_bracket','rear_panel')
print('가로 통 Ø30: 왼쪽 끝 x ~ 560 이 비는 가장 긴 길이')
for z in(200,212,224,236):
    for y in(405,440,475,510,540):
        for x0 in(380,410,440,470,500):
            b=cq.Solid.makeCylinder(15,560-x0,V(x0,y,z),V(1,0,0))
            h=[n for d,v,n in near(b,sk,9) if d==0]+(['모터'] if any(b.distance(m)<2 for m in sw) else [])
            if not h: print(z,y,'x',x0,'~560 빔',flush=True);break
        else: print(z,y,'막음',h[:4],flush=True)
