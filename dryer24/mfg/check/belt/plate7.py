"""일곱째 판 (11:51)"""
src=open('plate4.py').read().split("print('움직이는 것'")[0].replace("q.zmin<320","q.zmin<340");exec(src)
bb=lambda b:[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]
for n in sorted(S):
    if 'swing' in n or n in('aux_fan_shroud','aux_fan_120','aux_bracket','capillary_cap','capillary_spool','capillary_tube','hp_module_upper','aux_duct_foam','aux_condenser','drum_motor_cradle','motor_earth_bracket'): print(n,'덩이',len(S[n][0].Solids()),[bb(x.BoundingBox()) for x in S[n][0].Solids()][:5 if n!='aux_condenser' else 0],round(S[n][0].Volume()))
P=(550.,282.);pl=R(S['motor_swing_plate'][0],-14.5);br=S['defl_pulley_bracket'][0].fuse(S['idler_pulley'][0])
print('받침 내림 ~ 귀',{a:round(R(br,a,P).distance(pl),1) for a in(0,10,20,25)},'운전',{t:round(R(S['motor_swing_plate'][0],t).distance(br),1) for t in(-13,-8,-3,0,5,13)})
mv=[n for n in S if n.startswith(('drum_motor','motor_earth','motor_swing_plate','motor_swing_collar','motor_swing_stop','motor_swing_spring_tab','motor_swing_spring_leg'))]
for t in(-14.5,0,14.5):
    for n in mv:
        if n in('drum_motor','drum_motor_cradle','motor_earth_bracket','motor_earth_spring') or 'spring' in n: print(t,n,near(R(S[n][0],t),(),4),flush=True)
for n in('motor_swing_spring','motor_swing_spring_legs','motor_swing_post','aux_fan_shroud','capillary_cap','capillary_spool'): print('이웃',n,near(S[n][0],(n,),8))
