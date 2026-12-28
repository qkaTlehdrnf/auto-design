"""건조 과정 시뮬레이션 (집중 질량 모델) + 제어 로직 + 안전 장치 확인.

상태: 빨래+드럼 온도 T, 수분비 X, 히터 출구 공기 온도 Th(히터 열지연).
공기: 드럼 안을 한 번 지나가며 열/물질 교환 효과도 eps 로 빨래 쪽에 다가감.
제어 (컨트롤러 펌웨어와 같은 규칙):
  - 배기 온도 >= 62 C 이면 히터 OFF, <= 55 C 이면 ON  (사이클링)
  - 수분 센서(전극봉) 가 '건조'를 60 초 연속 읽거나 (X < 0.04 로 모사),
    배기 사이클링이 3 회 이상 나오면 -> 쿨다운 5 분 (히터 OFF, 모터 ON) 후 종료
  - 히터 출구 NTC >= 110 C 이면 히터 OFF (90 C 복귀), 횟수를 세어 '배기 막힘' 경고
  - 최대 150 분 타임아웃
하드와이어 안전 장치 (컨트롤러와 무관):
  - 히터 출구 하이리밋 서모스탯 120 C 개방 / 95 C 복귀
  - 온도 퓨즈 152 C (영구 개방)
실행: python3 sim_dry.py  ->  sim_results.json, sim_dry.png
"""
import json, math
import numpy as np

cp_a, cp_v, cp_w, hfg = 1006.0, 1860.0, 4186.0, 2.40e6
P_atm = 101325.0

def psat(Tc):  # Pa, Magnus
    return 610.94 * math.exp(17.625 * Tc / (Tc + 243.04))

def w_sat(Tc):
    p = min(psat(Tc), 0.95 * P_atm)
    return 0.622 * p / (P_atm - p)

def a_w(X):  # 면 섬유 흡습 등온선 근사 (X=0.08 -> 약 0.8)
    return 1.0 - math.exp(-(max(X, 0) / 0.05) ** 1.3)

def run(Q_m3h=110, load_dry=4.0, X0=0.60, P_heater=2200.0, T_amb=22.0, RH=0.5,
        eps=0.80, dt=1.0, name="nominal", ctrl_ok=True, hl_ok=True):
    m_a = Q_m3h / 3600 * 1.16
    w_in = 0.622 * RH * psat(T_amb) / (P_atm - RH * psat(T_amb))
    C_drum = 7.5 * 500 + 3.0 * 900            # 드럼 강판 + 앞/뒤판·덕트 일부
    UA = 4.0                                   # W/K 캐비닛 외부 손실
    tau_h = 25.0                               # s 히터 코일/박스 열지연
    T, X, Th = T_amb, X0, T_amb
    heater_cmd, hl_closed, fuse_ok = True, True, True
    cycles, dry_cnt, phase, t_cool = 0, 0, "dry", 0.0
    E, t, log = 0.0, 0.0, []
    hl_trips = 0
    ctrl_hot, vent_warn = False, 0
    while True:
        heat_on = heater_cmd and not ctrl_hot and hl_closed and fuse_ok and phase == "dry"
        T_target = T_amb + (P_heater / (m_a * cp_a) if heat_on else 0.0)
        Th += (T_target - Th) * dt / tau_h
        # 하이리밋(히터 출구) / 온도 퓨즈
        if hl_ok and hl_closed and Th >= 120.0:
            hl_closed, hl_trips = False, hl_trips + 1
        elif not hl_closed and Th <= 95.0:
            hl_closed = True
        if Th >= 152.0:
            fuse_ok = False
        # 드럼 안 교환
        T_out = Th - eps * (Th - T)
        w_s = w_sat(T) * a_w(X)
        w_out = w_in + eps * max(w_s - w_in, 0.0)
        # 공기가 담을 수 있는 최대 (배기 온도 포화) 넘지 않게
        w_out = min(w_out, w_sat(T_out))
        m_ev = m_a * (w_out - w_in) if X > 0 else 0.0
        Q_in = m_a * (cp_a + w_in * cp_v) * (Th - T_out)
        C = load_dry * 1340 + load_dry * X * cp_w + C_drum
        T += (Q_in - m_ev * hfg - UA * (T - T_amb)) / C * dt
        X = max(X - m_ev / load_dry * dt, 0.0)
        E += ((P_heater if heat_on else 0) + 250.0) * dt
        # 컨트롤러
        if phase == "dry":
            # 히터 출구 NTC 보호 (하이리밋보다 먼저 동작) -> 배기 막힘 경고
            if ctrl_ok and Th >= 110.0 and not ctrl_hot:
                ctrl_hot, vent_warn = True, vent_warn + 1
            elif ctrl_hot and Th <= 90.0:
                ctrl_hot = False
            if heater_cmd and T_out >= 62.0:
                heater_cmd, cycles = False, cycles + 1
            elif not heater_cmd and T_out <= 55.0:
                heater_cmd = True
            dry_cnt = dry_cnt + dt if X < 0.04 else 0
            if dry_cnt >= 60 or cycles >= 3 or t >= 150 * 60:
                phase, t_cool = "cool", t
        elif t - t_cool >= 300:
            break
        if int(t) % 10 == 0:
            log.append((t / 60, Th, T_out, T, X, 1.0 if heat_on else 0.0,
                        m_ev * 3600, w_out / w_sat(T_out)))
        t += dt
    a = np.array(log)
    res = dict(name=name, Q_m3h=Q_m3h, load_dry_kg=load_dry, X0=X0,
               time_min=round(t / 60, 1), final_X=round(X, 3),
               energy_kWh=round(E / 3.6e6, 2),
               water_removed_kg=round(load_dry * (X0 - X), 2),
               kWh_per_kg_water=round(E / 3.6e6 / max(load_dry * (X0 - X), 1e-6), 2),
               max_heater_out_C=round(float(a[:, 1].max()), 1), max_exhaust_C=round(float(a[:, 2].max()), 1),
               max_cloth_C=round(float(a[:, 3].max()), 1), exhaust_cycles=cycles,
               highlimit_trips=hl_trips, vent_warnings=vent_warn, fuse_blown=not fuse_ok,
               end_reason="moisture" if dry_cnt >= 60 else ("cycling" if cycles >= 3 else "timeout"))
    return res, a

if __name__ == "__main__":
    calc = json.load(open("calc.json"))
    Qn, Qc = calc["Q_op_m3h"], calc["Q_clogged_m3h"]
    cases = [dict(name="정상 4 kg", Q_m3h=Qn),
             dict(name="린트필터 막힘", Q_m3h=Qc),
             dict(name="소량 1.5 kg", Q_m3h=Qn, load_dry=1.5),
             dict(name="배기구 막힘 (고장)", Q_m3h=40),
             dict(name="배기 막힘 + 컨트롤러 고장(SSR 붙음)", Q_m3h=40, ctrl_ok=False),
             dict(name="배기 막힘 + SSR 붙음 + 하이리밋 고장", Q_m3h=40, ctrl_ok=False, hl_ok=False),
             dict(name="추운 베란다 5 C, 습도 80%", Q_m3h=Qn, T_amb=5.0, RH=0.8)]
    results, traces = [], {}
    for c in cases:
        r, a = run(**c)
        results.append(r); traces[c["name"]] = a
        print(r)
    json.dump(results, open("sim_results.json", "w"), indent=1, ensure_ascii=False)

    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
    a = traces["정상 4 kg"]; b = traces["배기구 막힘 (고장)"]
    fig, ax = plt.subplots(2, 2, figsize=(11, 6.6))
    ax[0, 0].plot(a[:, 0], a[:, 1], color="#d2691e", label="Heater outlet")
    ax[0, 0].plot(a[:, 0], a[:, 2], color="#2a6fdb", label="Exhaust")
    ax[0, 0].plot(a[:, 0], a[:, 3], color="#3a9d5d", label="Laundry")
    ax[0, 0].set_title("Nominal 4 kg: temperatures (C)"); ax[0, 0].legend(frameon=False)
    ax[0, 1].plot(a[:, 0], a[:, 4], color="#2a6fdb")
    ax[0, 1].axhline(0.04, color="#888", ls=":")
    ax[0, 1].set_title("Nominal 4 kg: moisture X (kg water / kg dry)")
    ax[1, 0].plot(a[:, 0], a[:, 6], color="#2a6fdb")
    ax[1, 0].set_title("Nominal 4 kg: evaporation rate (kg/h)")
    ax[1, 1].plot(b[:, 0], b[:, 1], color="#d2691e", label="Heater outlet")
    ax[1, 1].axhline(110, color="#2a6fdb", ls="-.", label="Controller cut 110 C")
    ax[1, 1].axhline(120, color="#c0392b", ls="--", label="High-limit 120 C")
    ax[1, 1].axhline(152, color="#7d3c98", ls=":", label="Thermal fuse 152 C")
    ax[1, 1].set_title("Fault: vent blocked (40 m3/h)"); ax[1, 1].legend(frameon=False, fontsize=8)
    for x in ax.flat:
        x.set_xlabel("min"); x.grid(alpha=.3)
    fig.tight_layout(); fig.savefig("sim_dry.png", dpi=120)
