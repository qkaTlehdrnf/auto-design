import json, glob, os, base64, sys, numpy as np, trimesh, fast_simplification
sys.path.insert(0, '/mnt/project-files/dryer24/purchasing')
P = '/mnt/project-files/dryer24/hp2/out'
OUT = sys.argv[1]
parts = json.load(open(f'{P}/parts.json'))
# 색: 재질·공정 기준 (실물 마감에 가깝게)
def color(n, v):
    m = (v['material'] or '') + ' ' + (v['process'] or '')
    # 12-25 사용자 선택 "A 흰색 + 먹색 문": 본체 무광 분체 #ECEAE4, 문 외판·경첩·노브·시작 버튼 먹색 무광 #26282B,
    # 조작 패널·서랍 앞면·필터 카세트는 본체 흰색 (화면용 값, 실제 색은 시편으로)
    if n in ('side_panel_L', 'side_panel_R', 'front_panel', 'top_panel', 'control_fascia', 'water_tank', 'plinth_filter_cassette'): return '#ECEAE4'
    if n in ('door_outer', 'knob', 'button_start') or n.startswith('hinge_frame_leaf') or n.startswith('hinge_door_leaf'): return '#26282B'
    if n == 'door_inner_bowl': return '#9fc3d6'
    if 'Cu' in m or '동관' in m or n.startswith('pipe_') or n == 'capillary_tube': return '#c47a45'
    if n in ('evaporator', 'condenser', 'aux_condenser'): return '#b7c0c8'
    if 'compressor' in n: return '#3a3f45'
    if 'STS' in m: return '#a9b1b8'
    if 'FR4' in m: return '#2f7a4a'
    if '실리콘' in m or 'EPDM' in m or '고무' in m or 'TPE' in m: return '#3b3b3b'
    if 'SECC' in m or 'SPCC' in m or '강판' in m or 'SGCC' in m: return '#8d959c'
    if 'AL' in m or 'ADC' in m or 'Al' in m: return '#c4c9ce'
    if 'PP' in m: return '#d8d4cc'
    if 'ABS' in m or 'PC' in m or 'PA' in m or 'PBT' in m: return '#5b6470'
    return '#9aa0a6'
lo = np.array([1e9] * 3); hi = -lo
meshes = {}
for n in parts:
    f = f'{P}/parts/{n}.stl'
    if not os.path.exists(f): print('missing', n); continue
    m = trimesh.load(f, force='mesh'); m.merge_vertices()
    F = len(m.faces)
    if n in ('evaporator', 'condenser', 'aux_condenser'):
        # 코일: 핀 수천 장은 8장마다 1장만 얇은 판으로, 관·헤더는 줄여서 유지 (보기용, 실제 핀 수는 BOM 메모)
        keep = []; k = 0
        for c in m.split(only_watertight=False):
            ext = c.bounds[1] - c.bounds[0]
            if ext.min() < 0.6:
                if k % 8 == 0: keep.append(trimesh.creation.box(bounds=c.bounds))
                k += 1
            else:
                Vc, Fcc = c.vertices.astype(np.float32), c.faces.astype(np.int64)
                if len(Fcc) > 400: Vc, Fcc = fast_simplification.simplify(Vc, Fcc, 0.75)
                keep.append(trimesh.Trimesh(Vc, Fcc, process=False))
        m = trimesh.util.concatenate(keep); F = 0
    target = 1.0
    if F > 100000: target = 25000 / F
    elif F > 6000: target = max(0.35, 6000 / F)
    V, Fc = m.vertices.astype(np.float32), m.faces.astype(np.int64)
    if target < 0.99:
        V, Fc = fast_simplification.simplify(V, Fc, 1 - target)
    meshes[n] = (V.astype(np.float32), Fc.astype(np.uint32))
    lo = np.minimum(lo, V.min(0)); hi = np.maximum(hi, V.max(0))
S = (hi - lo) / 65535.0
mods = {}
tot = 0
for n, (V, Fc) in meshes.items():
    v = parts[n]; mod = v['module']
    q = np.round((V - lo) / S).astype(np.uint16)
    tot += len(Fc)
    idx = Fc.astype(np.uint16) if len(V) < 65536 else Fc
    mods.setdefault(mod, []).append(dict(n=n, c=color(n, v), s=v['step'], k=v['kind'],
        v=base64.b64encode(q.tobytes()).decode(), i=base64.b64encode(idx.tobytes()).decode(), i32=int(len(V) >= 65536)))
os.makedirs(OUT, exist_ok=True)
for mod, L in mods.items():
    json.dump(dict(module=mod, lo=lo.tolist(), s=S.tolist(), parts=L), open(f'{OUT}/mesh_{mod}.json', 'w'))
print('tris', tot, {m: len(L) for m, L in mods.items()})
