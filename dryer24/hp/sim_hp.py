"""히트펌프 건조 시뮬레이션 (닫힌 순환).  python3 sim_hp.py -> sim_hp.json, sim_hp.png
제어 (펌웨어와 같은 규칙):
  - 압축기: 켜고 3 분 지나야 끄고, 끄면 3 분 지나야 다시 켬 (압력 균형)
  - 응축온도(응축기 출구 배관 NTC) >= 66 C: 보조 냉각팬 ON, <= 62 C OFF
  - 토출 온도 >= 105 C 또는 응축압력 >= 26 bar(abs) (압력 스위치 하드와이어): 압축기 정지
  - 드럼 입구 공기 > 70 C 면 압축기 정지 (옷감 보호; 양산품 최고 65~70 C 수준)
  - 종료: 수분 전극이 목표(면 표준 0 %, 다림질 12 %) 60 초 연속 -> 쿨다운 3 분
  - 물통 만수 플로트 -> 일시정지
"""
import json, math, numpy as np
from hpmodel import *

def run(load=7.0, X0=0.60, Xend=0.0, regain=0.07, Vd=9.5, ma=0.09, T_amb=22.0, RH_amb=0.55, f_leak=0.05,
        lint_clog=0.0, aux_ok=True, name="nominal", dt=2.0, tmax=300 * 60, rpm=2900):
    cyc = Cycle(Vd_cc=Vd, rpm=rpm)
    # 정격 하중/수분율은 표준 상태(20 C, 65 %) 기준 -> 절건 기준으로 바꿈 (면 수분 회복률 약 7 %)
    load_c = load; load = load_c / (1 + regain)
    X0 = X0 * (1 + regain) + regain; Xend = Xend * (1 + regain) + regain
    ma_eff = ma * (1 - 0.45 * lint_clog)         # 막힘 -> 풍량 감소
    BF = 0.18 + 0.15 * lint_clog                  # 증발기 먼지 -> 바이패스 증가
    w_amb = RH_amb * w_sat(T_amb)
    C_m = 9 * 500 + 6 * 900 + 4 * 400             # 드럼 강판 + 덕트/베이스 + 열교환기 구리·알루미늄
    UA = 6.0                                       # W/K 캐비닛 손실
    T, X = T_amb, X0                               # 빨래/드럼 온도, 수분비
    Ta = T_amb                                     # 공기 쪽 열용량을 대표하는 드럼 입구 온도
    T1, w1 = T_amb, w_amb
    comp, comp_t, aux = True, 0.0, False
    guess = (15.0, 35.0)
    E = 0.0; water = 0.0; t = 0.0; log = []; dry_cnt = 0; phase = "dry"; t_cool = 0
    Tmax_in = 0; Tcl_max = 0; Tc_max = 0; Tdis_max = 0; t_below30 = None; overdry = 0.0
    while True:
        P_motor = 245.0                            # 드럼 모터 약 130 W + BLDC 송풍기 약 115 W (팬 열 60 W 는 공기로)
        if comp and phase == "dry":
            s = balance(cyc, T1, w1, ma_eff, aux and aux_ok, guess=guess, BF=BF)
            guess = (s["Te"], s["Tc"])
            T3, w2, mcond, Pel = s["T3"], s["w2"], s["mcond"], s["W"]
        else:
            s = None
            T3, w2, mcond, Pel = T1, w1, 0.0, 0.0
        T3 += 60.0 / (ma_eff * cp_a)
        # 누설: 실내 공기와 섞임
        Tin = (1 - f_leak) * T3 + f_leak * T_amb
        win = (1 - f_leak) * w2 + f_leak * w_amb
        Ta += (Tin - Ta) * dt / 40.0               # 덕트·코일 열지연
        # 드럼 교환
        eps = 0.78
        T1n = Ta - eps * (Ta - T)
        ws = w_sat(T) * a_w(X)
        w1n = min(win + eps * max(ws - win, 0.0), w_sat(T1n))
        m_ev = ma_eff * (w1n - win) if X > 0 else 0.0
        Q_in = ma_eff * (cp_a + win * cp_v) * (Ta - T1n)
        C = load * 1340 + load * X * cp_w + C_m
        T += (Q_in - m_ev * hfg - UA * (T - T_amb)) / C * dt
        X = max(X - m_ev / load * dt, 0.0)
        T1, w1 = T1n, w1n
        water += mcond * dt
        E += (Pel + P_motor + (25 if aux else 0)) * dt
        Tmax_in = max(Tmax_in, Ta); Tcl_max = max(Tcl_max, T)
        if s:
            Tc_max = max(Tc_max, s["Tc"]); Tdis_max = max(Tdis_max, s["Tdis"])
            if s["Tc"] >= 66: aux = True
            elif s["Tc"] <= 62: aux = False
        if t_below30 is None and X < 0.30: t_below30 = t
        if X <= 0.0005: overdry += dt
        # 압축기 보호/옷감 보호
        comp_t += dt
        if phase == "dry":
            trip = s and (s["Tdis"] >= 105 or s["Pc"] >= 26 or Ta >= 70)
            if comp and trip and comp_t >= 180: comp, comp_t = False, 0
            elif not comp and comp_t >= 180 and Ta < 62: comp, comp_t = True, 0
            dry_cnt = dry_cnt + dt if X <= Xend + 0.005 else 0
            if dry_cnt >= 60 or t >= tmax: phase, t_cool = "cool", t
        elif t - t_cool >= 180:
            break
        if int(t) % 20 == 0:
            log.append((t / 60, Ta, T1, T, X, s["Te"] if s else np.nan, s["Tc"] if s else np.nan,
                        Pel, m_ev * 3600, mcond * 3600, 1.0 if aux else 0.0))
        t += dt
    a = np.array(log)
    wr = load * (X0 - X)
    return dict(name=name, load_kg=load_c, time_min=round(t / 60, 1), energy_kWh=round(E / 3.6e6, 3),
                kWh_per_kg_load=round(E / 3.6e6 / load_c, 3), water_removed_kg=round(wr, 2),
                condensate_kg=round(water, 2), condensation_eff_pct=round(100 * water / max(wr, 1e-6), 1),
                SMER_kg_per_kWh=round(wr / (E / 3.6e6), 2), max_drum_inlet_C=round(Tmax_in, 1),
                max_cloth_C=round(Tcl_max, 1), max_Tcond_C=round(Tc_max, 1), max_Tdis_C=round(Tdis_max, 1),
                min_below_30pct_moisture=round((t_cool - (t_below30 or t_cool)) / 60, 1),
                end_moist_cond_pct=round(100 * (X - regain) / (1 + regain), 1)), a

if __name__ == "__main__":
    import sys
    cases = [dict(name="면 표준 7 kg (EU eco 조건, 60%->0%)"),
             dict(name="면 반부하 3.5 kg", load=3.5),
             dict(name="다림질 건조 7 kg (12% 종료)", Xend=0.12),
             dict(name="린트 막힘 50%", lint_clog=0.5),
             dict(name="공기 누설 30% (UMD 실측 범위)", f_leak=0.30), dict(name="부분 부하 + 다림질 3.5 kg", load=3.5, Xend=0.12),
             dict(name="보조 냉각팬 고장", aux_ok=False),
             dict(name="더운 방 32 C", T_amb=32.0),
             dict(name="추운 베란다 5 C", T_amb=5.0, RH_amb=0.8)]
    out = []; tr = {}
    for c in cases:
        r, a = run(**c); out.append(r); tr[c["name"]] = a; print(r, flush=True)
    json.dump(out, open("sim_hp.json", "w"), indent=1, ensure_ascii=False)
    np.save("trace_nominal.npy", tr[cases[0]["name"]])
