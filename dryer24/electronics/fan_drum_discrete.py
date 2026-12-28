"""송풍기·드럼 인버터: IPM (STGIPQ3H60T) 대 게이트 드라이버 + 600 V MOSFET (DPAK, 방열판 없음). 385 V, 추정이며 측정 아님.
MOSFET 값: Infineon IPD60R1K0PFD7S / 1K5PFD7S 데이터시트 (Rds 25/150 °C 대표, Qrr, Eoss, RthJA 62 최소 동박 / 45 6 cm2 최대).
가정: EMC 때문에 게이트 저항으로 dv/dt 를 5 V/ns 로 늦춤, Qrr 은 대표값 전부 손실, 상대 스위치 출력 용량 충전 손실 = Eoss 의 6배."""
import json, math, os
D = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(D, "chip_calc.py"), encoding="utf-8").read().split("# ---------- 2.")[0]
g = {"__name__": "c", "__file__": __file__}; exec(compile(src, "c", "exec"), g); ipm = g["SM"]["STGIPQ3H60T (IGBT)"]
F = {"IPD60R1K0PFD7S": dict(R25=.84, R150=1.978, Qrr=.08e-6, Eoss=.7e-6), "IPD60R1K5PFD7S": dict(R25=1.23, R150=2.892, Qrr=.06e-6, Eoss=.5e-6)}
VB, fs, out = 385., 16e3, []
def loss(p, I, Tj):
    R = p["R25"] + (p["R150"]-p["R25"])*(Tj-25)/125; c = 3*I*I*R; iav = I*math.sqrt(2)*2/math.pi
    e = VB*iav*(VB/5e9*2+20e-9*2)/2 + VB*p["Qrr"] + 7*p["Eoss"]        # 켬+끔, 상 하나, 주기당
    return c, 3*fs*e
for n, p in F.items():
    for use, I in (("드럼 75 W", .35), ("송풍기 80 W", .40), ("송풍기 120 W", .60), ("기동 1.5 A (잠깐)", 1.5)):
        for Ta in (60, 75):
            for Rth in (45, 62):
                Tj = 100.
                for _ in range(200):
                    c, s = loss(p, I, min(Tj, 200)); Tj = Ta + (c+s)/6*Rth
                out.append(dict(FET=n, 용도=use, Arms=I, 기판주변_C=Ta, RthJA=Rth, 도통_W=round(c, 2), 스위칭_W=round(s, 2), 합_W=round(c+s, 2), IPM_W=round(ipm(I, 16000)["total"], 2), Tj_C=round(Tj)))
cost = {"IPM 2개 (구매 목표가)": 5.6}
for tag, fet, drv, etc in (("공개가의 60 %", .167, .63, .45), ("공개가의 75 %", .209, .79, .5), ("공개가 그대로", .279, 1.05, .5)):   # 공개가: IPD60R1K5PFD7S 1천 개 0.279 (Rochester), 6EDL04I06PT 1만 개 1.05 (Rochester)
    cost[f"MOSFET 12 + 드라이버 2 + 주변·실장·기판 면적 ({tag})"] = round(12*fet+2*drv+etc, 2)
cost["−2.6 달러가 되려면 전부 합쳐"] = 3.0
json.dump(dict(열=out, 원가_추정=cost), open(os.path.join(D, "fan_drum_discrete.json"), "w"), ensure_ascii=False, indent=1)
for r in out: print(r)
print(cost)
