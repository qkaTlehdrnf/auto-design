import trimesh,json,numpy as np
from trimesh.collision import CollisionManager as CM
O='/tmp/h13/out/parts/';P=json.load(open('/tmp/h13/out/parts.json'))
A={n:trimesh.load(O+n+'.stl',force='mesh') for n in P}
def mg(ns):
    c=CM();[c.add_object(n,A[n]) for n in ns];return c
FS=['ntc_air_out','ntc_fire','thermal_fuse','fire_sense_conn']
oth=[n for n in P if n not in FS]
for n in FS:
    d=[]
    for m in oth:
        if np.all(A[n].bounds[0]-30<A[m].bounds[1]) and np.all(A[n].bounds[1]+30>A[m].bounds[0]): d.append((round(float(mg([m]).min_distance_single(A[n])),1),m))
    print(n,'가까운',sorted(d)[:6])
print('단계 19:',[n for n in P if P[n]['step'] in(19,19.1)])
def cyl(p,q,r): return trimesh.creation.cylinder(radius=r,segment=[p,q],sections=24)
def acc(name,c,dirs,upto,ex=()):
    st=mg([n for n in P if P[n]['step']<=upto and n not in FS and n not in ex])
    for dn,v in dirs.items():
        r={}
        for D in(16,25,40): r[D]=sorted(st.in_collision_single(cyl(np.array(c,float)+np.array(v)*8,np.array(c,float)+np.array(v)*400,D/2),return_names=True)[1])
        print(name,'단계',upto,dn,r)
dirs={'앞(-y)':(0,-1,0),'위(+z)':(0,0,1),'오른쪽(+x)':(1,0,0),'위앞45':(0,-.707,.707)}
for u in(19.9,):
    acc('4핀 커넥터',(529,66,357),dirs,u); acc('퓨즈',(464,75,347),dirs,u); acc('필터 홀',(144,76,297),{'앞(-y)':(0,-1,0),'왼쪽':(-1,0,0),'위':(0,0,1)},u); acc('물통 리드',(8,307,785),{'위':(0,0,1),'왼쪽':(-1,0,0),'앞':(0,-1,0)},u)
# 앞 칸막이와 함께 밀기
st=mg([n for n in P if P[n]['step']<=18]); h={}
for y in list(range(440,40,-10))+list(range(40,-1,-2)):
    T=np.eye(4);T[1,3]=-y
    for n in FS+['lint_hall_sensor','tank_full_reed']:
        for k in st.in_collision_single(A[n],T,return_names=True)[1]: h.setdefault((n,k),[]).append(-y)
print('칸막이와 함께 밀 때',{k:(v[0],v[-1],len(v)) for k,v in h.items()})
# 앞 칸막이 구멍: 앞에서 본 광선
b=A['front_bulkhead']; g=[(x,z) for x in range(466,585,4) for z in range(300,420,4)]
hit=b.ray.intersects_any([[x,-20,z] for x,z in g],[[0,1,0]]*len(g)); print('칸막이 오른쪽 열린 점 (x,z)',[p for p,q in zip(g,hit) if not q][:60])
# 필터 길, 물통 길
def sw(mv,upto,v,ds,ex=()):
    s=mg([n for n in P if P[n]['step']<=upto and n not in mv and n not in ex]);h={}
    for d in ds:
        T=np.eye(4);T[:3,3]=np.array(v,float)*d
        for n in mv:
            for k in s.in_collision_single(A[n],T,return_names=True)[1]: h.setdefault((n,k),[]).append(d)
    return {k:(v[0],v[-1]) for k,v in h.items()}
print('물통 빼기',sw(['water_tank','tank_float','tank_float_cage'],99,(0,-1,0),[2,5,10,20,40,80,120,180,240,300,360,420,480,540]))
print('리드 길: 옆판 앞 꺾임',A['side_panel_L'].bounds.round(1).tolist()); 
s=A['side_panel_L'].section(plane_origin=(0,0,785),plane_normal=(0,0,1)); print(np.unique(s.vertices.round(1)[:,:2],axis=0).tolist())
