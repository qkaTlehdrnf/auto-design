"""외형 제안 D1 검사: 정적 겹침, 문 여는 각도, 물통·카세트가 빠지는지. 사용: python check_concept.py <원래 parts STEP/STL 상위> <새 부품 폴더> <결과 json>"""
import sys, json, os, itertools, numpy as np, trimesh, cadquery as cq
from concurrent.futures import ProcessPoolExecutor
SRC, NEW, OUT = sys.argv[1:4]
new = sorted(f[:-5] for f in os.listdir(NEW) if f.endswith('.step'))
gone = {'button_cap_1', 'button_cap_2', 'button_cap_3', 'button_cap_4'}
old = sorted(f[:-5] for f in os.listdir(f'{SRC}/step') if f.endswith('.step') and f[:-5] not in new and f[:-5] not in gone)
def shp(n): return cq.importers.importStep(f'{NEW}/{n}.step' if n in new else f'{SRC}/step/{n}.step').val()
def static():
    S = {n: shp(n) for n in new + old}; B = {n: s.BoundingBox() for n, s in S.items()}; res = []
    for a, b in itertools.combinations(S, 2):
        if a in old and b in old: continue
        A, C = B[a], B[b]
        if min(A.xmax, C.xmax) - max(A.xmin, C.xmin) < .05 or min(A.ymax, C.ymax) - max(A.ymin, C.ymin) < .05 or min(A.zmax, C.zmax) - max(A.zmin, C.zmin) < .05: continue
        v = S[a].intersect(S[b]).Volume()
        if v > 1: res.append((a, b, round(v, 1)))
    return res
def kin(case):
    base, hx, sgn = (f'{SRC}/stl', 75, -1) if case == 'before' else (NEW, 525, 1)
    L = lambda n: trimesh.load(f'{base}/{n}.stl' if os.path.exists(f'{base}/{n}.stl') else f'{SRC}/stl/{n}.stl', force='mesh')
    CM = trimesh.collision.CollisionManager; D = CM(); F = CM()
    dn = ('door_outer', 'door_inner_bowl', 'door_gasket', 'hinge_door_leaf_1', 'hinge_door_leaf_2')
    for n in dn: D.add_object(n, L(n))
    for n in ('front_panel', 'control_fascia', 'knob', 'hinge_frame_leaf_1', 'hinge_frame_leaf_2', 'front_lip_ring', 'side_panel_L', 'side_panel_R', 'lint_housing'): F.add_object(n, L(n))
    rows = {}; tank, cas = L('water_tank'), L('plinth_filter_cassette')
    for a in range(0, 181, 10):
        M = trimesh.transformations.rotation_matrix(sgn * np.radians(a), [0, 0, 1], [hx, -12, 0])
        for n in dn: D.set_transform(n, M)
        _, nm = F.in_collision_other(D, return_names=True); r = {'문 닿음': sorted({x[0] for x in nm})}
        for k, m, mx in (('물통', tank, 470), ('카세트', cas, 145)):
            r[k] = None
            for d in range(0, mx, 4):
                T = np.eye(4); T[1, 3] = -d
                if D.in_collision_single(m, T): r[k] = d; break
        rows[a] = r
    fr = CM()
    for n in ('front_panel', 'control_fascia', 'hinge_frame_leaf_1', 'hinge_frame_leaf_2', 'hinge_pin_1', 'hinge_pin_2', 'tank_housing', 'front_bulkhead'): fr.add_object(n, L(n))
    pull = set()
    for d in range(2, 470, 4):
        T = np.eye(4); T[1, 3] = -d; _, nm = fr.in_collision_single(tank, T, return_names=True); pull |= nm
    return dict(문각도=rows, 물통_본체와_닿음=sorted(pull))
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        a, b, c = ex.submit(static), ex.submit(kin, 'before'), ex.submit(kin, 'after')
        R = dict(정적=a.result(), 현재=b.result(), 제안=c.result())
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('정적', R['정적'])
    for k in ('현재', '제안'):
        print(k, '물통 본체 간섭', R[k]['물통_본체와_닿음'])
        for a, r in R[k]['문각도'].items(): print(a, r)
