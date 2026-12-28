"""10 kg 용 버스 전력에서 PFC·방열 여유 (성능 부서 12-26 예비값: 보통 최대 820~920, 설계 기준 950 W). 추정. 방열 1.0 K/W = QA 12-24 스카이빙 3 CFM (41 W 에서 86 °C) 역산."""
import json, os, math
D = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(D, "chip_calc.py"), encoding="utf-8").read().split("# ---------- 3.")[0]
g = {"__name__": "c", "__file__": __file__}; exec(compile(src, "c", "exec"), g)
F = {"99 mΩ (지금)": (.180, 5e-6), "60 mΩ (P7 급)": (.110, 8e-6)}   # 150 °C 저항 어림, Eoss 어림
rows = []
for V in (98, 104, 108, 115, 198):
    for P in (850, 950, 1080):
        for n, (R, E) in F.items():
            q = g["pfc"](V, P, R, E); l = q["loss"]; Ic = .6 + 2.2*(P-215-25)/700
            ip = g["IPM"]["STGIB10CH60TS-L (IGBT)"](Ic, 6000, .55); W = q["sink"]+ip["total"]
            rows.append(dict(V=V, 버스_W=P, FET=n, 입력_A=q["I_rms"], 피크_A=round(q["I_pk"]+1.5, 1), 방열_W=round(W, 1), IPM_케이스=round(45+W), FET_Tj=round(45+.95*W+(l["mosfet_cond"]+l["mosfet_sw"])*2.0), 케이스_90까지_필요_K_W=round(45/W, 2)))
dip = {f"{C} uF": {P: round(math.sqrt(max(0, 375**2-2*P*.01/(C*.8e-6)))) for P in (750, 850, 950)} for C in (330, 390, 470)}
lim = {f"{r} mΩ": round(.259/r*1000, 1) for r in (15, 12, 10)}
json.dump(dict(표=rows, 순간정전_10ms_버스최저_V=dip, 전류제한_최소_A=lim), open(os.path.join(D, "size_10kg.json"), "w"), ensure_ascii=False, indent=1)
for r in rows: print(*r.values())
print(dip, lim)
