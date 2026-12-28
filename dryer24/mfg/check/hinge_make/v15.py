# v15 문 쪽 판을 문 고리에 넣는 길 (유리·금속 테·원통 없이, 유리 쪽에서 +y). fcl 충돌, 깊이 0.05 넘는 것만
import trimesh,numpy as np
D='/mnt/project-files/dryer24/design/step_d2_v15/'
L=lambda n:trimesh.load(D+n+'.stl')
def mg(ns):
    m=trimesh.collision.CollisionManager()
    for n in ns: m.add_object(n,L(n))
    return m
h=L('hinge_door')
def path(ns,v,dist=60):
    m=mg(ns); bad=None; mx={}
    for s in np.arange(0,dist+.1,1.):
        T=np.eye(4);T[:3,3]=np.array(v)*s
        hit,nm,dt=m.in_collision_single(h,T,return_names=True,return_data=True)
        for q in dt:
            if q.depth>.05:
                n=[x for x in q.names if x in ns][0]; mx.setdefault(n,[s,0]); mx[n][1]=max(mx[n][1],round(q.depth,2))
    return mx
for ns in(['door_ring'],['door_ring','door_seal_soft'],['door_ring','door_trim'],['door_ring','hinge_barrel_1','hinge_barrel_2'],['door_ring','door_trim','door_lens']):
    print('판을 -y 로 뺌',ns,path(ns,(0,-1,0)) or '빠짐')
print('판을 +x 로 뺌',path(['door_ring'],(1,0,0)) or '빠짐')
r=L('door_ring')
print('원통/테 관계', {n:L(n).bounds.round(1).tolist() for n in('hinge_barrel_1','door_trim')})
import math
As=math.pi*4.48*3.0*.8; print('M5 나사산 전단 (3.0 mm, 인장 580)',round(.6*580*As),'N; 산 수',3.0/.8,'버링 없이 요구 1,800 N')
print('응력 3.0 환산',round(301*(3.2/3)**2),'말기 펼침 mm',round(math.radians(275)*4.5,1),'바깥 변형률',round(1.5/4.5,2))
