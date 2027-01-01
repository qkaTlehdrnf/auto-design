"""인증 235절: 여덟째 판 STEP (13:48 UTC). 흔들 묶음, 보조 팬 통, 스프링 받침, 모세관 둘레 거리"""
import cadquery as cq,json
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/'
names=[n if isinstance(n,str) else n['name'] for n in json.load(open(H+'out/parts.json'))]
P={n:cq.importers.importStep(D+n+'.step').val() for n in names}
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
KEY=('motor_','drum_motor','aux_','capillary','cap_','hp_module_upper','hp_pallet','filter_drier','harness_drive','ntc_cond')
for n in names:
    if n.startswith(KEY):print(n,len(P[n].Solids()),bb(P[n]))
print('나사',[n for n in names if n.startswith('scr_') and any(k in n for k in('cap','post','pal','fan'))])
def near(s,L,ign=()):
    B=s.BoundingBox();o=[]
    for m,q in P.items():
        if m in ign:continue
        k=q.BoundingBox()
        if k.xmin>B.xmax+L or k.xmax<B.xmin-L or k.ymin>B.ymax+L or k.ymax<B.ymin-L or k.zmin>B.zmax+L or k.zmax<B.zmin-L:continue
        d=s.distance(q)
        if d<L:o.append((round(d,2),m))
    return sorted(o)
SW=['drum_motor','motor_swing_plate','drum_motor_cradle','motor_earth_bracket','motor_earth_spring','drum_motor_pulley','motor_swing_damper']
rot=lambda s,a:s.rotate(cq.Vector(575,0,140),cq.Vector(575,1,140),-a)
for a in(-14.5,0,14.5):
    print('==',a)
    for n in('drum_motor_cradle','motor_swing_plate','drum_motor'):
        print('  ',n,near(rot(P[n],a),16 if 'cradle' in n else 8,set(SW)|{'drum_belt'}),flush=True)
LG=P['motor_swing_spring_legs'].Solids()
for s in LG:
    print('다리',bb(s),near(s,12,{'motor_swing_spring_legs'}))
    for a in(-14.5,14.5):print('   ',a,near(rot(s,a),6,{'motor_swing_spring_legs'}),flush=True)
for n in('motor_swing_spring','motor_swing_post','motor_swing_wire_guard','motor_post_link','aux_fan_120','aux_fan_shroud','aux_fan_duct_box','aux_duct_foam','harness_drive','harness_drive_pclip','harness_drive_sleeve3','filter_drier','pipe_liquid','ntc_cond_out_wire','capillary_cap'):
    print(n,near(P[n],14,{n}),flush=True)
for n in('capillary_tube','capillary_foam'):
    for s in P[n].Solids():print(n,bb(s),near(s,26,{n}),flush=True)
