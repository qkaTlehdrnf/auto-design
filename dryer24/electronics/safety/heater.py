"""예비 히터 300 W: 120 V 15 A 회로와 전원부 한도 (전장 12-26). 추정 계산이며 측정 아님.
A = 교류 쪽 PTC (PFC 를 거치지 않음), B = 385 V 버스 쪽. 압축기·송풍·드럼 버스 최악 745 W (7 cc, 56.3 Hz), 제어 등 15 W 는 버스에 포함하지 않아 따로 더함.
PTC 는 전압이 낮아져도 300 W 를 유지한다고 봄 (전류에 나쁜 쪽). 방열 1.0 K/W, 케이스 한도 95 °C (감속 시작), 캐비닛 45 °C."""
import json, os
E = "/mnt/project-files/dryer24/electronics"
src = open(os.path.join(E, "chip_calc.py"), encoding="utf-8").read().split("# ---------- 3.")[0]
g = {"__name__": "c", "__file__": E+"/chip_calc.py"}; exec(compile(src, "c", "exec"), g)
def pt(V, bus, heat_ac):
    q = g["pfc"](V, bus+15, .180, 5e-6); ip = g["IPM"]["STGIB10CH60TS-L (IGBT)"](2.7, 6000, .55); W = q["sink"]+ip["total"]
    return dict(V=V, 버스_W=bus, 콘센트_A=round(q["I_rms"]+heat_ac/V, 1), 케이스_C=round(45+W))
R = {"히터 없음": [pt(V, 745, 0) for V in (98, 108, 120)], "A 교류 쪽": [pt(V, 745, 300) for V in (98, 108, 120)],
     "B 버스 쪽": [pt(V, 1045, 0) for V in (98, 108, 120)], "B 압축기 줄임 (버스 850/950)": [pt(98, 850, 0), pt(108, 950, 0), pt(120, 950, 0)],
     "A 히터 먼저 켬 (찬 PTC 3배, 압축기 정지, 송풍·드럼 200 W)": [pt(V, 200, 900) for V in (98, 108, 120)]}
for k, v in R.items():
    for r in v: r["판정"] = "합격" if r["콘센트_A"] <= 12 and r["케이스_C"] <= 95 else "불합격"; print(k, *r.values())
json.dump(R, open("heater.json", "w"), ensure_ascii=False, indent=1)
