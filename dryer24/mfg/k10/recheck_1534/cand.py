import trimesh,json,numpy as np
from trimesh.collision import CollisionManager
R='/tmp/h11b/hp2/out/';O=R+'parts/';P=json.load(open(R+'parts.json'))
ld=lambda n:trimesh.load(O+n+'.stl')
A={n:ld(n) for n in P}
def mg(ns):
    m=CollisionManager()
    for n in ns:m.add_object(n,A[n])
    return m
full=mg(P); early=mg([n for n in P if P[n]['step']<=11.6 and n!='base_pan']); eb=mg([n for n in P if P[n]['step']<=11.6 and n!='base_pan'])
def cyl(x,y,r,a,b):return trimesh.creation.cylinder(radius=r,segment=[[x,y,a],[x,y,b]],sections=24)
def box(x,y,w,a,b):return trimesh.creation.box(extents=[w,w,b-a],transform=trimesh.transformations.translation_matrix([x,y,(a+b)/2]))
q=lambda m,s:sorted(m.in_collision_single(s,return_names=True)[1])
print('밖 귀 후보: 귀(14x14x1.6)+나사머리 전체 충돌 / Ø12 공구 (step<=11.6)')
for x,y in((40,30),(60,30),(120,30),(110,30),(40,300),(60,300),(110,300),(120,300),(28,300)):
    print((x,y),q(full,box(x,y,14,21.4,27)),q(early,cyl(x,y,6,24,370)), '아래 바닥', np.unique(A['base_pan'].ray.intersects_location([[x,y,60]],[[0,0,-1]])[0][:,2].round(1)).tolist())
print('위치 구멍 후보: 핀 Ø14 z20~32')
for x,y in((60,290),(60,315),(60,330),(60,345)):print((x,y),q(full,cyl(x,y,7,21.4,32)))
print('모듈 앞왼쪽 나사 옮길 자리 (y>290)')
for y in(270,300,305,310,320):print(y,q(full,box(141,y,14,21.4,27)),q(eb,cyl(141,y,6,28.5,370)))
h=A['hp_module_lower'];s=h.section([0,0,1],[0,0,23.5])
v=h.vertices;print('하우징 y300~320 최소 x',v[(v[:,1]>240)&(v[:,1]<330)&(v[:,0]<175)].round(1)[:40].tolist())
# 전기함 옆판 옆 틈, 드럼 옆 틈
d=A['drum_shell'].bounds; print('드럼',d.round(1).tolist())
for n in('side_panel_L','side_panel_R','base_pan','top_panel','rear_panel','fan_scroll'):
    if n in A:print(n,A[n].bounds.round(1).tolist())
print([ (n,P[n].get('mass')) for n in P if 'pcb' in n or 'ntc_amb' in n or 'door_s' in n or 'gnd' in n or 'ground' in n]); print(list(P.items())[0])
