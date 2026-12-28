"""고친 CAD (12-25 17:50) 벨트 재검사: 늘어남 쪽 간격, 걸기 자리 고리 여유, 고리를 건 채 드럼 삽입."""
import sys,math,json,trimesh,numpy as np
R0='/tmp/h12/hp10'; sys.path.insert(0,R0)
from beltpath import loop
from shapely.geometry import Polygon
from trimesh.collision import CollisionManager
from scipy.optimize import brentq
O=R0+'/out/parts/';P=json.load(open(R0+'/out/parts.json')); T=4.0; PIV=(545,215); IDL=(505,284.3)
ld=lambda n:trimesh.load(O+n+'.stl')
ID=('idler_arm','idler_pulley','idler_stop_pin'); DR=[n for n,p in P.items() if p['step']==16]
skip={'evaporator','condenser','idler_torsion_spring','drum_belt','drum_motor_pulley',*ID,*DR}
def pose(t,p=IDL):
    a=math.radians(t); dx,dz=p[0]-PIV[0],p[1]-PIV[1]; return PIV[0]+dx*math.cos(a)+dz*math.sin(a),PIV[1]-dx*math.sin(a)+dz*math.cos(a)
def belt(R,c):
    pts,L,w=loop([((300,538),R),(c,-(25+T/2+.15)),((525,125),7.5+T/2+.15)],n_arc=160)
    m=trimesh.creation.extrude_polygon(Polygon(pts).exterior.buffer(T/2),10); v=m.vertices.copy(); m.vertices=np.c_[v[:,0],365+v[:,2],v[:,1]]; m.invert(); return m,L,w
RD=278+T/2+.15; L0=belt(RD,pose(0))[1]; print('CAD 벨트 길이',round(L0,1), 'CAD 벨트 범위',ld('drum_belt').bounds.round(1).tolist())
rot=lambda t:trimesh.transformations.rotation_matrix(math.radians(t),[0,1,0],[545,0,215])
B=CollisionManager()
for n,p in P.items():
    if n not in skip: B.add_object(n,ld(n))
def near(m,k=4,names=None):
    out=[]
    for n in (names or [q for q in P if q not in skip]):
        c=CollisionManager(); c.add_object(n,ld(n)); d=c.min_distance_single(m)
        out.append((round(float(d),1),n))
    return sorted(out)[:k]
K=['pipe_discharge','pipe_suction','pipe_liquid','pipe_aux_out','filter_drier','capillary_tube','hp_module_upper','hp_module_lower','drive_bracket','compressor_R290','dis_pclip','hp_switch','lint_housing','fan_housing_front','rear_bulkhead','service_port']
K=[k for k in K if k in P]
for t in (0,5,10,16):
    m,L,w=belt(RD,pose(t)); q=[ld(n).apply_transform(rot(t)) for n in ID]
    print('늘어남',round((L/L0-1)*100,2),'% 회전',t,'벨트',near(m,3,K),'풀리',near(q[1],3,K),'충돌',[sorted(B.in_collision_single(x,return_names=True)[1]) for x in q],'감김각',[round(x) for x in w],flush=True)
for t in(-11.5,-13):
    q=[ld(n).apply_transform(rot(t)) for n in ID]; L=belt(RD,pose(t))[1]; hi=math.dist((300,538),pose(t))-27.2; f=lambda r:belt(r,pose(t))[1]-L0; print('  R 한계',round(hi-RD,1),'그때 남는 길이',round(-f(hi),1)); R=brentq(f,RD,hi) if f(hi)>0 else hi; m=belt(R,pose(t))[0]
    print('걸기 자리',t,'길이 여유',round(L0-L,1),'고리 반지름 여유',round(R-RD,1),'고리 충돌',sorted(B.in_collision_single(m,return_names=True)[1]),'고리 가까운',near(m,3,K),'팔·풀리 충돌',[sorted(B.in_collision_single(x,return_names=True)[1]) for x in q],flush=True)
    s=CollisionManager(); s.add_object('loop',m); [s.add_object(n,x) for n,x in zip(ID,q)]
    hit={}
    lm=trimesh.transformations.rotation_matrix(np.pi/3,[0,1,0],[300,0,538])
    for n in DR:
        d=ld(n); 
        if n=='drum_lifters_x3': d.apply_transform(lm)
        for y in list(range(660,40,-20))+list(range(40,-1,-10)):
            M=np.eye(4); M[1,3]=-y; h,nm=s.in_collision_single(d,M,return_names=True)
            for z in nm: hit.setdefault((n,z),[]).append(-y)
    print('  드럼 삽입 충돌',{k:(v[0],v[-1]) for k,v in hit.items()},flush=True)
