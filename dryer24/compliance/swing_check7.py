"""인증 231절: 일곱째 판 STEP, 231절: 일곱째 판 팬 통·스프링"""
import cadquery as cq,json
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/'
names=[n if isinstance(n,str) else n['name'] for n in json.load(open(H+'out/parts.json'))]
P={n:cq.importers.importStep(D+n+'.step').val() for n in names}
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
for n in names:
    if n.startswith(('motor_','drum_motor','defl','aux_','spine','capillary','hp_module_upper')):print(n,len(P[n].Solids()),bb(P[n]))
def near(s,L,ign=()):
    B=s.BoundingBox();o=[]
    for m,q in P.items():
        if m in ign:continue
        k=q.BoundingBox()
        if k.xmin>B.xmax+L or k.xmax<B.xmin-L or k.ymin>B.ymax+L or k.ymax<B.ymin-L or k.zmin>B.zmax+L or k.zmax<B.zmin-L:continue
        d=s.distance(q)
        if d<L:o.append((round(d,1),m))
    return sorted(o)
SW=['drum_motor','motor_swing_plate','drum_motor_cradle','motor_swing_spring_tab','motor_earth_bracket','motor_earth_spring','drum_motor_pulley']
for a in(-14.5,0,14.5):
    print('==',a)
    for n in('drum_motor_cradle','motor_swing_plate','motor_swing_spring_tab'):
        s=P[n].rotate(cq.Vector(575,0,140),cq.Vector(575,1,140),-a)
        print('  ',n,near(s,16 if 'cradle' in n else 6,set(SW)|{'drum_belt'}),flush=True)
for n in names:
    if n in('motor_swing_spring','aux_fan_120','aux_fan_shroud') or ('guard' in n and 'swing' in n) or n in('motor_swing_post','motor_swing_pin_rear','motor_swing_spring_legs','aux_duct_foam','capillary_cap'):print(n,near(P[n],18,{n}),flush=True)
