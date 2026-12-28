# 충전량이 줄 때 지금 센서로 보이는 값 (sim2 사이클, 정상 상태 한 점씩). 전장 12-27. 모형이며 측정 아님
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, f, Ta, rh, ma, Tamb, hz, foul = c
    sys.path.insert(0, HP10); os.chdir(HP10); import sim2
    d = sim2.DESIGN; cy = sim2.Cycle2(d["charge_g"] * f, d["cap_D"], d["cap_L"], 7.0); cy.comp.inverter = True; cy.comp.em0 = 0.93; cy.comp.n = hz
    try:
        for _ in range(4): s = cy.solve((Ta, rh * sim2.w_sat(Ta), ma, Tamb, False, foul, foul, 230.0))
    except Exception as e: return dict(name=nm, f=f, err=repr(e)[:80])
    return dict(name=nm, f=f, g=round(d["charge_g"] * f, 1), Te=round(s["Te"], 1), Tc=round(s["Tc"], 1), Tdis=round(s["T2"], 1), SH=round(s["SH"], 1), SC=round(s["SC"], 1), W=round(s["Wel"]), Qe=round(s["Qe"]), res=round(max(map(abs, s["resid"])), 3))
C = [("기준 45 Hz", f, 42, .85, .085, 23, 45, 1.) for f in (1.0, .95, .9, .85, .8, .7, .6, .5)]
for f in (1.0, .8):
    C += [("28 Hz", f, 42, .85, .085, 23, 28.2, 1.), ("찬 방 10 C", f, 36, .85, .085, 10, 45, 1.), ("더운 방 35 C", f, 48, .85, .085, 35, 32.6, 1.), ("풍량 -25 %", f, 42, .85, .064, 23, 45, 1.), ("막힘 (열전달 -30 %)", f, 42, .85, .085, 23, 45, .7), ("건조 끝 (마른 공기)", f, 50, .35, .085, 23, 45, 1.)]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, C))
    json.dump(R, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for r in R: print(r, flush=True)
