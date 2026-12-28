"""냉매 회로 설계: 모세관 길이와 충전량 정하기 (양산 개발에서 하는 '충전량 스윕' 시험을 모델로).
기준 운전점: 건조 중반 정상상태 (증발기 입구 공기 40 C / RH 90 %, 풍량 300 m3/h, 실내 23 C, 보조팬 OFF).
1) 모세관 Ø1.4 (안지름) 길이 스윕 x 충전량 스윕 -> 과열도·과냉도·COP·토출온도
2) 목표: 과열 3~6 K, 과냉 3~8 K, 토출 < 95 C 에서 COP(가열) 최대. 고른 값 -> out/ref_design.json
"""
import json, sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim2 import *

air = (40.0, 0.9 * w_sat(40.0), 0.0900, 23.0, False, 1.0, 1.0, 230.0)
rows = []
import sys as _s
LAY = _s.argv[1] if len(_s.argv) > 1 else "liquid"
CASES = [(LAY, 4.75e-3 if LAY == "liquid" else 3.26e-3)]
for (lay, liqD), D, L, ch in itertools.product(CASES, (1.5e-3, 1.6e-3, 1.7e-3), (0.9, 1.2, 1.6, 2.0), (110, 125, 140, 155, 170, 190)):
            cyc = Cycle2(ch, D, L, aux_pos=lay, liq_D=liqD)
            try:
                s = cyc.solve(air)
            except Exception as ex:
                print("fail", D, L, ch, ex); continue
            r = dict(D_mm=D * 1e3, L_m=L, charge_g=ch, Te=round(s["Te"], 1), Tc=round(s["Tc"], 1), SH=round(s["SH"], 1),
                     SC=round(s["SC"], 1), x1=round(s["x1"], 3), m_gs=round(s["m"] * 1e3, 2), Wel=round(s["Wel"]), Qe=round(s["Qe"]),
                     Qc=round(s["Qc"]), Tdis=round(s["T2"], 1), COPh=round(s["Qc"] / s["Wel"], 2),
                     dPe_bar=round(s["dPe"] / 1e5, 3), dPc_bar=round(s["dPc"] / 1e5, 3),
                     M={k: round(v * 1e3, 1) for k, v in s["M"].items()}, resid=[round(v, 4) for v in s["resid"]],
                     dehum_gh=round(s["evap"]["cond_w"] * 3.6e6), layout=lay, liqD=liqD)
            rows.append(r); print({k: v for k, v in r.items() if k != "M"}, r["M"]["total"], flush=True)
ok = [r for r in rows if 2.0 <= r["SH"] <= 10 and 2.0 <= r["SC"] <= 9 and r["Tdis"] < 95 and max(map(abs, r["resid"])) < 0.01
      and r["charge_g"] <= 150]
best = max(ok, key=lambda r: r["dehum_gh"] / (r["Wel"] + 250)) if ok else None   # 기계 전체 전력 (팬·모터 250 W) 기준 SMER
print("BEST", best)
json.dump(dict(rows=rows, best=best), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"sizing_{LAY}.json"), "w"), indent=1, ensure_ascii=False)
if best:
    json.dump(dict(charge_g=best["charge_g"], cap_D=best["D_mm"] * 1e-3, cap_L=best["L_m"], aux_pos=lay, liq_D=liqD),
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", f"ref_design_{LAY}.json"), "w"))
