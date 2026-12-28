"""D2 문을 180도 돌려 왼쪽 경첩으로 쓸 수 있는가: 문 대칭, 왼쪽 자리의 부품, 문 열기 충돌"""
import cadquery as cq,trimesh,json,os,numpy as np
from trimesh.collision import CollisionManager
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(f'step_d2/{n}.step').vals())
rot=lambda s:s.rotate(cq.Vector(300,0,530),cq.Vector(300,1,530),180)
for n in('door_lens','door_trim','door_ring','door_bowl','door_gasket','hinge_door','finger_guard','latch_hook','hinge_fixed'):
    s=L(n); r=rot(s)
    if n in('latch_hook','hinge_fixed','finger_guard','hinge_door'):
        m=s.mirror('YZ',cq.Vector(300,0,0)); print(n,'돌린 것 대 거울상 차이 mm3',round(r.Volume()-r.intersect(m).Volume(),1),'/',round(s.Volume()))
    else: print(n,'돌린 것 대 원래 차이 mm3',round(s.Volume()-s.intersect(r).Volume(),1),'/',round(s.Volume()))
# 왼쪽에 놓일 고정 부품과 hp2 내부 부품 충돌
B='/tmp/hp11/hp2/out/';P=json.load(open(B+'parts.json'))
skip={n for n in P if P[n]['module']=='M1' and n in('front_panel',)}|{'door_outer','door_inner_bowl','door_gasket','hinge_reinf_1','hinge_reinf_2','hinge_frame_leaf_1','hinge_frame_leaf_2','hinge_door_leaf_1','hinge_door_leaf_2','hinge_pin_1','hinge_pin_2','door_catch','door_switch'}
cm=CollisionManager(); 
for n in P:
    f=B+f'parts/{n}.stl'
    if n not in skip and os.path.exists(f): cm.add_object(n,trimesh.load(f))
def tm(s):
    v,f=s.tessellate(.1);return trimesh.Trimesh([p.toTuple() for p in v],f)
for nm,s in (('경첩 받침 왼쪽',L('hinge_fixed').mirror('YZ',cq.Vector(300,0,0))),('경첩 받침 (제안 z460~600) 왼쪽',cq.Solid.makeBox(62,4,140,cq.Vector(44,.8,460))),('경첩 받침 오른쪽',L('hinge_fixed'))):
    h,ns=cm.in_collision_single(tm(s),return_names=True); d,nn=cm.min_distance_single(tm(s),return_name=True); print(nm,sorted(ns),'가장 가까운',nn,round(d,1))
for n in('door_catch','door_switch'):
    m=trimesh.load(B+f'parts/{n}.stl'); print(n,m.bounds.round(1).tolist()); q=m.copy(); q.vertices[:,0]=600-q.vertices[:,0]; q.invert()
    h,ns=cm.in_collision_single(q,return_names=True); print('  오른쪽 거울 자리',sorted(ns))
# 왼쪽 경첩 문 열기: 서랍·앞판
door=[L(n) for n in('door_lens','door_trim','door_ring','door_bowl','door_gasket','hinge_door')]
D=[tm(rot(s)) for s in door]; st=CollisionManager()
for n in('drawer','band_drawer','control_skin','band_control','kick_flap','knob','body'): st.add_object(n,tm(L(n)))
for a in range(0,126,5):
    T=trimesh.transformations.rotation_matrix(-np.radians(a),[0,0,1],[75,-22,0]); bad=set()
    if D[0].copy().apply_transform(T).bounds[0][1]>-20 and a>20: T=trimesh.transformations.rotation_matrix(np.radians(a),[0,0,1],[75,-22,0])
    for m in D:
        h,ns=st.in_collision_single(m,T,return_names=True); bad|=ns
    if a in(0,5,45,90,125) or bad: print('문',a,sorted(bad))
