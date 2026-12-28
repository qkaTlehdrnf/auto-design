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

pd=CollisionManager()
for n in('pipe_discharge','filter_drier','capillary_tube','hp_module_upper','hp_module_lower'): pd.add_object(n,trimesh.load(O+n+'.stl'))
for LB in (2073,2076,2079,2082,2085,2088,2091,2094,2097):
    th=0 if LB==2073 else brentq(lambda t:belt(271.35,pose(t))[1]-LB,0,50); m,L,w=belt(271.35,pose(th))
    A=trimesh.transformations.rotation_matrix(math.radians(th),[0,1,0],[545,0,215]); q=trimesh.load(O+'idler_pulley.stl');q.apply_transform(A)
    print(LB,round((LB/2072.9-1)*100,2),'%','회전',round(th,1),'벨트 틈',[ (round(float(x),2),y) for x,y in [pd.min_distance_single(m,return_name=True)]],'풀리 틈',[ (round(float(x),2),y) for x,y in [pd.min_distance_single(q,return_name=True)]],flush=True)
