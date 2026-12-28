exec(open('fs.py').read().split("FS=[")[0])
import sys
def hits(a,stat,T=np.eye(4)): return sorted(mg(stat).in_collision_single(a,T,return_names=True)[1])
for n in('hinge_reinf_1','hinge_reinf_spare_1','hinge_reinf_2','hinge_reinf_spare_2','hinge_frame_leaf_2','spare_side_plugs'): print(n,A[n].bounds.round(1).tolist())
# 물통 앞 단면(xz) 과 예비 보강판의 겹침
from shapely.geometry import Polygon,box as sb
from shapely.ops import unary_union
def sec(m,y):
    s=m.section(plane_origin=(0,y,0),plane_normal=(0,1,0)); 
    if s is None: return None
    ps=[]
    for l in s.discrete:
        if len(l)>3: ps.append(Polygon([(p[0],p[2]) for p in l]).buffer(0))
    ps.sort(key=lambda p:-p.area); r=None
    for p in ps: r=p if r is None else r.symmetric_difference(p)
    return r
for r in('hinge_reinf_spare_2',):
    b=A[r].bounds; R=sb(b[0][0],b[0][2],b[1][0],b[1][2])
    for y in(6,8,15,30,49,51,60,100,300):
        t=sec(A['water_tank'],y); i=t.intersection(R); print('물통 단면 y',y,'z최저 %.1f'%t.bounds[1],'겹침',round(i.area,1),[round(v,1) for v in i.bounds] if i.area else '')
fp=sec(A['front_panel'],0.4)
for y in(6,30,100): 
    t=sec(A['water_tank'],y); print('앞판 구멍과 물통 겹침 y',y,round(t.intersection(fp).area,2))
# h12 에서도?
A2={n:trimesh.load('/tmp/h12/hp10/out/parts/'+n+'.stl',force='mesh') for n in('water_tank','hinge_reinf_1','hinge_reinf_2','side_panel_L','tank_full_reed')}
for n in A2: print('h12',n,A2[n].bounds.round(1).tolist())
c=CM(); c.add_object('s',A2['side_panel_L'])
for y in(-290,-295,-300,-305,-310):
    T=np.eye(4);T[1,3]=y; print('h12 리드',y,c.in_collision_single(A2['tank_full_reed'],T), '새',mg(['side_panel_L']).in_collision_single(A['tank_full_reed'],T))
for z in(637,785):
    s=A['side_panel_L'].section(plane_origin=(0,0,z),plane_normal=(0,0,1)); v=s.vertices; v=v[v[:,1]<20]; print('옆판 앞 테두리 z',z,'x 최대',v[:,0].max().round(1))
# 앞 칸막이 판면 y, 앞쪽 커넥터 자리
b=A['front_bulkhead']
for p in((529,357),(529,372),(510,372),(545,357),(480,370)):
    l=b.ray.intersects_location([[p[0],-20,p[1]]],[[0,1,0]])[0]; print('판면',p,np.unique(l[:,1].round(1)))
st=[n for n in P if P[n]['step']<=30 and n not in('fire_sense_conn','front_bulkhead')]
c=mg(st); ok=[]
for x in range(470,582,6):
    for z in range(330,470,6):
        bx=trimesh.creation.box(bounds=[[x-14,26,z-10],[x+14,42,z+10]])   # 커넥터 + 전선 굽힘
        if not c.in_collision_single(bx): ok.append((x,z))
print('앞 칸막이 앞쪽 28x16x20 빈 자리 수',len(ok),ok[:12],'...',ok[-5:])
