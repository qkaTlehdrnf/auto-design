"""D2 검사: 정적 겹침(부피), 문 각도별 간섭, 물통 서랍·아래 판·카세트 빼기. 사용: python check_d2.py <hp2 parts STEP> <hp2 parts STL> <D2 폴더> <결과 json>"""
import sys, json, os, itertools, numpy as np, trimesh, cadquery as cq
SS, SM, NEW, OUT = sys.argv[1:5]
new = sorted(f[:-5] for f in os.listdir(NEW) if f.endswith('.step'))
gone = {'front_panel','side_panel_L','side_panel_R','top_panel','control_fascia','knob','display_lens','controller_pcb','water_tank','door_outer','door_inner_bowl','door_gasket','latch_hook','button_cap_1','button_cap_2','button_cap_3','button_cap_4','hinge_door_leaf_1','hinge_door_leaf_2','hinge_frame_leaf_1','hinge_frame_leaf_2','hinge_pin_1','hinge_pin_2','hinge_reinf_1','hinge_reinf_2'}
old = sorted(f[:-5] for f in os.listdir(SS) if f.endswith('.step') and f[:-5] not in gone and f[:-5] not in new and not f.startswith('FAST'))
S = {n: cq.importers.importStep(f'{NEW}/{n}.step' if n in new else f'{SS}/{n}.step').val() for n in new + old}
for n in ('door_catch', 'door_switch'): S[n] = S[n].moved(cq.Location(cq.Vector(0, 5.1, 0)))      # 설계 요청: 걸쇠 받침을 5.1 뒤로
old2 = [n for n in old if n not in ('door_catch', 'door_switch')]; new += ['door_catch', 'door_switch']; old = old2
B = {n: s.BoundingBox() for n, s in S.items()}; st = []
for a, b in itertools.combinations(S, 2):
    if a in old and b in old: continue
    A, C = B[a], B[b]
    if min(min(A.xmax, C.xmax)-max(A.xmin, C.xmin), min(A.ymax, C.ymax)-max(A.ymin, C.ymin), min(A.zmax, C.zmax)-max(A.zmin, C.zmin)) < .05: continue
    try: v = S[a].intersect(S[b]).Volume()
    except Exception as e: v = -1
    if v > 1 or v < 0: st.append((a, b, round(v, 1)))
print('정적', st, flush=True)
D = ('door_ring','door_trim','door_lens','door_bowl','door_gasket','hinge_door','latch_hook')
D += ('hinge_pin', 'pin_plug_1', 'pin_plug_2', 'hinge_barrel_1', 'hinge_barrel_2', 'door_seal_soft', 'door_magnet')
L = lambda n: trimesh.load(f'{NEW}/{n}.stl' if os.path.exists(f'{NEW}/{n}.stl') else f'{SM}/{n}.stl', force='mesh')
CM = trimesh.collision.CollisionManager
d, f = CM(), CM()
for n in D: d.add_object(n, L(n))
for n in ('body','control_skin','band_control','kick_flap','knob','display_lens','hinge_fixed','finger_guard','blank_cover', 'hinge_washer_1', 'hinge_washer_2','front_lip_ring','lint_housing','plinth_filter_cassette'): f.add_object(n, L(n))
tank = trimesh.util.concatenate([L('drawer'), L('band_drawer')]); rows = {}; M = lambda a: trimesh.transformations.rotation_matrix(np.radians(a), [0, 0, 1], [525, -22, 0])
for a in [1, 2, 3, 5, 8] + list(range(10, 106, 5)) + [107]:
    for n in D: d.set_transform(n, M(a))
    _, nm = f.in_collision_other(d, return_names=True); r = dict(닿음=sorted({'~'.join(x) for x in nm if 'hinge_pin' not in x}), 물통=None)
    for t in range(0, 480, 8):
        T = np.eye(4); T[1, 3] = -t
        if d.in_collision_single(tank, T): r['물통'] = t; break
    rows[a] = r; print(a, r)
for n in D: d.set_transform(n, M(0))
r0 = None
for t in range(1, 480, 3):
    T = np.eye(4); T[1, 3] = -t
    c, nm = d.in_collision_single(tank, T, return_names=True)
    if c: r0 = (t, sorted(nm)); break
print('문 닫힘에서 물통', r0)
fl = L('kick_flap'); fr = CM(); fr.add_object('b', L('body')); [fr.add_object(n, L(n)) for n in D]
hinge = {}
for a in range(5, 96, 10):
    T = trimesh.transformations.rotation_matrix(np.radians(a), [1, 0, 0], [0, -3, 34]); hinge[a] = bool(fr.in_collision_single(fl, T))
print('아래 판 여닫기 간섭', hinge)
json.dump(dict(정적=st, 문=rows, 닫힘_물통=r0, 아래판=hinge), open(OUT, 'w'), ensure_ascii=False, indent=1)
