"""12-25 북미 125 g 후보 (인증·QA): 7 cc 인버터 45 Hz (시간의 약 74 %) / 55 Hz (데우기), 드럼 출구 공기 3 조건."""
import sys, json, itertools, time
sys.path.insert(0, "/mnt/project-files/dryer24/hp2")
from sim2 import *
AIRS = {"mid40": (40.0, 0.9 * w_sat(40.0), 0.0900, 23.0, False, 1.0, 1.0, 230.0),
        "warm32": (32.0, 0.9 * w_sat(32.0), 0.0900, 23.0, False, 1.0, 1.0, 230.0),
        "late46": (46.0, 0.6 * w_sat(46.0), 0.0900, 23.0, False, 1.0, 1.0, 230.0)}
out = []; t0 = time.time()
for D, L, ch in itertools.product((1.3e-3, 1.4e-3, 1.5e-3), (1.0, 1.2, 1.4, 1.6, 1.8, 2.2), (125, 140)):
    for hz in (45, 55):
        for an, air in AIRS.items():
            c = Cycle2(ch, D, L, Vd=7.0, aux_pos="discharge", liq_D=3.26e-3); c.comp.n = hz * 60 / 60.0 * 1.0
            c.comp.n = hz   # 회전/초 = Hz (2극 BLDC 기계 회전수 = 전기 주파수)
            try: s = c.solve(air)
            except Exception as e: out.append(dict(D=D*1e3, L=L, ch=ch, hz=hz, air=an, fail=str(e)[:60])); continue
            out.append(dict(D=D*1e3, L=L, ch=ch, hz=hz, air=an, SH=round(s["SH"], 1), SC=round(s["SC"], 1), Tdis=round(s["T2"], 1),
                            Wel=round(s["Wel"]), dehum=round(s["evap"]["cond_w"] * 3.6e6), res=round(max(map(abs, s["resid"])), 4)))
    print(D, L, ch, round(time.time() - t0), flush=True)
json.dump(out, open("/mnt/project-files/dryer24/hp2/out/cap_7inv/sw125.json", "w"))
