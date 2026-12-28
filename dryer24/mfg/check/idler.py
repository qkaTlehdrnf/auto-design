"""아이들러를 벌린 자세에서: 벨트 고리(드럼 둘레 +20 mm)와 풀리 간섭, 주변 부품 간섭, 뒤에서 핀 뽑는 길."""
import math,json,trimesh,numpy as np
from trimesh.collision import CollisionManager
O='/tmp/hp2/hp2/out/parts/';P=json.load(open('/tmp/hp2/hp2/out/parts.json'))
cm=CollisionManager()
for n,p in P.items():
    if p['step']<=17 and n not in('evaporator','condenser','idler_arm','idler_pulley','idler_torsion_spring'): cm.add_object(n,trimesh.load(O+n+'.stl'))
piv=np.array([545.,215.]); arm=trimesh.load(O+'idler_arm.stl'); pul=trimesh.load(O+'idler_pulley.stl')
D=np.array([300.,530.]); M=np.array([525.,125.])
def tang(R,r=8.9):  # 바깥 접선 두 개 -> 풀리(아이들러)와의 거리
    d=M-D; C=np.hypot(*d); u=d/C; out=[]
    for s in(1,-1):
        c=(R-r)/C; n=u*c+s*np.array([-u[1],u[0]])*math.sqrt(1-c*c); out.append((n,n@D+R))
    return out
for th in range(-60,61,5):
    A=trimesh.transformations.rotation_matrix(math.radians(th),[0,1,0],[545,0,215])
    a=arm.copy();a.apply_transform(A);q=pul.copy();q.apply_transform(A)
    h,nm=cm.in_collision_single(a,return_names=True); h2,nm2=cm.in_collision_single(q,return_names=True)
    c=q.bounds.mean(0)[[0,2]]; dl=[round(float(n@c-k),1) for n,k in tang(291.0)]
    pins=[]
    if not nm-{'drive_bracket'} and not nm2:
        for x in range(465,600,4):
            for z in range(170,300,4):
                if 30<math.dist((x,z),piv)<70 and a.contains([[x,378.2,z]])[0]:
                    cy=trimesh.creation.cylinder(radius=5,segment=[(x,406,z),(x,680,z)],sections=16)
                    if not cm.in_collision_single(cy): pins.append((x,z))
    print(th,'풀리중심',c.round(0),'고리 직선까지(밖이 +)',dl,sorted(nm|nm2),'핀',pins[:3],len(pins),flush=True)
