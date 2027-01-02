"""인증 260절: 열째 판 17:33 UTC STEP 과 롤러 가지 2판 거리. 실행: python3 -B swing_check10.py"""
import cadquery as cq,json,os
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/';G=H+'branch_roller/parts/'
names=list(json.load(open(H+'out/parts.json')))
P={n:cq.importers.importStep(D+n+'.step').val() for n in names if os.path.exists(D+n+'.step')}
print('없는 STEP',[n for n in names if n not in P])
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
def near(s,L,ign=(),Q=P):
    B=s.BoundingBox();o=[]
    for m,q in Q.items():
        if m in ign:continue
        k=q.BoundingBox()
        if k.xmin>B.xmax+L or k.xmax<B.xmin-L or k.ymin>B.ymax+L or k.ymax<B.ymin-L or k.zmin>B.zmax+L or k.zmax<B.zmin-L:continue
        d=s.distance(q)
        if d<L:o.append((round(d,2),m))
    return sorted(o)
for n in('evap_in_stub','ntc_evap_in','ntc_evap_in_clip'):print(n,bb(P[n]),near(P[n],8,{n}),flush=True)
for n in('pipe_aux_out','aux_pclip','dis_pclip_1','dis_pclip_2','pipe_discharge'):print(n,bb(P[n]),near(P[n],12,{n}),flush=True)
for n in('harness_sensor','harness_drive','harness_drive_pclip','harness_drive_sleeve3','harness_hv_sleeve'):print(n,bb(P[n]),near(P[n],6,{n}),flush=True)
print('센서~고압 묶음',round(P['harness_sensor'].distance(P['harness_drive']),1))
for n in names:
    if 'clip' in n and 'pclip' in n:print('P클립',n,bb(P[n]))
B={f[:-5]:cq.importers.importStep(G+f).val() for f in os.listdir(G) if f.endswith('.step')}
OUT={'drum_spider','drum_hub','bearing_housing','bearing_6204','bearing_doubler','bearing_doubler_rear','circlip_DIN471_20'}
Q={**{k:v for k,v in P.items() if k not in OUT},**B}
print('== 가지')
for n in B:
    if n in('side_panel_L','side_panel_R','rear_bulkhead') or 'weldnut' in n:continue
    print(n,bb(B[n]),near(B[n],8,{n},Q),flush=True)
T='/mnt/project-files/dryer24/hp10/qa_inputs/rear_bearing_press_0101/'
c={n:cq.importers.importStep(T+n+'.step').val() for n in('bearing_cup_press','bearing_cup_tie','drum_rear_head_t12')}
R={k:v for k,v in P.items() if k not in('bearing_housing','bearing_doubler','bearing_doubler_rear')};R.update(c)
for n in('bearing_cup_press','bearing_cup_tie'):print(n,bb(c[n]),near(c[n],20,{n},R),flush=True)
