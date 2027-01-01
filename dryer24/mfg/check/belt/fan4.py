src=open('plate4.py').read().split("print('움직이는 것'")[0];exec(src)
for n in('aux_fan_120','aux_fan_shroud','aux_condenser','motor_swing_spring','motor_swing_post'): q=S[n][1];print(n,[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
for dx in(0,-15,-31,-34):
    for dz in(0,):
        m=S['aux_fan_120'][0].translate(V(dx,0,dz));print('팬 옮김',dx,near(m,('aux_fan_120','motor_swing_spring','motor_swing_spring_legs'),5),'스프링 Ø38~',round(m.distance(cq.Solid.makeCylinder(19,72,V(575,518,140),V(0,1,0))),1),flush=True)
c=cq.Solid.makeCylinder(19,72,V(575,518,140),V(0,1,0));print('스프링 통 y518~590',near(c,('motor_swing_spring','motor_swing_spring_legs','motor_swing_pin_rear','aux_fan_120'),6))
