"""10 cc 압축기 25~49 rps (성능 12-26) 전장 영향: 상전류, IPM·PFC 열, 저속. 추정, 측정 아님.
입력 전력 = 성능 hpmodel 값을 회전수에 비례시킴 (토크 일정). Ke 는 선간 실효 V/1,000 rpm. 권선 손실은 무시하지 않고 입력의 90 % 를 전자기 출력으로 봄."""
import json, math, os, sys
D = os.environ.get("EL", os.path.dirname(os.path.abspath(__file__))); src = open(os.path.join(D, "chip_calc.py"), encoding="utf-8").read().split("# ---------- 3.")[0]
g = {"__name__": "c", "__file__": os.path.join(D, "chip_calc.py")}; exec(compile(src, "c", "exec"), g)
R_SINK = 1.0; TCAB = 45; FAN, DRUM = 100, 115
cc = {"7 cc 72": (7, 72), "9 cc 56": (9, 56), "10 cc 55": (10, 55), "10 cc 49": (10, 49), "10 cc 45": (10, 45), "10 cc 25": (10, 25)}
MAXP = 668 / 7 / 72      # Te20/Tc67, 7 cc 72 rps 668 W
rows = []
for n, (v, f) in cc.items():
    P = MAXP * v * f
    for Ke in (30, 45, 55, 60):
        E = Ke * f * 60 / 1000; I = .9 * P / (math.sqrt(3) * E); m = min(1.15, 1.15 * E * 1.1 * math.sqrt(2) / 385)   # 저항·인덕턴스 전압 10 %
        ip = g["igbt"](I, 6000, .95, .055, .95, .047, 425e-6, 10, 300, m=m, dpwm=.55)
        for V in (98, 108, 230):
            bus = P + ip["total"] + FAN + DRUM; q = g["pfc"](V, bus, .180, 5e-6); W = q["sink"] + ip["total"]
            case = TCAB + W * R_SINK; pk = ip["perT"] * math.pi * 1.0     # 25 Hz 접합 맥동 상한: 순간 최대 손실이 계속된다고 봄
            rows.append(dict(안=n + " rps", Ke=Ke, V=V, 압축기_W=round(P), 상전류_Arms=round(I, 2), 버스_W=round(bus), IPM_W=round(ip["total"], 1), 방열_W=round(W, 1), 케이스_C=round(case), Tj_C=round(case + pk * 2.26), 역기전력_피크_V=round(E * math.sqrt(2))))
if __name__ == "__main__":
    for r in rows: print(*r.values())
    print("기동 6 A 2 s", {k: round(x, 1) for k, x in g["igbt"](6, 6000, .95, .055, .95, .047, 425e-6, 10, 300, m=.1).items()})
    SM = g["SM"]["STGIPQ3H60T (IGBT)"]; drum = []
    for name, I in (("7 kg 약 75 W", .35), ("10 kg 연속 0.7 N·m, Kt 0.5", 1.4 ), ("연속, Kt 1.0", .7), ("연속, Kt 1.3", .54), ("기동 1.5 N·m, Kt 0.5", 3.0), ("기동, Kt 1.0", 1.5)):
        for fs in (16000, 8000): drum.append(dict(경우=name, A=I, kHz=fs / 1000, W=round(SM(I, fs)["total"], 2)))
    for r in drum: print(*r.values())
    json.dump(dict(압축기=rows, 드럼=drum), open("comp10cc.json", "w"), ensure_ascii=False, indent=1)
