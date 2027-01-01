"""인증 236절: 아홉째 판 STEP (15:03 UTC). 흔들 묶음, 보조 팬 통, 스프링 받침, 모세관 둘레 거리"""
import cadquery as cq,json
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/'
names=[n if isinstance(n,str) else n['name'] for n in json.load(open(H+'out/parts.json'))]
P={n:cq.importers.importStep(D+n+'.step').val() for n in names}
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
def near(s,L,ign=()):
    B=s.BoundingBox();o=[]
    for m,q in P.items():
        if m in ign:continue
        k=q.BoundingBox()
        if k.xmin>B.xmax+L or k.xmax<B.xmin-L or k.ymin>B.ymax+L or k.ymax<B.ymin-L or k.zmin>B.zmax+L or k.zmax<B.zmin-L:continue
        d=s.distance(q)
        if d<L:o.append((round(d,2),m))
    return sorted(o)
SW=['drum_motor','motor_swing_plate','drum_motor_cradle','motor_earth_bracket','motor_earth_spring','drum_motor_pulley','motor_swing_damper','drum_belt']
SW+=[n for n in names if n.startswith('motor_swing_collar') or n=='motor_swing_stop_ring']
mv=[n for n in names if 'cradle' in n or n.startswith(('scr_cradle','scr_mot','cradle_'))]
print('흔들 묶음 나사 후보',mv,[n for n in names if 'scr' in n][:40])
rot=lambda s,a:s.rotate(cq.Vector(575,0,140),cq.Vector(575,1,140),-a)
for n in('drier_clip_1','drier_clip_2','filter_drier','capillary_cap','cap_clip_bar','capillary_clip_corner'):print(n,bb(P[n]),near(P[n],12,{n}),flush=True)
for n in('ntc_cond_out_wire','ntc_cond_out'):print(n,bb(P[n]),near(P[n],14,{n}),flush=True)
for n in('capillary_tube','capillary_foam'):
    for q in P[n].Solids():print(n,bb(q),near(q,22,{n}),flush=True)
for n in names:
    if n.startswith('hold_'):print(n,bb(P[n]),round(P[n].Volume()),near(P[n],8,{n}),flush=True)
for n in('power_cord','door_switch','fire_sense_conn','overflow_probe','cmp_terminal_cover','motor_swing_wire_guard','motor_swing_post','motor_swing_spring','harness_drive_sleeve3','harness_drive_pclip'):print(n,bb(P[n]),near(P[n],6,{n}),flush=True)
for a in(-14.5,0,14.5):
    print('==',a)
    for n in mv+['motor_swing_plate']:
        print('  ',n,near(rot(P[n],a),16 if 'cradle' in n else 8,set(SW)|set(mv)),flush=True)
