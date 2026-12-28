import trimesh,glob,os,numpy as np
from trimesh.collision import CollisionManager as CM
P='/mnt/project-files/dryer24/hp10/out/parts/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in sorted(glob.glob(P+'*.stl'))}
cm=CM()
for k,m in M.items(): cm.add_object(k,m)
def T(nm,x0,x1,y0,y1,z0,z1,skip=()):
    b=trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]]); _,s=cm.in_collision_single(b,return_names=True); s=[q for q in s if not any(q.startswith(w) for w in skip)]
    # 상자 안에 통째로 든 것
    s+=[k for k,m in M.items() if (m.bounds[0]>[x0,y0,z0]).all() and (m.bounds[1]<[x1,y1,z1]).all()]
    print(nm,sorted(set(s)) or '빔',flush=True)
for y in(590,600,615): T(f'위쪽 이음 자리 x20~120 z750~828 y{y}~645.5',20,120,y,645.5,750,828)
T('위쪽 x24~116 z785~828',24,116,588,645.5,785,828)
for h in(720,735,750,765): T(f'위쪽 z{h}~',24,116,588,645.5,h,820)
print('앞에서 뒤로 가는 길 (왼벽 x 8~20)'); 
for h in(790,805,820,830): T(f'x18~30 y440~566 z{h}',18,30,440,566,h,h+12); T(f'칸막이 앞 x5~16 z{h}',5,16,440,566,h,h+12); T(f'x30~42 {h}',30,42,440,586,h,h+12)
print('아래 이음')
for d in(20,30,40,60,100): T(f'오목 컵 깊이 {d} x50~112 z155~235',50,112,646-d,645.9,155,235,('drain_port','hose_pump','hose_fill'))
T('바깥 고리 둘레 y647.2~659 x50~112 z155~240',50,112,647.2,659,155,240)
for k in M:
    if any(w in k for w in('drain','hose','stiff','rear_panel','tank_housing','top_','water_tank','harness_ui','hv','ntc_amb','kick','plinth','cordset','power')): print(k,M[k].bounds.round(1).tolist())
for z in(322,332,342):
    for y in(12,20): T(f'하네스 y{y} z{z}',14,582,y-5,y+5,z-5,z+5)
T('하네스 오른쪽 x578',573,583,7,19,332,790)
T('NTC 선 길 앞 아래 오른쪽',535,560,6,16,57,67)
