# 하네스 경로 찾기 (설계 12-26, QA R51): 5 mm 복셀, A*. 움직이는·뜨거운 부품에서 25 mm, 고압 (모터 3상) 과 센서 다발 50 mm (가능하면), 벽을 따라 감 (고정점).
# 입력 out/parts/*.stl (build2.py 결과), 출력 out/harness.json. 결과 판정은 check.py
import numpy as np, trimesh, glob, os, json, heapq, sys
from scipy import ndimage
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, "..")
P = 5.0; X0, Y0, Z0 = 0.0, 0.0, 20.0; NX, NY, NZ = 120, 130, 166
SKIP = ("harness_", "power_cord", "earth_wire", "FAST__", "drum_hall_magnet.stl")
MOVE = ("drum_shell", "drum_rear_head", "drum_front_ring", "drum_lifters", "drum_spider", "drum_hub", "drum_belt", "idler_pulley", "idler_arm",
        "drum_motor_pulley", "fan_impeller", "drum_hall_mag_holder", "drum_hall_magnet_", "drum_roller", "idler_torsion")
HOT = ("pipe_discharge", "dis_pclip", "ntc_discharge")
def vox(f):
    m = trimesh.load(f, force="mesh")
    g = np.zeros((NX, NY, NZ), bool)
    try:
        v = m.voxelized(P).fill()
        pts = v.points
    except Exception:
        pts = m.sample(20000)
    pts = np.vstack([pts, m.vertices])
    ijk = np.floor((pts - [X0, Y0, Z0]) / P).astype(int)
    ok = (ijk >= 0).all(1) & (ijk < [NX, NY, NZ]).all(1)
    g[tuple(ijk[ok].T)] = True
    return g
def build():
    occ = np.zeros((NX, NY, NZ), bool); mov = occ.copy(); hot = occ.copy(); who = np.full((NX, NY, NZ), -1, np.int16); names = []
    for f in sorted(glob.glob(os.path.join(R, "out/parts/*.stl"))):
        b = os.path.basename(f)
        if b.startswith(SKIP) or b in SKIP: continue
        n = b[:-4]; g = vox(f); occ |= g; who[g & (who < 0)] = len(names); names.append(n)
        if n.startswith(MOVE): mov |= g
        if n.startswith(HOT): hot |= g
    np.savez_compressed("/tmp/harness_vox.npz", occ=occ, mov=mov, hot=hot, who=who, names=np.array(names))
    return occ, mov, hot, who, names
def load():
    if os.path.exists("/tmp/harness_vox.npz") and "--fresh" not in sys.argv:
        z = np.load("/tmp/harness_vox.npz"); return z["occ"], z["mov"], z["hot"], z["who"], list(z["names"])
    return build()
def c2i(p): return tuple(int(np.floor((p[k] - (X0, Y0, Z0)[k]) / P)) for k in range(3))
def i2c(i): return [round((i[k] + 0.5) * P + (X0, Y0, Z0)[k], 1) for k in range(3)]
def snap(free, p):
    i = np.array(c2i(p)); best, bd = None, 1e9
    for idx in np.argwhere(free[max(i[0]-12,0):i[0]+13, max(i[1]-12,0):i[1]+13, max(i[2]-12,0):i[2]+13]):
        j = idx + np.maximum(i - 12, 0); d = np.sum((j - i) ** 2)
        if d < bd: bd, best = d, tuple(j)
    return best
def astar(free, cost, a, b):
    N = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    g = {a: 0.0}; prev = {}; h = lambda q: sum(abs(q[k] - b[k]) for k in range(3)); pq = [(h(a), a)]; seen = set()
    while pq:
        _, u = heapq.heappop(pq)
        if u == b: break
        if u in seen: continue
        seen.add(u)
        for d in N:
            v = (u[0]+d[0], u[1]+d[1], u[2]+d[2])
            if not (0 <= v[0] < NX and 0 <= v[1] < NY and 0 <= v[2] < NZ) or not free[v]: continue
            turn = 0.3 if u in prev and tuple(np.subtract(u, prev[u])) != d else 0.0
            nd = g[u] + cost[v] + turn
            if nd < g.get(v, 1e18): g[v] = nd; prev[v] = u; heapq.heappush(pq, (nd + h(v), v))
    if b not in prev and a != b: return None
    path = [b]
    while path[-1] != a: path.append(prev[path[-1]])
    return path[::-1]
def simplify(path):
    out = [path[0]]
    for k in range(1, len(path) - 1):
        if tuple(np.subtract(path[k], path[k-1])) != tuple(np.subtract(path[k+1], path[k])): out.append(path[k])
    out.append(path[-1]); return out
# (이름, 종류, 시작, 끝) 종류 hv = 모터 3상 + 접지 (4극), lv = 센서·24 V, fp = 앞판 접지선
ROUTES = [
    ("hv_compressor", "hv", (137, 280, 45), (585, 115, 195)),
    ("hv_drum_motor", "hv", (137, 280, 45), (468, 420, 130)),
    ("hv_blower", "hv", (137, 280, 45), (225, 600, 198)),
    ("lv_hp_module", "lv", (137, 230, 45), (480, 180, 290)),
    ("lv_hp_switch", "lv", (137, 230, 45), (568, 530, 318)),
    ("lv_rear_sensors", "lv", (137, 230, 45), (420, 636, 432)),
    ("lv_amb_auxfan", "lv", (137, 230, 45), (520, 600, 222)),
    ("lv_drum_hall", "lv", (137, 230, 45), (510, 600, 765)),
    ("lv_lint_ntc", "lv", (137, 230, 45), (456, 75, 330)),
    ("lv_pump", "lv", (137, 230, 45), (125, 340, 112)),
]
def main():
    occ, mov, hot, who, names = load()
    dist = ndimage.distance_transform_edt(~occ) * P
    dmh = ndimage.distance_transform_edt(~(mov | hot)) * P
    free0 = dist >= 7.0                      # 선 반지름 4 + 3
    base = 1.0 + 2.0 * (dist > 20.0)         # 벽에서 멀면 비쌈 (고정점이 없음)
    hvmask = np.zeros_like(occ); res = []
    for name, kind, a, b in ROUTES:
        free = free0 & (dmh >= 29.0)         # 25 mm + 반지름 4
        ia, ib = c2i(a), c2i(b)
        near_end = np.zeros_like(occ); near_end[max(ib[0]-8,0):ib[0]+9, max(ib[1]-8,0):ib[1]+9, max(ib[2]-8,0):ib[2]+9] = True   # 끝 40 mm 는 단자까지 (덮개·막이로 분리)
        free = free | (near_end & free0)
        cost = base.copy()
        if kind == "lv" and hvmask.any():
            dhv = ndimage.distance_transform_edt(~hvmask) * P; cost += 20.0 * (dhv < 50.0)
        sa, sb = snap(free, a), snap(free, b)
        p = astar(free, cost, sa, sb) if sa and sb else None
        if p is None: res.append(dict(name=name, kind=kind, ok=False)); print(name, "경로 없음", sa, sb); continue
        if kind == "hv":
            for q in p: hvmask[q] = True
        pts = [i2c(q) for q in simplify(p)]
        L = P * (len(p) - 1)
        res.append(dict(name=name, kind=kind, ok=True, pts=pts, len_mm=L, vox=[list(map(int, q)) for q in p]))
        print(name, kind, f"{L:.0f} mm", len(pts), "꺾임")
    json.dump(res, open(os.path.join(R, "out/harness_route.json"), "w"), ensure_ascii=False)
if __name__ == "__main__": main()
