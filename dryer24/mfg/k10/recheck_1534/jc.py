import trimesh,numpy as np,json,sys
from trimesh.collision import CollisionManager as CMgr
O='/tmp/h11b/hp2/out/parts/';P=json.load(open('/tmp/h11b/hp2/out/parts.json'))
box_={'evaporator','condenser'}
def load(n):
    m=trimesh.load(O+n+'.stl'); return trimesh.creation.box(bounds=m.bounds) if n in box_ else m
jig=lambda n: trimesh.load(f'cad/{n}.stl')
def mgr(d): 
    c=CMgr(); [c.add_object(k,v) for k,v in d.items()]; return c
T=lambda dy=0,dz=0:(lambda M:(M.__setitem__((1,3),dy),M.__setitem__((2,3),dz),M)[2])(np.eye(4))
def sweep(static,moving,poses,ignore=()):
    hits={}
    for p in poses:
        for n,m in moving.items():
            h,nm=static.in_collision_single(m,p,return_names=True)
            for q in nm:
                if (n,q) in ignore: continue
                hits.setdefault((n,q),[]).append(tuple(np.round(p[:3,3],0).tolist()))
    return {f'{k[0]} x {k[1]}':(len(v),v[0],v[-1]) for k,v in hits.items()}
which=sys.argv[1]
parts={n:p['step'] for n,p in P.items()}
if which=='A':
    # 벨트는 벌린 고리라 뺌, 아이들러는 물러난 자리라 뺌
    base=mgr({n:load(n) for n,s in parts.items() if s<=15 and n not in('idler_arm','idler_pulley')})
    drum={n:load(n) for n,s in parts.items() if s==16}
    lm=drum['drum_lifters_x3'].copy(); lm.apply_transform(trimesh.transformations.rotation_matrix(np.pi/3,[0,1,0],[300,0,538])); drum['drum_lifters_x3']=lm
    mv=dict(drum,beam=jig('J1_beam'),heads=jig('J1_heads_open'))
    ys=[T(-y) for y in list(range(660,40,-20))+list(range(40,-1,-5))]
    print('드럼+지그 삽입',sweep(base,mv,ys,ignore=[('drum_hub','bearing_6204'),('drum_rear_head','rear_felt_seal'),('drum_shell','rear_felt_seal')]))
    dm=mgr(drum); print('펼친 머리 대 드럼',sweep(dm,{'heads':jig('J1_heads_open'),'beam':jig('J1_beam')},[T()]))
elif which=='B':
    drum={n:load(n) for n,s in parts.items() if s==16}
    lm=drum['drum_lifters_x3'].copy(); lm.apply_transform(trimesh.transformations.rotation_matrix(np.pi/3,[0,1,0],[300,0,538])); drum['drum_lifters_x3']=lm
    st={n:load(n) for n,s in parts.items() if s<=18 and s!=16}; st.update(drum); st['beam']=jig('J1_beam'); st['heads']=jig('J1_heads_open')
    fb={n:load(n) for n,s in parts.items() if s in(19,19.1)}
    print('앞 칸막이 밀기',sweep(mgr(st),dict(fb,carriage=jig('J1_carriage')),[T(-y) for y in list(range(440,40,-20))+list(range(40,-1,-4))],
       ignore=[(f'drum_roller_{i}','drum_shell') for i in(1,2)]+[('front_felt_seal','drum_front_ring'),('front_felt_seal','drum_shell')]))
    allp={n:load(n) for n,s in parts.items() if s<=19.1 and s!=16}; allp.update(drum)
    m=mgr(allp)
    ys=[T(-y) for y in range(0,561,20)]
    print('접은 머리 빼기',sweep(m,{'heads':jig('J1_heads_closed'),'beam':jig('J1_beam')},ys))
    print('미끄럼대 대 앞칸막이',sweep(mgr(fb),{'carriage':jig('J1_carriage')},[T(-.5)]))
else:
    st={n:load(n) for n,s in parts.items() if s<=30}
    F=json.load(open('/tmp/h11b/hp2/out/fasteners.json'))
    for f in F:
        try: st[f['name']]=trimesh.load(O+'FAST__'+f['name']+'.stl')
        except Exception: pass
    print('작업 받침 대 완성품',sweep(mgr(st),{'pallet':jig('J2_pallet'),'pins':jig('J2_pins')},[T()]))
    MOD={1.7,1.8,2,3,4,4.5,5,10}
    lj={n:jig(n) for n in('J3_frame','J3_hooks_left','J3_hooks_right','J3_spine_arm')}
    print('들기 지그 대 모듈',sweep(mgr({n:load(n) for n,s in parts.items() if s in MOD}),lj,[T()]))
    EB=[n for n in parts if any(k in n for k in('elec','main_pcb','pcb','ipm','heatsink','ebox'))]; print('전기함 부품',EB)
    early={n:load(n) for n,s in parts.items() if s<=1.4 or n in EB}
    modm={n:load(n) for n,s in parts.items() if s in MOD}
    print('모듈+지그 내리기',sweep(mgr(early),dict(lj,**modm),[T(0,z) for z in list(range(300,20,-20))+list(range(20,0,-3))]))
