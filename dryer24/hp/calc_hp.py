"""설계점 계산: 냉매 사이클, 열교환기 크기, 냉매 충전량, 송풍 압력손실.  -> calc_hp.json, ph_cycle.png"""
import json, math
import numpy as np
import CoolProp.CoolProp as CP
from hpmodel import Cycle, balance, w_sat, cp_a
K = 273.15; R = "R290"
cyc = Cycle(Vd_cc=9.5)
ma = 0.09
# 정속 구간 대표 상태: 시뮬레이션(sim_hp.py) 40~100 분 구간의 증발·응축 온도 중앙값
tr = np.load("trace_nominal.npy"); sel = (tr[:, 0] > 40) & (tr[:, 0] < 100) & (tr[:, 7] > 0)
Te0, Tc0 = float(np.median(tr[sel, 5])), float(np.median(tr[sel, 6]))
s = cyc.state(Te0, Tc0); s.update(Te=Te0, Tc=Tc0)
out = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in s.items()}
out["COP_heating"] = s["Qc"] / s["W"]
out["air_m3h"] = ma / 1.08 * 3600
# 열교환기: 앞면 풍속 <= 2.0 m/s (젖은 코일 물방울 비산 한계 약 2.5 m/s)
face = ma / 1.08 / 2.0
H = 0.150; Wd = face / H
out["coil_face_mm"] = [round(Wd * 1000), 150]
tube_id, pitch = 6.3e-3, 21e-3   # 7 mm 동관, 단 간격 21 mm, 열 간격 18.2 mm
n_per_row = int(H / pitch)
def coil(rows, fpi):
    L = rows * n_per_row * Wd
    return dict(rows=rows, fin_pitch_mm=round(25.4 / fpi, 2), tubes_per_row=n_per_row, tube_len_m=round(L, 2),
                depth_mm=round(rows * 18.2 + 4, 1), int_vol_cm3=round(L * math.pi / 4 * tube_id ** 2 * 1e6, 1))
evap = coil(3, 10)   # 린트 때문에 핀 간격 넓게 (2.5 mm)
cond = coil(4, 14)
out["evaporator"], out["condenser"] = evap, cond
# 충전량 추정
rl_e = CP.PropsSI("D", "T", s["Te"] + K, "Q", 0, R); rv_e = CP.PropsSI("D", "T", s["Te"] + K, "Q", 1, R)
rl_c = CP.PropsSI("D", "T", s["Tc"] + K, "Q", 0, R); rv_c = CP.PropsSI("D", "T", s["Tc"] + K, "Q", 1, R)
alpha_e, liq_c = 0.80, 0.35   # 증발기 평균 기공률, 응축기 액체 비율 (과냉 구간 포함)
m_e = evap["int_vol_cm3"] * 1e-6 * (alpha_e * rv_e + (1 - alpha_e) * rl_e)
m_c = cond["int_vol_cm3"] * 1e-6 * (liq_c * rl_c + (1 - liq_c) * rv_c)
m_lines = 1.5 * math.pi / 4 * 0.0048 ** 2 * rv_c + 1.2 * math.pi / 4 * 0.0066 ** 2 * rv_e + 0.9 * math.pi / 4 * 0.0012 ** 2 * rl_c
m_shell = 0.55e-3 * rv_c          # 압축기 셸 안 가스 (0.55 L)
m_oil = 0.17 * 0.150 * 0.82       # 오일 150 mL 에 약 17 wt% 용해
tot = m_e + m_c + m_lines + m_shell + m_oil
out["charge_g"] = {"evaporator": round(m_e * 1e3, 1), "condenser": round(m_c * 1e3, 1), "lines": round(m_lines * 1e3, 1),
                   "compressor_gas": round(m_shell * 1e3, 1), "dissolved_in_oil": round(m_oil * 1e3, 1),
                   "total": round(tot * 1e3, 1), "design_charge": 130, "limit_note": "가정용 A3 냉매 일반 상한 150 g (UL 자료), IEC 60335-2-11 부속서 AA 원문 확인 필요"}
# 공기 압력손실 (풍량 Q 에서 추정값, Pa)
Q = out["air_m3h"]
dp = {"door_filter(mesh 0.3mm)": 45, "drum+door bowl": 70, "front channel": 35, "plinth filter(sponge)": 60,
      "evaporator 3row wet": 55, "condenser 4row": 60, "fan inlet": 20, "rear duct+plenum": 55, "drum rear head holes": 40}
out["pressure_drop_Pa"] = dp; out["dp_total_Pa"] = sum(dp.values())
D2, n = 0.170, 3300
u2 = math.pi * D2 * n / 60
out["fan"] = {"type": "전곡형(시로코) Ø170 x 54, BLDC 3300 rpm", "tip_speed_ms": round(u2, 1),
              "psi_needed": round(out["dp_total_Pa"] / (0.5 * 1.08 * u2 ** 2), 2),
              "shaft_W": round(Q / 3600 * out["dp_total_Pa"] / 0.45, 1), "note": "전곡형 압력계수 1.0~1.3 이라 여유 있음"}
# 드럼
Dd, Ld = 0.540, 0.460
out["drum"] = {"D_mm": 540, "L_mm": 460, "vol_L": round(math.pi / 4 * Dd ** 2 * Ld * 1000, 1), "rated_kg": 7,
               "L_per_kg": round(math.pi / 4 * Dd ** 2 * Ld * 1000 / 7, 1), "rpm": 48, "crit_rpm": round(42.3 / math.sqrt(Dd), 1)}
json.dump(out, open("calc_hp.json", "w"), indent=1, ensure_ascii=False, default=float)
for k in ("Te", "Tc", "Pe", "Pc", "PR", "Tdis", "m", "Qe", "Qc", "W", "COP_heating", "air_m3h"):
    print(k, round(out[k], 4))
print(out["coil_face_mm"], evap, cond, out["charge_g"], out["dp_total_Pa"], out["fan"], out["drum"], sep="\n")
# P-h 선도
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Ts = np.linspace(-20, 95, 200)
hl = [CP.PropsSI("H", "T", t + K, "Q", 0, R) / 1e3 for t in Ts]; hv = [CP.PropsSI("H", "T", t + K, "Q", 1, R) / 1e3 for t in Ts]
P = [CP.PropsSI("P", "T", t + K, "Q", 0, R) / 1e5 for t in Ts]
Pe, Pc = s["Pe"] * 1e5, s["Pc"] * 1e5
h1 = CP.PropsSI("H", "T", s["Te"] + 5 + K, "P", Pe, R) / 1e3
sw = CP.PropsSI("S", "T", s["Te"] + 5 + K, "P", Pe, R)
h2 = h1 + (CP.PropsSI("H", "P", Pc, "S", sw, R) / 1e3 - h1) / 0.62
h3 = CP.PropsSI("H", "T", s["Tc"] - 4 + K, "P", Pc, R) / 1e3
fig, ax = plt.subplots(figsize=(7, 4.6))
ax.plot(hl, P, "k", lw=1); ax.plot(hv, P, "k", lw=1)
ax.plot([h1, h2, h3, h3, h1], [Pe / 1e5, Pc / 1e5, Pc / 1e5, Pe / 1e5, Pe / 1e5], "-o", color="#2a6fdb")
ax.set_yscale("log"); ax.set_xlabel("h (kJ/kg)"); ax.set_ylabel("P (bar abs)")
ax.set_title(f"R290 cycle: Te {s['Te']:.1f} C, Tc {s['Tc']:.1f} C, COPh {out['COP_heating']:.2f}")
ax.grid(alpha=.3, which="both"); fig.tight_layout(); fig.savefig("ph_cycle.png", dpi=120)
