"""24인치(폭 600 mm) 배기식 전기 의류 건조기 - 사양 계산.

가정: 한국 가정용 220 V 60 Hz, 16 A 콘센트 (연속 사용은 80% = 12.8 A 이하로 잡음).
실행: python3 calc.py  ->  calc.json, fan_system.png
"""
import json, math
import numpy as np

g, rho_air, cp_air = 9.81, 1.16, 1006.0
V_MAINS = 220.0

# ---------------- 외형과 드럼 ----------------
cab = dict(W=600, D=600, H=850)                 # mm, 24" 빌트인 규격 (폭 595~600)
drum_D, drum_L = 540.0, 440.0                   # mm
drum_V = math.pi * (drum_D / 2000) ** 2 * drum_L / 1000 * 1000   # L
load_dry = 4.0                                   # kg, 면 기준 (약 25 L/kg)
X0 = 0.60                                        # 탈수 후 잔류 수분 (kg물/kg건조), 1000 rpm 탈수 기준
water0 = load_dry * X0

# ---------------- 드럼 회전수와 벨트 ----------------
r = drum_D / 2000
w_crit = math.sqrt(g / r)                        # 원심력이 중력과 같아지는 속도
n_crit = w_crit * 60 / (2 * math.pi)
n_motor = 1720.0                                 # 4극 PSC 유도전동기 60 Hz 정격 회전수
d_pulley = 15.0                                  # 모터 풀리 유효 지름 mm (4PJ 폴리V)
belt_t = 2.4                                     # PJ 벨트 피치선 보정 (드럼 쪽)
n_drum = n_motor * d_pulley / (drum_D + belt_t)
crit_ratio = n_drum / n_crit

# 벨트 길이: 드럼 감김 + 모터 풀리 + 아이들러 경로 근사
belt_len = math.pi * (drum_D + belt_t) + 2 * 330 + math.pi * d_pulley * 0.5
# ---------------- 토크와 동력 ----------------
m_wet = load_dry + water0
drum_mass = 7.5                                   # kg (0.6 mm 아연도 강판, CAD 질량과 비교)
T_load = m_wet * g * r * 0.6                      # 젖은 빨래 편심 들어올림 최악 근사
T_fric = 1.5                                      # N·m 롤러/베어링/펠트 실 마찰
T_drum = T_load + T_fric
P_drum = T_drum * n_drum * 2 * math.pi / 60
T_motor_need = T_drum / (n_motor / n_drum) / 0.92 # 벨트 효율 0.92
belt_F = T_drum / r                               # 유효 장력차 N

# ---------------- 송풍기: 팬 곡선 x 시스템 곡선 ----------------
D_imp = 0.150                                     # 임펠러 지름 m (모터 축 반대편 직결, 드럼 아래 공간 제약)
b_imp = 0.060                                     # 임펠러 폭 m
u_tip = math.pi * D_imp * n_motor / 60
dp0 = 0.65 * rho_air * u_tip ** 2                 # 차단압 (전향익 시로코 근사 psi0=0.65)
Qmax = 0.085 * (D_imp / 0.18) ** 3 * (b_imp / 0.05)  # m3/s 개방 유량 (D180x50 시로코 0.085 기준 상사법칙)
def fan(Q): return dp0 * (1 - (Q / Qmax) ** 2)
# 시스템 저항 (Pa @ 0.04 m3/s): 흡입그릴+히터 30, 드럼+앞판 40, 린트필터 60, 덕트 2 m+엘보 3+후드 45
dp_ref, Q_ref = 30 + 40 + 60 + 45, 0.04
K_clean = dp_ref / Q_ref ** 2
K_clogged = (dp_ref + 120) / Q_ref ** 2           # 린트필터 막힘 + 덕트 4 m
def op(K):
    Q = math.sqrt(dp0 / (K + dp0 / Qmax ** 2))
    return Q, K * Q * Q
Q_op, dp_op = op(K_clean)
Q_clog, dp_clog = op(K_clogged)
P_air = Q_op * dp_op
P_fan_shaft = P_air / 0.30

# ---------------- 히터와 전기 ----------------
P_heater = 2200.0
R_heater = V_MAINS ** 2 / P_heater
m_air = Q_op * rho_air
dT_heater = P_heater / (m_air * cp_air)
P_motor_in = 250.0                                 # 1/4 HP PSC 입력 (부하 시)
I_total = (P_heater + P_motor_in) / V_MAINS
T_motor_rated = 186.0 / (n_motor * 2 * math.pi / 60)   # 1/4 HP 정격 토크

# 수분 운반 한계 (배기 45 C 포화 가정) vs 열 한계
w_sat45 = 0.622 * 9.59 / (101.325 - 9.59)
w_in = 0.009
evap_air_limit = m_air * (w_sat45 - w_in) * 3600   # kg/h
evap_heat_limit = P_heater * 0.60 / 2.40e6 * 3600   # kg/h, 열효율 60 %

out = dict(
    cabinet_mm=cab, drum_D_mm=drum_D, drum_L_mm=drum_L, drum_volume_L=round(drum_V, 1),
    load_dry_kg=load_dry, water_start_kg=water0,
    n_crit_rpm=round(n_crit, 1), n_drum_rpm=round(n_drum, 1), crit_ratio=round(crit_ratio, 3),
    belt_len_mm=round(belt_len), belt_spec=f"4PJ{round(belt_len/10)*10}",
    drum_torque_Nm=round(T_drum, 2), drum_power_W=round(P_drum, 1),
    motor_torque_need_Nm=round(T_motor_need, 3), motor_torque_rated_Nm=round(T_motor_rated, 3),
    motor_torque_margin=round(T_motor_rated / T_motor_need, 1), belt_force_diff_N=round(belt_F, 1),
    fan_tip_speed_ms=round(u_tip, 1), fan_shutoff_Pa=round(dp0), Q_op_m3s=round(Q_op, 4),
    Q_op_m3h=round(Q_op * 3600), Q_op_cfm=round(Q_op * 2118.9), dp_op_Pa=round(dp_op),
    Q_clogged_m3h=round(Q_clog * 3600), fan_shaft_W=round(P_fan_shaft, 1),
    heater_W=P_heater, heater_ohm=round(R_heater, 1), heater_dT_K=round(dT_heater, 1),
    current_total_A=round(I_total, 2), current_limit_A=12.8,
    evap_air_limit_kg_h=round(evap_air_limit, 2), evap_heat_limit_kg_h=round(evap_heat_limit, 2),
    motor_shaft_load_W=round(P_drum / 0.92 + P_fan_shaft, 1), motor_rated_W=186,
)
json.dump(out, open("calc.json", "w"), indent=1, ensure_ascii=False)
for k, v in out.items():
    print(f"{k:24s} {v}")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
Q = np.linspace(0, Qmax, 200)
fig, ax = plt.subplots(figsize=(6.4, 4))
ax.plot(Q * 3600, fan(Q), color="#2a6fdb", lw=2, label="Fan (D150 x 60, 1720 rpm)")
ax.plot(Q * 3600, K_clean * Q ** 2, color="#3a9d5d", lw=2, label="System, clean filter")
ax.plot(Q * 3600, K_clogged * Q ** 2, color="#d2691e", lw=2, ls="--", label="System, clogged + 4 m duct")
ax.plot([Q_op * 3600], [dp_op], "o", color="#222")
ax.annotate(f"{Q_op*3600:.0f} m3/h, {dp_op:.0f} Pa", (Q_op * 3600, dp_op), xytext=(8, 8), textcoords="offset points")
ax.set_xlabel("Airflow (m3/h)"); ax.set_ylabel("Static pressure (Pa)")
ax.set_ylim(0, dp0 * 1.1); ax.grid(alpha=.3); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("fan_system.png", dpi=130)
