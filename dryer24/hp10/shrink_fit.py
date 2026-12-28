"""사출 수축·후수축·흡습·운전 온도가 맞물림에 주는 영향 (2026-12-20).

각 사출 부품 M 에 대해 치수 변화율 eps 의 두 극단을 정한다 (금형은 공칭 수축으로 깎는다고 봄):
  eps_lo = -(수축 범위 반폭) - 후수축 - CTE x 18 K (5 C 보관)      -> 가장 작아진 경우
  eps_hi = +(수축 범위 반폭) + 흡습 팽창 + CTE x dT_운전           -> 가장 커진 경우
부품을 기준점 (체결점 무게중심, 없으면 상자 중심) 둘레로 (1+eps) 배 하고
 (1) 3 mm 안에 있는 모든 이웃 부품과의 최소 틈 (OCC 거리) 과 겹침 부피를 다시 잰다.
 (2) 체결점 위치 어긋남 |p - c| x |eps| 를 나사 구멍 여유 (관통 구멍 반경 여유 합) 와 비교.
결과: out/shrink_fit.json
"""
import json, os, sys, math
import numpy as np
import cadquery as cq
from cadquery import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build2 as B
from core import PARTS, JOINTS, CLEAR
from mold2 import MAT, matkey, PULL

HOT = {"hp_module_lower": 45, "hp_module_upper": 45, "fan_housing_rear": 45, "fan_housing_front": 45, "fan_impeller_FC170x80": 45,
       "rear_duct": 50, "lint_housing": 50, "lint_filter": 50, "door_inner_bowl": 50, "drum_lifters_x3": 50, "plinth_filter_cassette": 25,
       "bearing_housing": 50, "evap_top_foam": 45}
# 금형 수정(T1~T2) 뒤 양산 산포 3σ [%] (공정·로트), 후수축 산포 (조립까지 시간 차) [%]
PROC3S = {"PP": 0.30, "PP-T20": 0.20, "PP-G20": 0.30, "ABS": 0.15, "PC": 0.12, "PMMA": 0.15, "PA66": 0.40, "ADC12": 0.10}
POST3S = {"PP": 0.15, "PP-T20": 0.10, "PP-G20": 0.05, "ABS": 0.03, "PC": 0.0, "PMMA": 0.0, "PA66": 0.10, "ADC12": 0.0}
def other_cte(name):
    P2 = PARTS.get(name, {})
    m = str(P2.get("material", ""))
    if any(k in m for k in ("SECC", "SPCC", "강", "STS", "Steel", "SGCC")):
        return 1.2e-5
    if "Cu" in m or "Al" in m:
        return 1.7e-5 if "Cu" in m else 2.3e-5
    if "EPDM" in m or "스펀지" in m or "펠트" in m or "실리콘" in m:
        return None          # 압축되는 부품: 간섭 판단에서 뺌
    try:
        return MAT[matkey(m)]["cte"] if any(k in m for k in ("PP", "ABS", "PC", "PA", "PMMA", "ADC")) else 1.2e-5
    except Exception:
        return 1.2e-5
def eps_pair(mk, name, other):
    """다른 부품 기준 상대 치수 변화 (lo, hi). 공정+후수축 산포는 RSS, 온도는 두 재질 CTE 차."""
    m = MAT[mk]
    a2 = other_cte(other) if other else 1.2e-5
    if a2 is None:
        return None
    mk2 = matkey(str(PARTS.get(other, {}).get("material", ""))) if other else None
    s2 = PROC3S.get(mk2, 0.0) if (other and a2 != 1.2e-5) else 0.05
    var = math.sqrt(PROC3S[mk] ** 2 + POST3S[mk] ** 2 + s2 ** 2) / 100
    moist = m["moist"] / 100 / 2       # 흡습은 건조~평형 사이 절반 흔들림 (금형은 중간으로 맞춤)
    dT = HOT.get(name, 12)
    lo = -var - moist - max(0.0, (m["cte"] - a2)) * 18 + min(0.0, (m["cte"] - a2)) * dT
    hi = var + moist + max(0.0, (m["cte"] - a2)) * dT - min(0.0, (m["cte"] - a2)) * 18
    return lo, hi
def dist(a, b):
    try:
        return a.distance(b)
    except Exception:
        return float("nan")

def overlap(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")

def scaled(shape, c, f):
    return shape.translate(-c).scale(f).translate(c)

def bbox_near(a, b, tol=3.0):
    A, Bb = a.BoundingBox(), b.BoundingBox()
    return not (A.xmax + tol < Bb.xmin or Bb.xmax + tol < A.xmin or A.ymax + tol < Bb.ymin or Bb.ymax + tol < A.ymin
                or A.zmax + tol < Bb.zmin or Bb.zmax + tol < A.zmin)

R = {}
names = [n for n in PULL if n in PARTS]
only = sys.argv[1:]
for n in names:
    if only and n not in only:
        continue
    P = PARTS[n]; S = P["shape"]; mk = matkey(P["material"])
    solids = S.Solids() if len(S.Solids()) > 1 else [S]
    lo0, hi0 = eps_pair(mk, n, None)
    res = dict(material=mk, eps_steel_lo_pct=round(lo0 * 100, 3), eps_steel_hi_pct=round(hi0 * 100, 3), neighbors=[], fasteners=[])
    for si, Ss in enumerate(solids):
        bbs = Ss.BoundingBox()
        js = [j for j in JOINTS if (n in j["clamps"] or j["thread_into"] == n)
              and bbs.xmin - 5 <= j["p"][0] <= bbs.xmax + 5 and bbs.ymin - 15 <= j["p"][1] <= bbs.ymax + 15 and bbs.zmin - 5 <= j["p"][2] <= bbs.zmax + 5]
        c = V(*np.mean([j["p"] for j in js], axis=0)) if js else Ss.BoundingBox().center
        for m2, P2 in PARTS.items():
            if m2 == n or P2.get("shape") is None or not bbox_near(Ss, P2["shape"]):
                continue
            g0 = dist(Ss, P2["shape"])
            if not (g0 < 3.0):
                continue
            e = eps_pair(mk, n, m2)
            if e is None:
                continue
            lo, hi = e
            glo, ghi = dist(scaled(Ss, c, 1 + lo), P2["shape"]), dist(scaled(Ss, c, 1 + hi), P2["shape"])
            ent = dict(part=m2, solid=si, g0=round(g0, 3), g_lo=round(glo, 3), g_hi=round(ghi, 3), eps=[round(lo * 100, 3), round(hi * 100, 3)])
            if g0 > 0.02 and min(glo, ghi) < 0.005:
                v_lo = overlap(scaled(Ss, c, 1 + lo), P2["shape"]) if glo < 0.005 else 0.0
                v_hi = overlap(scaled(Ss, c, 1 + hi), P2["shape"]) if ghi < 0.005 else 0.0
                ent["interference_mm3"] = round(max(v_lo, v_hi), 2)
            res["neighbors"].append(ent)
        for j in js:
            p = V(*j["p"]); r = (p - c).Length
            others = [q for q in j["clamps"] + [j["thread_into"]] if q and q != n]
            worst = 0.0
            for q in others:
                e = eps_pair(mk, n, q)
                if e:
                    worst = max(worst, abs(e[0]), abs(e[1]))
            shift = r * worst
            clr = (CLEAR.get(j["d"], j["d"] + 0.6) - j["d"]) / 2
            nclamp = len([q for q in j["clamps"] if q != n]) + (1 if n in j["clamps"] else 0)
            allow = clr * max(1, nclamp)
            res["fasteners"].append(dict(name=j["name"], r_mm=round(r, 1), shift_mm=round(shift, 3), allow_mm=round(allow, 2), ok=bool(shift <= allow)))
    res["interferences"] = [e for e in res["neighbors"] if e.get("interference_mm3", 0) > 0.5]
    res["fastener_fail"] = [f for f in res["fasteners"] if not f["ok"]]
    R[n] = res
    print(n, mk, res["eps_steel_lo_pct"], res["eps_steel_hi_pct"], "이웃", len(res["neighbors"]), "간섭", [(e["part"], e["g0"], e["interference_mm3"]) for e in res["interferences"]],
          "나사 어긋남 초과", [(f["name"], f["shift_mm"], f["allow_mm"]) for f in res["fastener_fail"]]); sys.stdout.flush()
    path = os.path.join(B.OUT, "shrink_fit.json")
    old = (json.load(open(path)) if (only and os.path.exists(path)) else {})
    old.update(R); json.dump(old, open(path, "w"), indent=1, ensure_ascii=False)
