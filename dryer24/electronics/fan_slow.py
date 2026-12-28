"""230 V 급에서 방열판 팬 감속 때 IPM 케이스 온도. QA 12-24 값(41 W, 45 °C, 3 CFM: 스카이빙 86 °C, 압출 20x1.5 90 °C; 핀만 2/3 CFM 0.85/0.68 K/W)에서 역산한 추정."""
import math, json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(D, "chip_calc.py"), encoding="utf-8").read().split("# ---------- 3.")[0]
g = {"__name__": "c", "__file__": __file__}; exec(compile(src, "c", "exec"), g)
n = math.log(.85/.68)/math.log(3/2); VB = 385.
def heat(V, P, f):
    m = 1.15*f/120; I = P/(3*m*VB/2/math.sqrt(2)*.95)
    inv = g["igbt"](I, 6000, .95, .055, .95, .047, 425e-6, 10, 300, m=m, dpwm=.55)["total"]
    return inv + g["pfc"](V, P+inv+155.5, *g["M"]["IPW60R099P7"])["sink"]
out = []
for V in (230, 198):
    for nm, P, f in (("에코 45 Hz", 350, 45), ("데우기 55 Hz", 505, 55)):
        W = heat(V, P, f)
        for tag, T3 in (("스카이빙", 86), ("압출 20x1.5", 90)):
            fixed = (T3-45)/41 - .68
            for q in (3, 2, 1.5, 1):
                R = fixed + .68*(3/q)**n
                out.append(dict(V=V, 상태=nm, 방열판=tag, CFM=q, 열_W=round(W, 1), 케이스_45C=round(45+W*R), 케이스_60C=round(60+W*R)))
json.dump(out, open(os.path.join(D, "fan_slow.json"), "w"), ensure_ascii=False, indent=1)
for r in out: print(r)
