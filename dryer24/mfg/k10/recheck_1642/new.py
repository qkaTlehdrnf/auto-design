import trimesh,numpy as np,json,math
from trimesh.collision import CollisionManager as CM
O='/tmp/h12/hp10/out/parts/';P=json.load(open('/tmp/h12/hp10/out/parts.json'));F=json.load(open('/tmp/h12/hp10/out/fasteners.json'));F=F if isinstance(F,list) else list(F.values())
L=lambda n:trimesh.load(O+n+'.stl',force='mesh')
A={n:L(n) for n in P}
def mg(ns):
    c=CM(); [c.add_object(n,A[n]) for n in ns]; return c
H=[n for n in P if 'hall' in n]
for n in H: 
    v=A[n].vertices; r=np.hypot(v[:,0]-300,v[:,2]-538); print(n,'단계',P[n]['step'],'반지름',r.min().round(1),r.max().round(1),'y',A[n].bounds[:,1].round(1),P[n].get('mat','')[:40], str(P[n].get('note',''))[:220])
for n in('drum_shell','drum_rear_head','drum_belt','rear_bulkhead','rear_felt_seal','fan_housing_front','rear_duct'):
    v=A[n].vertices; r=np.hypot(v[:,0]-300,v[:,2]-538); print(n,P[n]['step'],'r',r.min().round(1),r.max().round(1),'y',A[n].bounds[:,1].round(1))
s=mg(['drum_hall_sensor']); 
print('센서-자석 거리(제자리)',{m:round(s.min_distance_single(A[m]),1) for m in('drum_hall_magnet_1','drum_hall_magnet_2')},'받침-자석함',round(mg(['drum_hall_carrier']).min_distance_single(A['drum_hall_mag_holder_1']),2))
mv=['drum_hall_magnet_1','drum_hall_magnet_2','drum_hall_mag_holder_1','drum_hall_mag_holder_2']
st=[n for n in P if n not in mv and P[n]['step']!=16 and n not in('drum_shell','drum_rear_head','drum_hub','drum_spider','drum_front_ring','drum_lifters_x3','drum_belt')]
c=mg(st); mind={}
for a in range(0,360,3):
    T=trimesh.transformations.rotation_matrix(math.radians(a),[0,1,0],[300,0,538])
    for m in mv[2:3]:
        d,nm=c.min_distance_single(A[m],T,return_name=True)
        if d<mind.get(nm,99): mind[nm]=d
print('돌 때 자석함 최소 틈',{k:round(v,2) for k,v in sorted(mind.items(),key=lambda t:t[1])[:6]})
# 센서 묶음 뒤에서 꽂기
S=['drum_hall_sensor','drum_hall_carrier']; stp=P['drum_hall_carrier']['step']
for lim in(stp,P['rear_duct']['step'],27.9,99):
    c=mg([n for n in P if P[n]['step']<=lim and n not in S+['drum_hall_conn']]); hits=set()
    for y in(1,2,5,10,15,20,30,45,60,80,120):
        T=np.eye(4);T[1,3]=y
        for m in S: hits|=set((y,q) for q in c.in_collision_single(A[m],T,return_names=True)[1])
    print('단계',lim,'까지 있을 때 센서 뒤로 빼기',sorted(hits)[:5])
def cyl(x,y,r,a,b): return trimesh.creation.cylinder(radius=r,segment=[[x,y,a],[x,y,b]],sections=32)
c=mg([n for n in P if P[n]['step']<=11.6 and n!='base_pan'])
for f in F:
    if 'ebox_' in f['name'] and 'lid' not in f['name']:
        s=np.array(f['p'],float)-np.array(f['axis'],float)*4.2; print(f['name'],{2*r:sorted(c.in_collision_single(trimesh.creation.cylinder(radius=r,segment=[s,s-np.array(f['axis'],float)*350],sections=24),return_names=True)[1]) for r in(3.5,5,6)})
o=A['base_pan'].ray.intersects_location([[60+d,330,100] for d in(0,4,6,12)],[[0,0,-1]]*4); print('위치 구멍 (60,330) 지나는 광선',4-len(set(o[1].tolist())))
print('자석 자리 나사',[ (f['name'],np.round(f['p'],1).tolist()) for f in F if 'hall' in f['name'] or 'mag' in f['name']])
for m in S:
    for y in(26,28,30,32,35):
        T=np.eye(4);T[1,3]=y; c=mg(['rear_bulkhead']); h,dt=c.in_collision_single(A[m],T,return_data=True); print(m,y,h,[round(d.depth,3) for d in dt][:3],[d.point.round(1).tolist() for d in dt][:3])
s=A['rear_bulkhead'].section(plane_origin=(0,585.5,0),plane_normal=(0,1,0)); cc=A['drum_hall_carrier'].bounds.mean(0)
for l in s.discrete:
    if np.hypot(*(l[:,[0,2]].mean(0)-cc[[0,2]]))<8: r=np.hypot(l[:,0]-cc[0],l[:,2]-cc[2]); print('구멍 반지름',r.min().round(2),r.max().round(2))
