"""M2 드럼·구동, M5 물 관리, M6 도어, M7 전장 성능 검토 (손계산, 근거 값은 주석).
실행: python3 perf_mech.py -> out/perf_mech.json
"""
import math, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *

g = 9.81
R = {}

# ------------------------------------------------------------------ M2 드럼 질량·토크
rho_s = 7700
m_shell = math.pi * 0.540 * 0.460 * 0.6e-3 * rho_s
m_head = math.pi * 0.2694 ** 2 * 1.5e-3 * rho_s * 0.93
m_ring = 1.0; m_spider = math.pi * (0.11 ** 2 - 0.012 ** 2) * 3e-3 * 7850 + 0.15
m_lift = 0.35; m_hub = 0.55
m_drum = m_shell + m_head + m_ring + m_spider + m_lift + m_hub
m_wet = 7.0 * 1.6                                   # 7 kg 건조 기준, 수분 60 %
R_dr = 0.270
n_drum_target = 48.0
r_drum_p, r_mot_p = R_DR + 2.4 / 2 + 0.15, 7.5 + 2.4 / 2 + 0.15
ratio = r_drum_p / r_mot_p
n_motor = 1420.0                                    # 4극 50 Hz 유도 전동기 부하 시
n_drum = n_motor / ratio
# 운전 토크: 빨래 들어올림 (평균 편심 0.4 R), 펠트 실 2개 (각 0.9 N·m, 펠트 압착 1 kPa 기준), 롤러·베어링
T_lift = m_wet * g * R_dr * 0.40
T_seal = 2 * 0.9
T_roll = (m_drum + m_wet) * g * 0.6 * 0.004 * R_dr / 0.020 * 0.1
T_run = T_lift + T_seal + T_roll
# 기동: 젖은 빨래가 한쪽에 뭉친 최악 (편심 0.75 R) + 정지 마찰 1.5배
T_start = m_wet * g * R_dr * 0.75 + 1.5 * (T_seal + T_roll)
eta_belt = 0.95
Tm_run = T_run / ratio / eta_belt
Tm_start = T_start / ratio / eta_belt
P_drum = T_run * n_drum * 2 * math.pi / 60
motor_rated_W = 100.0
Tm_rated = motor_rated_W / (n_motor * 2 * math.pi / 60)
R["M2_drive"] = dict(drum_mass_kg=round(m_drum, 1), wet_laundry_kg=m_wet, belt_ratio=round(ratio, 2), drum_rpm=round(n_drum, 1),
                     torque_drum_run_Nm=round(T_run, 1), torque_drum_start_Nm=round(T_start, 1),
                     motor_torque_run_Nm=round(Tm_run, 2), motor_torque_start_Nm=round(Tm_start, 2),
                     motor_rated_torque_Nm_100W=round(Tm_rated, 2), drum_shaft_power_W=round(P_drum, 0),
                     start_margin_100W_PSC=round(0.9 * Tm_rated / Tm_start, 2),
                     verdict="100 W 콘덴서 기동(PSC) 모터는 기동 토크(정격의 약 0.9배)가 최악 기동 토크보다 작음 -> 150 W (기동 토크 1.5 N·m 이상) 또는 BLDC 로 바꿈")
# 벨트
Fe_run = T_run / (r_drum_p / 1000); Fe_start = T_start / (r_drum_p / 1000)
wrap_motor = math.radians(170); mu_v = 0.8               # 폴리V 유효 마찰 (쐐기 효과 포함)
T_slack = 100.0                                          # 아이들러 스프링 설정
cap = T_slack * (math.exp(mu_v * wrap_motor) - 1)
v_belt = math.pi * 2 * r_mot_p / 1000 * n_motor / 60
R["M2_belt"] = dict(effective_pull_run_N=round(Fe_run), effective_pull_start_N=round(Fe_start), slack_tension_N=T_slack,
                    capstan_capacity_N=round(cap), slip_margin_start=round(cap / Fe_start, 1), belt_speed_ms=round(v_belt, 2),
                    motor_pulley_pitch_mm=round(2 * r_mot_p, 1),
                    note="4PJ 최소 권장 풀리 지름 (약 20 mm) 보다 작음: 굽힘 피로로 벨트 수명이 짧아질 수 있어 시험 필요 (건조기 업계 통상 모터축 직접 홈)")
# 베어링 L10
def L10h(C, P, n):
    return (C / P) ** 3 * 1e6 / (60 * n)
life_req_h = 10 * 160 * 2.4                              # 10년, 연 160회 (EU 기준), 회당 2.4 h
P_rear = 197 * 1.3                                       # 서버 해석 반력 x 충격 계수
P_roll = 158 * 1.3
n_roll = n_drum * R_dr / 0.020
R["M2_bearings"] = dict(required_h=life_req_h,
                        rear_6204=dict(C_N=12700, P_N=round(P_rear), rpm=round(n_drum, 1), L10_h=f"{L10h(12700, P_rear, n_drum):.2e}"),
                        roller_608=dict(C_N=3450, P_N=round(P_roll), rpm=round(n_roll), L10_h=f"{L10h(3450, P_roll, n_roll):.2e}"),
                        idler_6001=dict(C_N=5070, P_N=round(2 * T_slack * 0.95), rpm=round(v_belt / 0.025 * 60 / (2 * math.pi)),
                                        L10_h=f"{L10h(5070, 2 * T_slack * 0.95, v_belt / 0.025 * 60 / (2 * math.pi)):.2e}"),
                        verdict="모두 요구 수명의 10배 이상 (윤활 그리스 온도 한계 70 C 이하 조건)")
cyc_life = 10 * 160
rev_per_cycle = 2.4 * 3600 / (240 + 30 + 3 * 2)
R["M2_relay"] = dict(reversals_per_cycle=round(rev_per_cycle), lifetime_ops=round(rev_per_cycle * cyc_life * 2),
                     verdict="정역 전환 릴레이 동작 약 10만 회 -> 일반 릴레이 전기 수명(10만 회) 경계. 30만 회 등급 또는 트라이액 구동")

# ------------------------------------------------------------------ M5 물 관리
cond_kg = 3.64
tank_gross = 5.37
float_L = 4.5
head_m = (838 - 30) / 1000
d_hose = 0.005; L_hose = 1.30
def hose_loss(Q_lpm):
    v = Q_lpm / 60000 / (math.pi * d_hose ** 2 / 4)
    Re = 1000 * v * d_hose / 0.6e-3
    f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25
    return f * L_hose / d_hose * v * v / (2 * g) + 1.5 * v * v / (2 * g)
# 펌프 곡선 (15 W 응축수 펌프 대표): H = 1.25 - 0.18 Q^2 (Q l/min)
q = 0.1
for _ in range(60):
    H = 1.25 - 0.18 * q * q
    if H > head_m + hose_loss(q):
        q += 0.02
    else:
        break
R["M5_water"] = dict(condensate_per_cycle_kg=cond_kg, tank_gross_L=tank_gross, float_trip_L=float_L,
                     tank_margin=round(float_L / cond_kg, 2), static_head_m=round(head_m, 2), pump_flow_lpm=round(q, 2),
                     peak_condensate_lpm=0.05, sump_volume_mL=round((SUMP[1] - SUMP[0] - 2.5) * (SUMP[3] - SUMP[2] - 5) * (79 - 24) / 1000),
                     verdict="7 kg 1회분은 물통에 들어감 (여유 1.24배). 9 kg 과부하는 물통 가득 정지 (HIL 확인됨). 펌프 유량은 응축수 최대 속도의 10배 이상")

# ------------------------------------------------------------------ M6 경첩 (손계산, FEA 는 fea_hinge.py)
m_door = 1.6; m_child = 15.0
x_door_c, x_edge = CX - HX, (CX + 210) - HX
M = (m_door * g * x_door_c + m_child * g * x_edge) / 1000          # N·m
span = (HINGE_Z[1] - HINGE_Z[0]) / 1000
F_couple = M / span
V_each = (m_door + m_child) * g / 2
pin_tau = math.hypot(F_couple, V_each) / (math.pi * 4 ** 2)
arm_W = 2.5 * 19 ** 2 / 6
arm_M = V_each * (140 - HX) / 1000 * 1000                           # N·mm
R["M6_hinge_hand"] = dict(door_kg=m_door, load_kg=m_child, moment_Nm=round(M, 1), hinge_span_mm=span * 1000,
                          couple_force_N=round(F_couple), vertical_each_N=round(V_each), pin_shear_MPa=round(pin_tau, 1),
                          arm_bending_MPa=round(arm_M / arm_W, 1), arm_axial_MPa=round(F_couple / (2.5 * 19), 1))
# ------------------------------------------------------------------ M7 전장
loads = {"압축기 (응축 65 C)": 680, "송풍기 BLDC (300 m³/h, 605 Pa)": 115, "드럼 모터 150 W 입력": 190, "보조 팬": 2,
         "응축수 펌프 (간헐)": 15, "제어·표시": 6}
P = sum(loads.values()); I = P / 220 / 0.92
R["M7_power"] = dict(loads_W=loads, total_W=P, current_A=round(I, 2), compressor_LRA_A=16.0,
                     cord="3x1.5 mm² (16 A)", emi_filter_A=10, standby_target_W=0.5,
                     ebox_heat_W=8, ebox_dT_K=round(8 / (6 * 2 * (0.116 * 0.2 + 0.116 * 0.13 + 0.2 * 0.13)), 1),
                     verdict="정격 전류 약 5 A, 10 A 필터·16 A 플러그로 여유. 압축기 기동 전류 16 A 는 0.3 s 이하")
json.dump(R, open(os.path.join(OUT, "perf_mech.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(R, indent=1, ensure_ascii=False))
