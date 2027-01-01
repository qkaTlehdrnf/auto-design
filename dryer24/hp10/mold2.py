"""사출·다이캐스트 부품 수축·싱크·충전 분석 (2026-12-20).

부품마다:
 1) 복셀 살두께 지도 (기본 0.4 mm, 큰 부품은 z 슬랩으로 나눠 EDT). 중심면(능선) 복셀의 두께 t = 2d - p.
    공칭 두께 t_nom = 능선 두께 분포의 최빈값. t > 1.35 t_nom 덩어리 = 싱크 위험, t > 2 t_nom = 기공(보이드) 위험.
 2) 빼기 방향 기준 구배 0° 면적, 언더컷 면적 (dfm2 와 같은 방식, 더 촘촘한 메시).
 3) 충전: 표면 메시 그래프에서 게이트로부터 Hele-Shaw 멱법칙 압력 (얼음층 20 % 뺀 유효 틈), 최단 압력 경로 (Dijkstra).
    게이트를 하나씩 늘려 최대 충전 압력 < 70 MPa 가 되게 함 (최대 8). 웰드라인 = 관통 구멍 수 (종수 g) + (게이트 수 - 1).
 4) 냉각 시간 (최대 두께 기준), 두께 차로 인한 수축 차 (휨 지표).
결과: out/mold.json, out/mold_thick/<part>.npz (능선 점, 두께)
"""
import math, json, os, sys, time
import numpy as np
import trimesh
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "mold_thick"), exist_ok=True)

# 재질: 멱법칙 K [Pa s^n], n, 용융/금형/취출 온도, 열확산 [mm²/s], 수축 (최소, 최대) %, 흐름/직각 비, 후수축 %, 흡습 팽창 %, 선팽창 1/K
MAT = {
    "PP":     dict(K=1.0e4, n=0.33, Tm=230, Tw=40, Te=95, a=0.085, s=(1.2, 2.0), aniso=1.0, post=0.3, moist=0.0, cte=1.5e-4),
    "PP-T20": dict(K=1.2e4, n=0.33, Tm=230, Tw=40, Te=100, a=0.10, s=(0.9, 1.3), aniso=0.9, post=0.2, moist=0.0, cte=8.0e-5),
    "PP-G20": dict(K=1.4e4, n=0.32, Tm=240, Tw=50, Te=105, a=0.10, s=(0.3, 1.0), aniso=0.35, post=0.1, moist=0.0, cte=4.5e-5),
    "ABS":    dict(K=2.5e4, n=0.30, Tm=240, Tw=50, Te=90, a=0.11, s=(0.4, 0.7), aniso=1.0, post=0.05, moist=0.1, cte=9.0e-5),
    "PC":     dict(K=4.7e3, n=0.60, Tm=300, Tw=85, Te=130, a=0.12, s=(0.5, 0.7), aniso=1.0, post=0.0, moist=0.05, cte=6.8e-5),
    "PMMA":   dict(K=3.0e4, n=0.30, Tm=240, Tw=60, Te=85, a=0.11, s=(0.2, 0.8), aniso=1.0, post=0.0, moist=0.2, cte=7.0e-5),
    "PA66":   dict(K=9.0e2, n=0.65, Tm=290, Tw=80, Te=150, a=0.12, s=(1.0, 2.0), aniso=1.0, post=0.2, moist=0.6, cte=8.0e-5),
    "ADC12":  dict(K=None, n=None, Tm=650, Tw=200, Te=400, a=40.0, s=(0.5, 0.7), aniso=1.0, post=0.0, moist=0.0, cte=2.1e-5),
}
def matkey(m):
    for k in ("ADC12", "PA66", "PMMA", "PP-G20", "PP-T20", "PC", "ABS", "PP"):
        if k in m:
            return k
    return "PP"

PULL = {"hp_module_lower": (0, 0, 1), "hp_module_upper": (0, 0, 1), "rear_duct": (0, 1, 0), "water_tank": (0, 0, 1), "tank_housing": (0, 1, 0), "door_bowl": (0, 1, 0), "fan_housing_rear": (0, 1, 0), "fan_housing_front": (0, 1, 0), "fan_impeller_FC170x80": (0, 1, 0), "drum_lifters_x3": (0, 1, 0), "plinth_filter_cassette": (0, 1, 0), "kick_flap": (0, 1, 0), "door_ring": (0, 1, 0), "lint_housing": (0, 0, 1), "lint_filter": (0, 0, 1), "door_trim": (0, 1, 0), "evap_guard": (0, 1, 0), "band_control_homelip": (0, 1, 0), "ui_carrier_fr": (0, 1, 0), "cond_rear_divider": (0, 0, 1), "sump_cover": (0, 0, 1), "finger_guard": (0, 1, 0), "control_skin": (0, 1, 0), "cmp_terminal_cover": (0, 0, 1), "blank_cover": (0, 1, 0), "aux_fan_shroud": (0, 1, 0), "e50_spk_tub": (0, 1, 0), "door_catch": (0, 1, 0), "harness_drive_cover": (0, 0, 1), "knob": (0, 1, 0), "capillary_cap": (0, 0, 1), "defl_pulley": (0, 1, 0), "hinge_barrel_1": (0, 0, 1), "latch_hook": (0, 1, 0)}
# 01-01: 지금 hp10 부품 (D2 앞면 포함) 으로 바꿈; 옛 door_outer·door_inner_bowl·control_fascia·button_cap_1·display_lens·bearing_housing 는 d2front 에서 빠짐

def to_mesh(s, tol):
    vs, fs = s.tessellate(tol, 0.3)
    m = trimesh.Trimesh(np.array([v.toTuple() for v in vs]), np.array(fs), process=True)
    m.merge_vertices()
    return m

# ------------------------------------------------------------------ 1. 복셀 두께
def voxel_thickness(m, p, slab=120.0, max_t=40.0):
    lo, hi = m.bounds[0] - 2 * p, m.bounds[1] + 2 * p
    nx, ny = int(math.ceil((hi[0] - lo[0]) / p)), int(math.ceil((hi[1] - lo[1]) / p))
    xs = lo[0] + (np.arange(nx) + 0.5) * p
    ys = lo[1] + (np.arange(ny) + 0.5) * p
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    org = np.stack([X.ravel(), Y.ravel(), np.full(X.size, lo[2] - 1.0)], 1)
    # 열마다 z 방향 교차점 (홀짝 규칙)
    loc, ri, _ = m.ray.intersects_location(org, np.tile([0, 0, 1.0], (len(org), 1)), multiple_hits=True)
    nz = int(math.ceil((hi[2] - lo[2]) / p))
    zs = lo[2] + (np.arange(nz) + 0.5) * p
    order = np.lexsort((loc[:, 2], ri))
    ri, zh = ri[order], loc[order, 2]
    # 겹치는 교차점(모서리) 제거
    keep = np.ones(len(ri), bool)
    keep[1:] = ~((ri[1:] == ri[:-1]) & (np.abs(zh[1:] - zh[:-1]) < 1e-4))
    ri, zh = ri[keep], zh[keep]
    occ = np.zeros((nx * ny, nz), bool)
    starts = np.searchsorted(ri, np.arange(nx * ny))
    ends = np.searchsorted(ri, np.arange(nx * ny), side="right")
    for c in np.where(ends - starts >= 2)[0]:
        z = zh[starts[c]:ends[c]]
        for k in range(0, len(z) - 1, 2):
            a, b = np.searchsorted(zs, z[k]), np.searchsorted(zs, z[k + 1])
            occ[c, a:b] = True
    occ = occ.reshape(nx, ny, nz)
    # 슬랩별 EDT (겹침 = max_t) + 능선 추출을 슬랩 안에서 (메모리 절약)
    ns = max(1, int(math.ceil(nz * p / slab)))
    ov = int(math.ceil(max_t / p))
    P_, T_ = [], []
    for k in range(ns):
        a = k * nz // ns; b = (k + 1) * nz // ns
        a0, b0 = max(0, a - ov), min(nz, b + ov)
        o = occ[:, :, a0:b0]
        sub = ndimage.distance_transform_edt(np.pad(o, 1), sampling=p)[1:-1, 1:-1, 1:-1].astype(np.float32)
        mx = ndimage.maximum_filter(sub, size=3)
        rg = o & (sub >= mx - 1e-6) & (sub > 0)
        del mx
        rg[:, :, :a - a0] = False
        rg[:, :, a - a0 + (b - a):] = False
        idx = np.argwhere(rg)
        T_.append(2 * sub[rg] - p)
        idx[:, 2] += a0
        P_.append(lo + (idx + 0.5) * p)
        del sub, rg
    pts = np.concatenate(P_); t = np.concatenate(T_)
    return pts, t, occ.sum() * p ** 3

def thick_spots(pts, t, tnom, p, f=1.35):
    sel = t > f * tnom
    if not sel.any():
        return []
    P = pts[sel]; T = t[sel]
    g = np.floor(P / (3 * p)).astype(np.int64)
    # 이웃 격자로 묶기
    key = {tuple(k): i for i, k in enumerate(np.unique(g, axis=0))}
    lab = np.array([key[tuple(k)] for k in g])
    ukeys = np.array(list(key.keys()))
    rows, cols = [], []
    kd = {tuple(k): i for i, k in enumerate(ukeys)}
    for i, k in enumerate(ukeys):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    j = kd.get((k[0] + dx, k[1] + dy, k[2] + dz))
                    if j is not None:
                        rows.append(i); cols.append(j)
    nc, cl = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(ukeys),) * 2))
    comp = cl[lab]
    out = []
    for c in range(nc):
        mk = comp == c
        if mk.sum() < 3:
            continue
        j = np.argmax(T[mk])
        out.append(dict(at=[round(float(v), 1) for v in P[mk][j]], t_max=round(float(T[mk].max()), 2),
                        ratio=round(float(T[mk].max() / tnom), 2), n=int(mk.sum()),
                        risk="기공" if T[mk].max() > 2.0 * tnom else "싱크"))
    out.sort(key=lambda r: -r["t_max"])
    return out

# ------------------------------------------------------------------ 3. 충전
GATE_SPEC = {"door_outer": ("n", 3),   # 디스크 게이트는 126 MPa (> 70) -> 핫러너 순차 밸브 게이트 3개 (앞 흐름이 지나간 뒤 열어 웰드라인 없음)
              "door_inner_bowl": ("disc", (300.0, 530.0)), "control_fascia": ("n", 3)}   # 12-22 합의 게이트

def fill_analysis(m, th_v, mat, t_fill, pmax=70e6, max_gates=8, gate_spec=None):
    V = m.vertices; E = m.edges_unique; L = m.edges_unique_length
    h = np.clip(np.minimum(th_v[E[:, 0]], th_v[E[:, 1]]), 0.5, 20) * 1e-3 * 0.8
    Lmax_guess = float(np.linalg.norm(m.extents))
    v = (Lmax_guess * 1e-3) / t_fill
    n, K = mat["n"], mat["K"]
    gw = (2 * n + 1) / (3 * n) * 6 * v / h
    dpds = 2 * K * gw ** n / h
    w = dpds * L * 1e-3
    G = coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(V),) * 2).tocsr()
    # 겉 껍질(가장 큰 연결 성분)만: 속 빈 보스를 스냅 핀이 막아 생긴 안쪽 닫힌 껍질은 충전 경로가 아님 (12-22)
    ncomp, lab = connected_components(G, directed=False)
    main = np.bincount(lab).argmax()
    inner_shells = int(ncomp - 1)
    rng = np.random.default_rng(0)
    pool = np.where(lab == main)[0]
    if gate_spec and gate_spec[0] == "disc":
        cx, cz = gate_spec[1]
        rr = np.hypot(V[pool, 0] - cx, V[pool, 2] - cz)
        ring = pool[rr < rr.min() + 1.5]
        Dg = dijkstra(G, indices=ring, min_only=True)
        fin = np.isfinite(Dg) & (lab == main)
        pm = float(Dg[fin].max())
        return dict(gates=[["디스크 게이트 (창 구멍 안쪽 테두리 전체)", round(float(rr.min()), 1)]], n_gates=1, disc=True, p_fill_MPa=round(pm / 1e6, 1),
                    v_front_m_s=round(v, 3), unreached_pct=round(100 * (1 - fin[pool].mean()), 2), inner_shells=inner_shells)
    if gate_spec and gate_spec[0] == "n":
        max_gates = gate_spec[1]
    cand = rng.choice(pool, size=min(40, len(pool)), replace=False)
    D = dijkstra(G, indices=cand)
    best = cand[np.argmin(np.nanmax(np.where(np.isfinite(D), D, np.nan), axis=1))]
    gates = [int(best)]
    while True:
        Dg = dijkstra(G, indices=gates, min_only=True)
        fin = np.isfinite(Dg) & (lab == main)
        pm = float(Dg[fin].max())
        if (pm < pmax and not (gate_spec and gate_spec[0] == "n" and len(gates) < max_gates)) or len(gates) >= max_gates:
            break
        gates.append(int(np.argmax(np.where(fin, Dg, -1))))
    # 다시 각 게이트 위치를 가장 압력이 큰 점 쪽으로 조금 옮기는 대신 그대로 둔다 (보수적)
    return dict(gates=[[round(float(c), 1) for c in V[g]] for g in gates], n_gates=len(gates), p_fill_MPa=round(pm / 1e6, 1),
                v_front_m_s=round(v, 3), unreached_pct=round(100 * (1 - fin[pool].mean()), 2), inner_shells=inner_shells)

def genus(m):
    # 껍질마다 종수 (관통 구멍 수)
    g = 0
    for s in m.split(only_watertight=False):
        chi = len(s.vertices) - len(s.edges_unique) + len(s.faces)
        g += max(0, round((2 - chi) / 2))
    return g

def analyse(name, shape, material, pull):
    t0 = time.time()
    mk = matkey(material); mat = MAT[mk]
    bb = shape.BoundingBox()
    vol_bb = bb.xlen * bb.ylen * bb.zlen
    p = 0.4 if vol_bb < 4.0e7 else 0.5
    if vol_bb > 1.5e7:
        p = 0.8
# 01-01: 큰 하우징은 0.5 mm 격자에서 메모리가 모자라 (OOM) 0.8 mm 로; 살 두께 ±0.4 오차는 보고서에 적음
    if min(bb.xlen, bb.ylen, bb.zlen) < 30 and vol_bb < 2e5:
        p = 0.2
    m = to_mesh(shape, 0.2 if vol_bb < 2e6 else 0.4)
    pts, t, vol = voxel_thickness(m, p)
    hist, edges_ = np.histogram(t, bins=np.arange(0, 40, p / 2))
    w = hist * (edges_[:-1] + p / 4)
    tnom = float(edges_[np.argmax(w)] + p / 4)
    tnom = max(tnom, float(np.percentile(t, 30)))
    spots = thick_spots(pts, t, tnom, p)
    np.savez_compressed(os.path.join(OUT, "mold_thick", f"{name}.npz"), pts=pts.astype(np.float32), t=t.astype(np.float32), tnom=tnom)
    # 표면 꼭짓점 두께: 가까운 능선 두께
    from scipy.spatial import cKDTree
    kt = cKDTree(pts)
    dd, ii = kt.query(m.vertices, k=1)
    th_v = t[ii]
    # 구배·언더컷
    d = np.array(pull, float)
    fn = m.face_normals; areas = m.area_faces; cen = m.triangles_center
    dot = fn @ d
    zero = np.abs(dot) < math.sin(math.radians(0.5))
    s_ = np.sign(dot); s_[s_ == 0] = 1
    idx = np.where(~zero)[0]
    hit = np.zeros(len(fn), bool)
    if len(idx):
        hit[idx] = m.ray.intersects_any(cen[idx] + fn[idx] * 0.05, s_[idx, None] * d[None, :])
    # 구배 0° 면의 깊이 (빼기 방향 길이) -> 1° 구배를 넣으면 한쪽 치수 변화
    zdepth = float(np.ptp(m.vertices @ d))
    res = dict(material=mk, pull=list(pull), voxel_mm=p, volume_cm3=round(vol / 1000, 1),
               t_nom=round(tnom, 2), t_p50=round(float(np.median(t)), 2), t_p95=round(float(np.percentile(t, 95)), 2),
               t_max=round(float(t.max()), 2), thick_spots=spots[:12], n_spots=len(spots),
               n_void=sum(1 for s in spots if s["risk"] == "기공"),
               zero_draft_pct=round(100 * areas[zero].sum() / areas.sum(), 1), undercut_cm2=round(areas[hit].sum() / 100, 1),
               depth_mm=round(zdepth, 1), draft_1deg_change_mm=round(zdepth * math.tan(math.radians(1.0)), 2),
               holes_genus=genus(m))
    if mk != "ADC12":
        tc_nom = tnom ** 2 / (math.pi ** 2 * mat["a"]) * math.log(8 / math.pi ** 2 * (mat["Tm"] - mat["Tw"]) / (mat["Te"] - mat["Tw"]))
        tmax = res["t_p95"] if not spots else max(res["t_p95"], spots[0]["t_max"])
        tc_max = tmax ** 2 / (math.pi ** 2 * mat["a"]) * math.log(8 / math.pi ** 2 * (mat["Tm"] - mat["Tw"]) / (mat["Te"] - mat["Tw"]))
        t_fill = float(np.clip(vol / 1000 / 150.0, 0.6, 4.0))
        res.update(cooling_nom_s=round(tc_nom, 1), cooling_thick_s=round(tc_max, 1), t_fill_s=round(t_fill, 2))
        res["fill"] = fill_analysis(m, th_v, mat, t_fill, gate_spec=GATE_SPEC.get(name))
        res["welds"] = res["holes_genus"] + res["fill"]["n_gates"] - 1 - (1 if res["fill"].get("disc") else 0)
        # 두께 차 수축 (두꺼운 곳은 수축률 높음: 1 mm 당 +0.1 %p, PP 계열 문헌 경향) -> 휨 지표
        ds = 0.1 * (tmax - tnom)
        res["diff_shrink_pct"] = round(ds, 2)
    res["sec"] = round(time.time() - t0, 1)
    return res

if __name__ == "__main__":
    import build2 as B
    from core import PARTS
    only = sys.argv[1:]
    path = os.path.join(OUT, "mold.json")
    R = json.load(open(path)) if os.path.exists(path) else {}
    for n, pull in PULL.items():
        if only and n not in only:
            continue
        P = PARTS[n]
        shp = P["shape"]
        if n == "drum_lifters_x3":       # 같은 리프터 3개 -> 하나만
            shp = max(shp.Solids(), key=lambda q: q.Volume())
            c_ = shp.Center(); import geom as G_
            r_ = np.array([c_.x - G_.CX, 0.0, c_.z - G_.CZ]); pull = tuple((r_ / np.linalg.norm(r_)).round(4))   # 반경 방향으로 뺌
        try:
            R[n] = analyse(n, shp, P["material"], pull)
        except Exception as e:
            import traceback; traceback.print_exc()
            R[n] = dict(error=str(e))
        print(n, json.dumps({k: v for k, v in R[n].items() if k != "thick_spots"}, ensure_ascii=False)); sys.stdout.flush()
        json.dump(R, open(path, "w"), indent=1, ensure_ascii=False)
