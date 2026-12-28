import sys,math,json,trimesh,numpy as np
sys.path.insert(0,'/tmp/hp2/hp2')
from beltpath import loop
from shapely.geometry import Polygon
from trimesh.collision import CollisionManager
O='/tmp/hp2/hp2/out/parts/';P=json.load(open('/tmp/hp2/hp2/out/parts.json'))
cm=CollisionManager()
for n,p in P.items():
    if n in('evaporator','condenser','idler_arm','idler_pulley','idler_torsion_spring','drum_belt','drum_shell','drum_motor_pulley','drum_lifters_x3','drum_rear_head','drum_front_ring'): continue
    cm.add_object(n,trimesh.load(O+n+'.stl'))
def pose(th):
    a=math.radians(th); dx,dz=-67,47
    return 545+dx*math.cos(a)+dz*math.sin(a),215-dx*math.sin(a)+dz*math.cos(a)
def belt(R,c):
    pts,L,w=loop([((300,530),R),(c,-26.35),((525,125),8.85)],n_arc=160)
    ring=Polygon(pts).exterior.buffer(1.2); m=trimesh.creation.extrude_polygon(ring,10)
    v=m.vertices.copy(); m.vertices=np.c_[v[:,0],365+v[:,2],v[:,1]]; m.invert(); return m,L,w
from scipy.optimize import brentq
for LB in (2085,2100,2115):
    th=brentq(lambda t:belt(271.35,pose(t))[1]-LB,0,50); m,L,w=belt(271.35,pose(th))
    A=trimesh.transformations.rotation_matrix(math.radians(th),[0,1,0],[545,0,215]); hit=set(); dist={}
    for n in('idler_arm','idler_pulley'):
        q=trimesh.load(O+n+'.stl');q.apply_transform(A);h,nm=cm.in_collision_single(q,return_names=True);hit|=nm;dist[n]=cm.min_distance_single(q,return_name=True)
    h,nm=cm.in_collision_single(m,return_names=True)
    # 물러난 자리(지금 CAD 자리, th=0)에서 고리 반지름
    R=brentq(lambda r:belt(r,pose(0))[1]-LB,271.35,290); m2,_,_=belt(R,pose(0)); h2,nm2=cm.in_collision_single(m2,return_names=True)
    print(LB,'운전 회전',round(th,1),[round(x) for x in pose(th)],'감김각',[round(x) for x in w],'충돌',sorted(hit),'벨트',sorted(nm),{k:(round(v[0],1),v[1]) for k,v in dist.items()},'| 고리 여유',round(R-271.35,1),'mm 고리 충돌',sorted(nm2),flush=True)
print('지금',[round(x) for x in belt(271.35,pose(0))[2]])
