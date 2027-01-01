"""스프링 다리 힘, 감겨 길어지는 양, 제안: 뒤 벽까지 있는 ㄷ 자 기둥 + 심봉"""
src=open('plate4.py').read().split("print('움직이는 것'")[0];exec(src)
E0=206000
for d,D,N in((6.5,31.5,9),(6.5,31.5,8.5)):
    k=E0*d**4/(64*D*N)/1000;C=D/d;Ki=(4*C*C-C-1)/(4*C*(C-1))
    for M13 in(17.7,20.9):
        o=[]
        for t,lv in((13,42.8),(0,47.9),(-13,51.2),(-14.5,51.4)):
            M=M13+k*math.radians(13-t);o.append((t,round(M,1),'T0',round(M*500/lv),'축',round(M*1000/lv),'MPa',round(Ki*32*M*1000/math.pi/d**3)))
        print(d,N,'률',round(k,1),'Ki',round(Ki,2),o,'감긴 몸 길이',round((N+1)*d+M/k/2/math.pi*d,1))
for r in(13.5,18,45): print('다리 닿는 반지름',r,'힘 N',round(27400/r))
def bx(a,b,c,d,e,f): return cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
sk=('motor_swing_spring','motor_swing_spring_legs','motor_swing_spring_tab','motor_swing_wire_guard','motor_swing_post','motor_swing_pin_rear')
print('뒤 벽 x571~585 y588~591',near(bx(571,585,588,591,21.2,152),sk,5))
leg=bx(527,575,520,526.5,153,159.5)
for t in(-14.5,0,14.5): print('움직이는 다리 (왼쪽 45)',t,near(R(leg,t),sk+('drum_motor_cradle',),4),'모터',[ (n,round(S[n][0].distance(leg),1)) for n in('drum_motor','motor_earth_bracket','motor_earth_spring')] if t==0 else '')
print('심봉 Ø12 y515~591',near(cq.Solid.makeCylinder(6,76,V(575,515,140),V(0,1,0)),sk,4))
q=S['motor_swing_spring_legs'][0]; print('그린 다리',[[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)] for b in(x.BoundingBox() for x in q.Solids())])
