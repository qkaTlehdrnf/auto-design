"""모듈별 양산성(DFM) 검사.

1) 판금: 구멍 지름 >= t, 구멍-가장자리 >= 1.5t, 구멍-굽힘선 >= 2.5t + R, 플랜지 높이 >= 3t + R, 구멍 사이 살 >= 2t,
   전개 크기 (1250 x 2500 코일 폭 이내), 소재 이용률. (사내 표준이 없어 일반 판금 설계 지침 값을 씀)
2) 사출·다이캐스트: 광선 투사로 살두께 분포 (최소·최대·두께비), 빼기 방향 기준 빼기구배 0° 면적과 언더컷 면적,
   투영 면적 x 금형 내압 40 MPa 로 형체력, 냉각 시간 (평판 식), 수축 편차.
3) 공차 누적: 핵심 치수 사슬 8개를 몬테카를로 20만 회 (공차 = 3σ, 정규분포)로 불량률과 Cpk.
실행: python3 dfm2.py -> out/dfm.json
"""
import math, json, os, sys
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point, box as sbox
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build2 as B
from core import PARTS

OUT = B.OUT
RES = {}

# ------------------------------------------------------------------ 1. 판금
def sheet_check(name, sh):
    t = sh["t"]; L, Wd = sh["L"], sh["Wd"]; Rb = t
    rules = dict(min_d=t, edge=1.5 * t, bend=2.5 * t + Rb, flange=3 * t + Rb, web=2 * t)
    plate = sbox(0, 0, L, Wd)
    flanged = {e for e in sh["fl"]}
    edges = {"u0": lambda u, v: u, "u1": lambda u, v: L - u, "v0": lambda u, v: v, "v1": lambda u, v: Wd - v}
    holes, cut_polys = [], []
    for k, d in sh["cuts"]:
        if k == "c":
            holes.append(Point(d[0], d[1]).buffer(d[2] / 2, 32));
        elif k == "r":
            cut_polys.append(sbox(d[0], d[1], d[2], d[3]))
        else:
            cut_polys.append(Polygon(d))
    viol = []
    allc = holes + cut_polys
    for i, g in enumerate(allc):
        is_hole = i < len(holes)
        if is_hole:
            dia = 2 * math.sqrt(g.area / math.pi)
            if dia < rules["min_d"] - 1e-6:
                viol.append(f"구멍 Ø{dia:.1f} < t")
        gi = g.intersection(plate)
        if gi.is_empty:
            continue
        if not plate.buffer(-0.01).contains(g):
            # 가장자리를 끊는 노치: 굽힘선과의 거리만 본다
            pass
        for e, f in edges.items():
            bb = g.bounds
            dmin = min(f(bb[0], bb[1]), f(bb[2], bb[3]), f(bb[0], bb[3]), f(bb[2], bb[1]))
            if dmin <= 0.01:
                continue          # 가장자리로 열린 노치
            need = rules["bend"] if e in flanged else rules["edge"]
            if dmin < need - 1e-6:
                viol.append(f"{'구멍' if is_hole else '창'} 가장자리({e}{' 굽힘' if e in flanged else ''})까지 {dmin:.1f} < {need:.1f}")
    for i in range(len(allc)):
        for j in range(i + 1, len(allc)):
            dd = allc[i].distance(allc[j])
            if 0 < dd < rules["web"] - 1e-6:
                viol.append(f"구멍 사이 살 {dd:.1f} < {rules['web']:.1f}")
    for e, f in sh["fl"].items():
        if f["h"] < rules["flange"] - 1e-6:
            viol.append(f"플랜지 {e} 높이 {f['h']:.1f} < {rules['flange']:.1f}")
    for (e, k, d) in sh["fcuts"]:
        if k == "c":
            s_, dist, dia = d
            if dist - dia / 2 < rules["bend"] - 1e-6:
                viol.append(f"플랜지 {e} 구멍 굽힘선까지 {dist - dia / 2:.1f} < {rules['bend']:.1f}")
    flat = PARTS[name]["flat"]
    from shapely.ops import unary_union
    fl_poly = unary_union([sbox(*r) for r in flat["rects"]])
    bx = fl_poly.bounds
    blank = (bx[2] - bx[0], bx[3] - bx[1])
    util = fl_poly.area / (blank[0] * blank[1])
    # 중복 메시지 정리
    uniq = {}
    for v in viol:
        uniq[v] = uniq.get(v, 0) + 1
    return dict(t=t, blank_mm=[round(blank[0], 1), round(blank[1], 1)], fits_coil=min(blank) <= 1250 and max(blank) <= 2500,
                utilization=round(util, 2), holes=len(holes), cutouts=len(cut_polys),
                violations=[f"{k} (x{n})" if n > 1 else k for k, n in uniq.items()], rules={k: round(v, 2) for k, v in rules.items()})

sheet_res = {}
for n, p in PARTS.items():
    if p.get("sheet"):
        sheet_res[n] = sheet_check(n, p["sheet"])
RES["sheet_metal"] = sheet_res

# ------------------------------------------------------------------ 2. 사출·다이캐스트
PULL = {"hp_module_lower": (0, 0, 1), "hp_module_upper": (0, 0, 1), "rear_duct": (0, 1, 0), "water_tank": (0, 0, 1), "tank_housing": (0, 1, 0), "door_bowl": (0, 1, 0), "fan_housing_rear": (0, 1, 0), "fan_housing_front": (0, 1, 0), "fan_impeller_FC170x80": (0, 1, 0), "drum_lifters_x3": (0, 1, 0), "plinth_filter_cassette": (0, 1, 0), "kick_flap": (0, 1, 0), "door_ring": (0, 1, 0), "lint_housing": (0, 0, 1), "lint_filter": (0, 0, 1), "door_trim": (0, 1, 0), "evap_guard": (0, 1, 0), "band_control_homelip": (0, 1, 0), "ui_carrier_fr": (0, 1, 0), "cond_rear_divider": (0, 0, 1), "sump_cover": (0, 0, 1), "finger_guard": (0, 1, 0), "control_skin": (0, 1, 0), "cmp_terminal_cover": (0, 0, 1), "blank_cover": (0, 1, 0), "aux_fan_shroud": (0, 1, 0), "e50_spk_tub": (0, 1, 0), "door_catch": (0, 1, 0), "harness_drive_cover": (0, 0, 1), "knob": (0, 1, 0), "capillary_cap": (0, 0, 1), "defl_pulley": (0, 1, 0), "hinge_barrel_1": (0, 0, 1), "latch_hook": (0, 1, 0)}
# 01-01: 지금 hp10 부품 (D2 앞면 포함) 으로 바꿈; 옛 door_outer·door_inner_bowl·control_fascia·button_cap_1·display_lens·bearing_housing 는 d2front 에서 빠짐
MAT = {"PP": (0.085, 230, 40, 95, 40e6), "ABS": (0.11, 240, 50, 90, 50e6), "PC": (0.12, 300, 85, 130, 60e6),
       "ADC12": (40.0, 650, 200, 400, 60e6), "PA66": (0.12, 290, 80, 150, 60e6)}
def matkey(m):
    for k in ("ADC12", "PA66", "PC", "ABS", "PP"):
        if k in m:
            return k
    return "PP"

def to_mesh(s, tol=0.3):
    vs, fs = s.tessellate(tol, 0.4)
    return trimesh.Trimesh(np.array([v.toTuple() for v in vs]), np.array(fs), process=True)

def molded_check(name, pull):
    s = PARTS[name]["shape"]
    m = to_mesh(s)
    rng = np.random.default_rng(0)
    pts, fid = trimesh.sample.sample_surface(m, 6000, seed=1)
    nrm = m.face_normals[fid]
    # 살두께: 안쪽(-n)으로 쏜 광선이 처음 만나는 면까지
    org = pts - nrm * 0.02
    loc, ri, _ = m.ray.intersects_location(org, -nrm, multiple_hits=False)
    th = np.full(len(pts), np.nan)
    th[ri] = np.linalg.norm(loc - org[ri], axis=1)
    th = th[np.isfinite(th)]
    th = th[th < 60]
    # 빼기구배 / 언더컷
    d = np.array(pull, float)
    areas = m.area_faces; fn = m.face_normals; cen = m.triangles_center
    dot = fn @ d
    zero = np.abs(dot) < math.sin(math.radians(0.5))
    s_ = np.sign(dot); s_[s_ == 0] = 1
    dirs = (s_[:, None] * d[None, :])
    test = ~zero
    hit = np.zeros(len(fn), bool)
    idx = np.where(test)[0]
    if len(idx):
        h = m.ray.intersects_any(cen[idx] + fn[idx] * 0.05, dirs[idx])
        hit[idx] = h
    under_area = areas[hit].sum()
    zero_area = areas[zero].sum()
    # 투영 면적 (빼기 방향)
    proj = m.projected(normal=d) if hasattr(m, "projected") else None
    try:
        pa = abs(trimesh.path.polygons.projected(m, normal=d).area)
    except Exception:
        # 근사: 빼기 방향을 향한 면의 투영 넓이 합
        pa = float((areas * np.clip(dot, 0, None)).sum())
    mk = matkey(PARTS[name]["material"])
    alpha, Tm, Tw, Te, Pc = MAT[mk]
    s_nom = float(np.percentile(th, 50)) if len(th) else 3.0
    s_max = float(np.percentile(th, 98)) if len(th) else 3.0
    s_cool = float(np.percentile(th, 90)) if len(th) else 3.0     # 냉각은 두꺼운 10 % 기준 (모서리 광선 튐 제외)
    thick_pct = float(100 * np.mean(th > 2.0 * s_nom)) if len(th) else 0.0
    tc = s_cool ** 2 / (math.pi ** 2 * alpha) * math.log(8 / math.pi ** 2 * (Tm - Tw) / (Te - Tw)) if mk != "ADC12" else 8.0
    bb = s.BoundingBox()
    Lmax = max(bb.xlen, bb.ylen, bb.zlen)
    return dict(material=mk, pull=pull, thickness_mm=dict(p2=round(float(np.percentile(th, 2)), 2), median=round(s_nom, 2),
                                                          p90=round(s_cool, 2), p98=round(s_max, 2), ratio=round(s_cool / max(s_nom, 0.1), 2),
                                                          thick_over_2x_pct=round(thick_pct, 1)),
                zero_draft_area_cm2=round(zero_area / 100, 1), zero_draft_pct=round(100 * zero_area / areas.sum(), 1),
                undercut_area_cm2=round(under_area / 100, 1), projected_cm2=round(pa / 100, 0),
                clamp_t=round(pa * 1e-6 * Pc / 9810, 0), cooling_s=round(tc, 1),
                shrink_dev_mm=round(Lmax * 0.003, 2) if mk != "ADC12" else round(Lmax * 0.001, 2), Lmax_mm=round(Lmax, 0))

mold_res = {}
for n, pull in PULL.items():
    try:
        mold_res[n] = molded_check(n, pull)
    except Exception as e:
        mold_res[n] = dict(error=str(e))
    print(n, mold_res[n]); sys.stdout.flush()
RES["molded"] = mold_res

# ------------------------------------------------------------------ 3. 공차 누적 몬테카를로
N = 200_000
rng = np.random.default_rng(42)
def nrm(t):
    return rng.normal(0, t / 3, N)
chains = {}
def chain(name, nominal, parts, lo=None, hi=None, unit="mm", note=""):
    v = nominal + sum(x for _, x in parts)
    fail = np.zeros(N, bool)
    if lo is not None: fail |= v < lo
    if hi is not None: fail |= v > hi
    mu, sd = v.mean(), v.std()
    cpk = min([(mu - lo) / (3 * sd)] if lo is not None else [9] + [] ) if hi is None else min((mu - lo) / (3 * sd) if lo is not None else 9, (hi - mu) / (3 * sd))
    contrib = {k: round(float(np.var(x) / np.var(v - nominal) * 100), 1) for k, x in parts}
    chains[name] = dict(nominal=nominal, mean=round(float(mu), 3), sd=round(float(sd), 3), lo=lo, hi=hi, unit=unit,
                        fail_ppm=round(float(fail.mean() * 1e6)), cpk=round(float(cpk), 2), contrib_pct=contrib, note=note)

chain("앞 펠트 압착량 (드럼 앞면 - 칸막이)", 2.5, [
    ("뒤 칸막이 y 위치 (옆판 구멍·플랜지 굽힘)", nrm(0.5)), ("베어링 자리 깊이 (가공)", nrm(0.05)),
    ("드럼 길이 (용접 조립)", nrm(0.8)), ("허브 어깨 위치", nrm(0.2)), ("앞 칸막이 y 위치", nrm(0.5)),
    ("앞 칸막이 평면도", nrm(0.6)), ("드럼 앞면 축방향 흔들림", nrm(1.0)), ("펠트 두께", nrm(0.5))], lo=0.8, hi=5.0,
    note="펠트 자유 두께를 36.5 mm 로 정해 공칭 2.5 mm 압착 (CAD 는 압착 전 형상)")
chain("드럼 앞면 - 린트 하우징 틈", 4.0, [
    ("뒤 칸막이 y 위치", nrm(0.5)), ("드럼 길이", nrm(0.8)), ("허브 어깨", nrm(0.2)), ("앞 칸막이 y 위치", nrm(0.5)),
    ("린트 하우징 깊이 (사출 수축 0.3 %)", nrm(0.1)), ("린트 하우징 휨", nrm(0.4)), ("드럼 흔들림", nrm(1.0))], lo=0.5)
chain("코일 - 모듈 옆벽 틈 (한쪽)", 2.5, [
    ("모듈 안폭 299 수축 편차 (±0.3 %) / 2", nrm(0.45)), ("모듈 벽 휨", nrm(0.5)), ("코일 전장 (관 절단 + 벤드)", nrm(0.5)),
    ("코일 놓임 위치", nrm(0.5))], lo=0.3)
chain("임펠러 앞 - 벨마우스 축방향 틈 (현 설계 1.0)", 1.0, [
    ("앞판 두께·위치 (사출)", nrm(0.25)), ("모터 플랜지 - 로터", nrm(0.2)), ("임펠러 허브 압입 위치", nrm(0.3)),
    ("하우징 깊이 87 수축", nrm(0.22)), ("임펠러 슈라우드 휨", nrm(0.3)), ("모터 축방향 유격", nrm(0.15))], lo=0.3)
chain("임펠러 앞 - 벨마우스 축방향 틈 (수정안 2.5)", 2.5, [
    ("앞판 두께·위치 (사출)", nrm(0.25)), ("모터 플랜지 - 로터", nrm(0.2)), ("임펠러 허브 압입 위치", nrm(0.3)),
    ("하우징 깊이 87 수축", nrm(0.22)), ("임펠러 슈라우드 휨", nrm(0.3)), ("모터 축방향 유격", nrm(0.15))], lo=0.3)
chain("문 가스켓 압착량", 1.5, [
    ("경첩 위치 (볼트 구멍 유격, 지그 조립)", nrm(0.3)), ("경첩 날개 휨", nrm(0.2)), ("앞판 평면도 (0.8 mm 판)", nrm(0.8)),
    ("문 볼 플랜지 (사출 ±0.3 %)", nrm(0.35)), ("가스켓 두께", nrm(0.3))], lo=0.4, hi=3.0)
chain("드럼 앞 중심 높이 (롤러 지지) - 뒤 베어링 중심", 0.0, [
    ("롤러 브래킷 축 구멍 (프레스)", nrm(0.15)), ("브래킷 - 칸막이 체결", nrm(0.3)), ("앞 칸막이 높이", nrm(0.4)),
    ("롤러 외경", nrm(0.1)), ("드럼 앞 링 진원도", nrm(0.5)), ("뒤 칸막이 높이", nrm(0.4)), ("베어링 하우징 위치", nrm(0.1))],
    lo=-1.5, hi=1.5, note="1.5 mm 를 넘으면 펠트 압착이 둘레 방향으로 고르지 않아 누설 증가")
chain("벨트 중심거리 편차 (아이들러 흡수 한계 ±4)", 0.0, [
    ("모터 앞 받침판 구멍", nrm(0.2)), ("받침판 - 바닥판", nrm(0.5)), ("뒤 칸막이 베어링 위치", nrm(0.5)),
    ("드럼 지름 (롤 벤딩)", nrm(1.0)), ("벨트 길이 (±0.4 %)", nrm(8.3 / 2))], lo=-4, hi=4)
RES["tolerance"] = chains
json.dump(RES, open(os.path.join(OUT, "dfm.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in RES.items() if k != "molded"}, indent=1, ensure_ascii=False)[:6000])
