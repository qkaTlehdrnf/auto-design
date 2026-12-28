"""HIL 시험: 실제 펌웨어 제어 코드(hp_ctrl.c 를 공유 라이브러리로 빌드)를 히트펌프 건조 모델에 물려 돌린다.
빌드: gcc -std=c99 -O2 -shared -fPIC -o libhpctrl.so ../hp_dryer/hp_ctrl.c -lm
실행: python3 hil_hp.py -> hil_results.json"""
import ctypes as C, json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", ".."))
from hpmodel import Cycle, balance, w_sat, a_w, cp_a, cp_v, cp_w, hfg
lib = C.CDLL(os.path.join(D, "libhpctrl.so"))
class HpIn(C.Structure):
    _fields_ = [("t_ms", C.c_uint32), ("t_drum_in", C.c_float), ("t_cond", C.c_float), ("t_dis", C.c_float), ("moist_pct", C.c_float),
                ("door_closed", C.c_uint8), ("tank_full", C.c_uint8), ("hp_switch_ok", C.c_uint8), ("start_pressed", C.c_uint8)]
class HpOut(C.Structure):
    _fields_ = [(n, C.c_uint8) for n in ("comp", "aux_fan", "pump", "drum_dir", "fan_pct", "buzzer", "state", "error", "warn_filter")]
class HpCtrl(C.Structure):
    _fields_ = [("program", C.c_uint8), ("state", C.c_uint8), ("error", C.c_uint8), ("comp", C.c_uint8), ("aux", C.c_uint8), ("warn_filter", C.c_uint8),
                ("t_start", C.c_uint32), ("t_comp_change", C.c_uint32), ("t_dry_ok", C.c_uint32), ("t_cool", C.c_uint32), ("t_pause_comp", C.c_uint32),
                ("t_drum_phase", C.c_uint32), ("drum_dir", C.c_uint8), ("dis_trips", C.c_uint8), ("t_in_limit", C.c_float)]
STATES = ["IDLE", "RUN", "COOL", "PAUSE_TANK", "PAUSE_DOOR", "DONE", "FAULT"]

def run(name, load=7.0, X0=0.60, program=0, ma=0.09, f_leak=0.05, T_amb=22.0, RH=0.55, lint=0.0, aux_ok=True,
        tank0=0.0, empty_at_min=None, door_open=None, ntc_fail_at=None, hp_switch_stuck=False, dt=2.0):
    ctrl = HpCtrl(); lib.hp_init(C.byref(ctrl), program)
    cyc = Cycle(9.5); regain = 0.07
    m = load / (1 + regain); X = X0 * (1 + regain) + regain
    ma_e = ma * (1 - 0.45 * lint); BF = 0.18 + 0.15 * lint
    w_amb = RH * w_sat(T_amb); C_m = 9 * 500 + 6 * 900 + 4 * 400; UA = 6.0
    T = Ta = T1 = T_amb; w1 = w_amb; guess = (15.0, 35.0)
    tank = tank0; t = 0.0; E = 0.0; s = None; o = HpOut(); log = []; ev = []
    prev = None; comp_starts = 0; max_in = 0; max_dis = 0; max_cloth = 0; drum_run = {1: 0.0, 2: 0.0}
    while t < 300 * 60:
        mp = 100 * (X - regain) / (1 + regain)
        door = not (door_open and door_open[0] * 60 <= t < door_open[1] * 60)
        tin = float("nan") if (ntc_fail_at and t >= ntc_fail_at * 60) else Ta
        if empty_at_min is not None and t >= empty_at_min * 60 and tank >= 4.5:
            tank = 0.0
        hin = HpIn(int(t * 1000) + 1, tin, s["Tc"] if s else Ta, s["Tdis"] if s else Ta, mp, int(door), int(tank >= 4.5),
                   int(not hp_switch_stuck and not (s and s["Pc"] >= 26.0)), 1 if t < 3 else 0)
        lib.hp_step(C.byref(ctrl), C.byref(hin), C.byref(o))
        st = STATES[o.state]
        if st != prev: ev.append((round(t / 60, 1), st)); prev = st
        if o.comp:
            if not s or not log or log[-1][5] == 0: comp_starts += 1 if (not log or log[-1][5] == 0) else 0
            s = balance(cyc, T1, w1, ma_e, bool(o.aux_fan) and aux_ok, guess=guess, BF=BF); guess = (s["Te"], s["Tc"])
            T3, w2, mc, Pel = s["T3"], s["w2"], s["mcond"], s["W"]
        else:
            if s: s = dict(s, Tc=max(Ta, s["Tc"] - 0.05 * dt), Tdis=max(Ta, s["Tdis"] - 0.05 * dt), Pc=max(12.0, s["Pc"] - 0.25 * dt))   # 정지 후 1~2 분에 고저압 균형
            T3, w2, mc, Pel = T1, w1, 0.0, 0.0
        ma_now = ma_e * o.fan_pct / 100.0
        if ma_now > 0:
            T3 += 60.0 * o.fan_pct / 100 / (ma_now * cp_a)
            Tin = (1 - f_leak) * T3 + f_leak * T_amb; win = (1 - f_leak) * w2 + f_leak * w_amb
            Ta += (Tin - Ta) * dt / 40.0
            eps = 0.78 if o.drum_dir else 0.35
            T1 = Ta - eps * (Ta - T); ws = w_sat(T) * a_w(X)
            w1 = min(win + eps * max(ws - win, 0.0), w_sat(T1))
            mev = ma_now * (w1 - win); Q = ma_now * (cp_a + win * cp_v) * (Ta - T1)
        else:
            mev = 0.0; Q = 0.0; Ta += (T - Ta) * dt / 60.0
        Cc = m * 1340 + m * X * cp_w + C_m
        T += (Q - mev * hfg - UA * (T - T_amb)) / Cc * dt
        X = max(X - mev / m * dt, regain * 0.2)
        tank += mc * dt * (1.0 if True else 0)
        E += (Pel + (160 if o.drum_dir else 0) + 1.2 * o.fan_pct + (25 if o.aux_fan else 0) + 3) * dt
        if o.drum_dir: drum_run[o.drum_dir] += dt
        max_in = max(max_in, Ta); max_cloth = max(max_cloth, T); max_dis = max(max_dis, s["Tdis"] if (s and o.comp) else 0)
        log.append((t / 60, Ta, T, mp, o.comp, o.comp, o.aux_fan, o.state, tank))
        if st in ("DONE", "FAULT") and t > 5:
            break
        t += dt
    a = np.array(log)
    starts = int(((a[1:, 4] == 1) & (a[:-1, 4] == 0)).sum() + (a[0, 4] == 1))
    return dict(name=name, end_state=STATES[o.state], error=int(o.error), warn_filter=int(o.warn_filter), time_min=round(t / 60, 1),
                energy_kWh=round(E / 3.6e6, 3), final_moist_pct=round(100 * (X - regain) / (1 + regain), 1), tank_L=round(tank, 2),
                compressor_starts=starts, max_drum_in_C=round(max_in, 1), max_dis_C=round(max_dis, 1), max_cloth_C=round(max_cloth, 1),
                reverse_share_pct=round(100 * drum_run[2] / max(drum_run[1] + drum_run[2], 1), 1), events=ev)

if __name__ == "__main__":
    cases = [dict(name="면 7 kg 정상"),
             dict(name="다림질 7 kg (12 %)", program=1),
             dict(name="섬세 3 kg (드럼 입구 55 C 상한)", program=2, load=3.0),
             dict(name="물통 3 L 남은 채 시작, 만수 정지 후 60분에 비움", tank0=3.0, empty_at_min=60),
             dict(name="문 열림 30~35분", door_open=(30, 35)),
             dict(name="필터 막힘 80% + 보조팬 고장", lint=0.8, aux_ok=False),
             dict(name="드럼 입구 NTC 50분에 단선", ntc_fail_at=50),
             dict(name="고압 스위치 접점 고장(열림)", hp_switch_stuck=True)]
    out = []
    for c in cases:
        r = run(**c); out.append(r)
        print({k: v for k, v in r.items() if k != "events"}, r["events"][:8], flush=True)
    json.dump(out, open(os.path.join(D, "hil_results.json"), "w"), indent=1, ensure_ascii=False)
