import sys,math,json,trimesh,numpy as np
sys.path.insert(0,'/tmp/hp2/hp2')
from beltpath import loop
from trimesh.collision import CollisionManager
O='/tmp/hp2/hp2/out/parts/'
b=trimesh.load(O+'drum_belt.stl'); s=b.section([0,0,1],[0,0,262]); print('z262 벨트 x',sorted(set(s.vertices[:,0].round(0))))
cm=CollisionManager(); 
for n in('hp_module_upper','hp_module_lower','module_seal_gasket'): cm.add_object(n,trimesh.load(O+n+'.stl'))
pul=trimesh.load(O+'idler_pulley.stl'); arm=trimesh.load(O+'idler_arm.stl')
tb=2.4
print('나머지 틈',{n:round(cm.min_distance_single(m),2) for n,m in(('풀리',pul),('암',arm))})
for th in (-8,-6,-4,-3,-2,-1,0,2,5,10,20,40,60):
    a=math.radians(th); dx,dz=478-545,262-215
    # rotation about +Y by th
    x=545+dx*math.cos(a)+dz*math.sin(a); z=215-dx*math.sin(a)+dz*math.cos(a)
    A=trimesh.transformations.rotation_matrix(a,[0,1,0],[545,0,215]); hit=set()
    for m in(pul,arm):
        q=m.copy();q.apply_transform(A);h,nm=cm.in_collision_single(q,return_names=True);hit|=nm
    try: L=loop([((300,530),271.35),((x,z),-26.35),((525,125),8.85)],n_arc=240)[1]
    except Exception as e: L=None
    print(th,(round(x),round(z)),'필요 벨트 길이',L and round(L,1),sorted(hit))
