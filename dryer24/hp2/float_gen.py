"""shrink_fit.json 의 부품별 최악 상대 치수 변화로 나사 구멍 여유(반경)를 정해 out/float.json 에 씀.
기준 구멍 = 패턴 무게중심에 가장 가까운 체결점 (둥근 구멍 유지). 나머지는 기준에서의 거리 x 변화율 - 기본 여유 + 0.1 을 0.25 단위로 올림."""
import json, os, math
import numpy as np
import geom
from core import JOINTS, CLEAR
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SF = json.load(open(os.path.join(OUT, "shrink_fit.json")))
FL = {}
# 가운데 맞춤 형상이 있는 부품: 기준 = 패턴 중심 (덕트 가운데 관이 베어링 하우징 통에 끼워짐)
CENTER_DATUM = {"rear_duct"}
J = {j["name"]: j for j in JOINTS}
for part, r in SF.items():
    fs = r["fasteners"]
    if len(fs) < 2:
        continue
    rate = max((f["shift_mm"] / f["r_mm"]) for f in fs if f["r_mm"] > 1)
    pts = np.array([J[f["name"]]["p"] for f in fs])
    c = pts.mean(0)
    # 부품 안 패턴이 여러 덩어리(리프터 3개)면 가까운 것끼리: 각 체결점마다 반경 300 안의 점들로 기준을 따로
    for f in fs:
        p = np.array(J[f["name"]]["p"])
        if part == "drum_lifters_x3":          # 리프터마다 따로 (이름 scr_lift_<각도>_<y>)
            key = f["name"].split("_")[2]
            grp = [np.array(J[g["name"]]["p"]) for g in fs if g["name"].split("_")[2] == key]
        else:                                   # 같은 상대 부품끼리 한 패턴 (모듈 아래: 바닥판 귀 / 덮개 / 펌프 따로)
            key = lambda g: frozenset(q for q in J[g["name"]]["clamps"] + [J[g["name"]]["thread_into"]] if q and q != part)
            grp = [np.array(J[g["name"]]["p"]) for g in fs if key(g) == key(f)]
        gc = np.mean(grp, 0)
        datum = gc if part in CENTER_DATUM else min(grp, key=lambda q: np.linalg.norm(q - gc))
        d = float(np.linalg.norm(p - datum))
        need = d * rate - f["allow_mm"]
        fl = 0.0 if d < 1e-6 else (0.0 if need <= 0.15 else math.ceil(need / 0.25) * 0.25)   # 0.15 이하는 나사·수지 탄성으로 흡수
        FL[f["name"]] = max(FL.get(f["name"], 0.0), fl)
FL = {k: v for k, v in FL.items() if v > 0}
json.dump(FL, open(os.path.join(OUT, "float.json"), "w"), indent=1, ensure_ascii=False)
print(len(FL), "체결점에 여유", sorted(FL.items(), key=lambda kv: -kv[1])[:15])
