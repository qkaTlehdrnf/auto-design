import os
# 자동 생성 (perf/cmp_qa/simq): hp10/sim2.py 에 QA 끝 판정만 바꾼 복사본. 원본은 고치지 않음
"""고해상도 건조 시뮬레이션 (hp2 형상). 관 단위 열교환기 + 모세관·충전량 닫힘 사이클 + 빨래 덩어리 N 개.

공기 순환: 드럼 -> 린트 -> (누설: 습한 공기 f 만큼 빠지고 실내 공기가 같은 양 들어옴) -> 증발기 -> 응축기 -> 팬(전기 손실 전부 공기로)
          -> 세움관·뒤 덕트 (열 손실) -> 드럼.  풍량은 perf_air 의 팬 곡선 x 계통 저항 (필터 막힘 반영).
빨래: 덩어리 N 개 (무게·처음 수분·바람 노출 정도가 다름). 드럼 공기는 완전 혼합(CSTR), 덩어리마다 열·물질 전달 (Lewis 수 1).
      수분 활동도 a_w(X) 로 감률 건조, 낮은 수분에서 흡착열 가산.
제어: 펌웨어와 같은 규칙 (보조 냉각팬 응축 66/62 C, 토출 105 C, 고압 26 bar, 드럼 입구 70 C, 수분 전극 종료 + 쿨다운 3 분).
수분 전극: 매 5 초 덩어리 하나가 전극에 닿음 (무게 비례 무작위). 최근 2 분 동안 '젖음' 신호가 없으면 끝.
"""
import math, json, sys, os, time
import numpy as np
sys.path.insert(0, "/mnt/project-files/dryer24/hp10")
from hx2 import *
from hx2 import _T, _lnP
import perf_air as PA

EV = Coil("evap", 3, 8, 18.75, 58.6 / 3, 2.54, 256.0, nseg=8)
if os.environ.get("SIMQ_EVAP") == "2":   # 12-28 밤: hp10/sim2.py 와 같은 새 증발기 (Ø5 24관 2회로). 기본은 옛 값 (앞선 결과 재현용)
    EV = Coil("evap", 3, 8, 18.75, 58.6 / 3, 2.54, 256.0, Do=5.0, Di=4.6, nseg=8, ncirc=2)
CO = Coil("cond", 4, 7, 150.0 / 7, 76.8 / 4, 1.81, 256.0, Do=5.0, Di=4.6, nseg=8)   # Ø5 관 (CAD 와 같음)
AUXC = Coil("aux", 2, 8, 21.25, 14.0, 2.0, 90.0, nseg=4, order="counter")

DESIGN = dict(charge_g=None, cap_D=1.4e-3, cap_L=None)   # sizing.py 결과로 채움
_dp = "/mnt/project-files/dryer24/hp10/out/ref_design.json"
if os.path.exists(_dp):
    DESIGN.update(json.load(open(_dp)))

class Cycle2:
    def __init__(self, charge_g, cap_D, cap_L, Vd=DESIGN.get("Vd", 8.0), oil_kg=0.16, aux_pos=None, liq_D=None):
        self.M = charge_g / 1000
        self.aux_pos = aux_pos or DESIGN.get("aux_pos", "liquid")     # 'liquid' (과냉기) / 'discharge' (과열 제거기)
        self.liq_D = liq_D or DESIGN.get("liq_D", 4.75e-3)
        self.D, self.L = cap_D, cap_L
        self.comp = Comp(Vd=Vd, oil_kg=oil_kg)
        self.x = None
        self.st = {}

    def charge_lines(self, Pe, Pc, h1, h2, h4, T2):
        se, sc = sat(Pe), sat(Pc)
        M = 0.0
        L, D = LINES["discharge"]; M += sc["rv"] * sc["T"] / (T2 + K0) * math.pi * D ** 2 / 4 * L
        for key in ("cond_to_aux", "aux_to_drier"):
            L, D = LINES[key]
            if self.aux_pos == "liquid":
                M += rho_ref(Pc, h4, sc) * math.pi * self.liq_D ** 2 / 4 * L
            elif key == "cond_to_aux":      # 과열 제거기 배치: 이 관은 토출 기체, 다른 관은 액
                M += sc["rv"] * 1.1 * math.pi * D ** 2 / 4 * L
            else:
                M += rho_ref(Pc, h4, sc) * math.pi * self.liq_D ** 2 / 4 * L
        M += rho_ref(Pc, h4, sc) * V_DRIER_FREE
        L, D = LINES["suction"]; M += rho_ref(Pe, h1, se) * math.pi * D ** 2 / 4 * L
        # 압축기 쉘 (고압 쪽 로터리): 빈 공간 기체 + 기름에 녹은 양
        Tsh = T2 - 8.0
        M += sc["rv"] * sc["T"] / (Tsh + K0) * self.comp.Vf
        Psat_sh = float(np.exp(np.interp(Tsh + K0, _T, _lnP)))
        z = min(Pc / Psat_sh, 0.95)
        w = 0.75 * z * 44.1 / (z * 44.1 + (1 - z) * 350)
        M_oil = self.comp.oil * w / (1 - w)
        return M, M_oil

    def solve(self, air, guess=None, maxit=12):
        """미지수 (Pe, Pc). 식: 모세관 유량 = 압축기 유량, 냉매량 = 충전량."""
        Ta_e, wa_e, ma, Tamb, aux_on, foul_e, foul_c, volt = air
        if guess is None:
            guess = self.x or (sat_T_inv(Ta_e - 18), sat_T_inv(Ta_e + 22))
        x = np.array(guess, float)
        h1 = self.st.get("h1")
        def F(x, keep=False):
            Pe, Pc = x
            Pe = min(max(Pe, 1.5e5), 20e5); Pc = min(max(Pc, Pe * 1.2), 40e5)
            se = sat(Pe)
            hh1 = h1 if h1 is not None else se["hv"] + 5 * se["cpv"]
            out = None
            for k in range(3):                      # 흡입 엔탈피 고정점
                c = self.comp.run(Pe, Pc, hh1, se, volt)
                m = c["m"]
                T2 = T_of(Pc, c["h2"]) - K0
                hd = c["h2"] - getattr(self, "dis_UA", 3.0) * (T2 - Tamb) / m   # 토출관 방열 3 W/K (12-27: dis_UA 인자)
                # 응축기 공기 입구 = 증발기 공기 출구. 냉매는 응축기 -> 증발기 순서라 지난번 증발기 출구값을 쓰고 되풀이
                Ta_c, wa_c = self.st.get("evap_air_out", (Ta_e - 8, wa_e * 0.8))
                ma_aux = getattr(self, "aux_ma", 0.045) if aux_on else getattr(self, "aux_nat", 0.004)
                if self.aux_pos == "liquid":
                    rc = solve_coil(CO, "cond", Pc, hd, m, Ta_c, wa_c, ma, iters=5, state=self.st.get("co"), Twall_fouling=foul_c)
                    ra = solve_coil(AUXC, "cond", rc["P_out"], rc["h_out"], m, Tamb, 0.008, ma_aux, iters=3, state=self.st.get("ax"))
                    P4, h4 = ra["P_out"], ra["h_out"] - 0.5 * (T_of(ra["P_out"], ra["h_out"]) - K0 - Tamb) / m
                else:
                    ra = solve_coil(AUXC, "cond", Pc, hd, m, Tamb, 0.008, ma_aux, iters=3, state=self.st.get("ax"))
                    rc = solve_coil(CO, "cond", ra["P_out"], ra["h_out"], m, Ta_c, wa_c, ma, iters=5, state=self.st.get("co"), Twall_fouling=foul_c)
                    P4, h4 = rc["P_out"], rc["h_out"] - 0.5 * (T_of(rc["P_out"], rc["h_out"]) - K0 - Tamb) / m
                Pin_e = Pe + self.st.get("dpe", 0.3e5)
                mc = m_cap_hom(P4, h4, Pin_e, self.D, self.L)   # 12-27 성능 요청: 모세관 출구 = 증발기 입구 압력 (전에는 흡입 Pe)
                re = solve_coil(EV, "evap", Pin_e, h4, m, Ta_e, wa_e, ma, iters=5, state=self.st.get("ev"), Twall_fouling=foul_e)
                self.st["dpe"] = max(Pin_e - re["P_out"], 0.0)
                hh1n = re["h_out"] + getattr(self, "suc_UA", 6.0) * max(Tamb - (T_of(re["P_out"], re["h_out"]) - K0), 0) / m   # 흡입관 열 받음 6 W/K
                self.st["evap_air_out"] = (re["Ta_out"], re["wa_out"])
                if abs(hh1n - hh1) < 200:
                    hh1 = hh1n; break
                hh1 = hh1n
            Ml, Moil = self.charge_lines(Pe, Pc, hh1, c["h2"], h4, T2)
            x1 = c["x1"]
            M_acc = (0.12e-3 * se["rl"] * min((1 - x1) / 0.1, 1.0)) if x1 < 1 else 0.0
            Mtot = re["M"] + rc["M"] + ra["M"] + Ml + Moil + M_acc
            r = np.array([(mc - m) / m, (Mtot - self.M) / self.M])
            if keep:
                out = dict(Pe=Pe, Pc=Pc, m=m, Wel=c["Wel"], T2=T2, x1=x1, ev=c["ev"], eis=c["eis"],
                           Te=sat_T(Pe) - K0, Tc=sat_T(Pc) - K0, SH=T_of(Pe, hh1) - K0 - (sat_T(Pe) - K0),
                           SC=sat_T(P4) - T_of(P4, h4), P4=P4, T3_liq=T_of(P4, h4) - K0, Qe=re["Q"], Qc=-rc["Q"], Qaux=-ra["Q"],
                           evap=re, cond=rc, aux=ra, mc=mc, M=dict(evap=re["M"], cond=rc["M"], aux=ra["M"], lines_shell=Ml,
                           oil=Moil, acc=M_acc, total=Mtot), dPe=self.st["dpe"], dPc=Pc - rc["P_out"])
                self.st.update(h1=hh1, co=rc["grid"], ev=re["grid"], ax=ra["grid"])
            return r, out
        def newton(x, maxit, limf, fd):
            best = (9e9, x.copy())
            for k in range(maxit):
                r, _ = F(x)
                nr = float(np.max(np.abs(r)))
                if nr < best[0]: best = (nr, x.copy())
                if nr < 0.004:
                    break
                J = np.zeros((2, 2))
                for i in range(2):
                    dx = x.copy(); dx[i] *= (1 + fd)
                    J[:, i] = (F(dx)[0] - r) / (dx[i] - x[i])
                try:
                    step = np.linalg.solve(J, -r)
                except np.linalg.LinAlgError:
                    step = -r * x * 0.1
                lim = limf * x
                step = np.clip(step, -lim, lim)
                x = x + step
            return best
        nr, x = newton(x, maxit, 0.15, 0.004)
        if os.environ.get("SIMQ_ROBUST") == "1" and nr > 0.004:   # 12-31 코디 요청: 안 풀린 점 다시 풀기
            tries = [(x, 0.06, 0.002), (np.array(guess, float), 0.06, 0.002),
                     (np.array((sat_T_inv(Ta_e - 18), sat_T_inv(Ta_e + 22)), float), 0.06, 0.002)]
            for x0, lf, fd in tries:
                nr2, x2 = newton(x0.copy(), 40, lf, fd)
                if nr2 < nr: nr, x = nr2, x2
                if nr < 0.004: break
        r, out = F(x, keep=True)
        out["resid"] = r.tolist()
        self.x = tuple(x)
        return out

def sat_T_inv(Tc):
    return float(np.exp(np.interp(Tc + K0, _T, _lnP)))

def a_w(X):
    return 1.0 - math.exp(-(max(X, 0) / 0.045) ** 1.25)

# ---------------------------------------------------------------- 건조 한 번
SNAP = {}
def run(name="nominal", restart_dT=3.0, off_flow=None, vent_h=0.0, vent_d=0.0, load=7.0, X0=0.60, Xend=0.0, regain=0.07, T_amb=23.0, RH_amb=0.55, f_leak=0.05, lint=0.0,
        sponge=0.0, aux_ok=True, volt=230.0, charge_f=1.0, foul_e=1.0, foul_c=1.0, fan_ok=True, nl=30, seed=0,
        tmax=300 * 60, dt=5.0, dtc=45.0, Xend_tol=0.02, fan_rpm=None, verbose=False, trace=False, drum_motor_W=135.0, aux_nat=0.004, fan_pf=1.0,
        inv_loss=True, ctrl_W=9.5, snap_t=None, UA_cab=6.0, UA_duct=3.0, hz_warm=55.0, hz_run=45.0, warm_gate=False, drop_at=None, drop_hz=None, law31=False, oil_mode=None, oil_period=3600.0, ramp_up=0.5, latch64=False, rule1227=False, start_rate=0.5, lock60=False, amb_bias=0.0, lock_after=0.0, cap62=False, tin_lim=None, no_slow=False, no_trip=False, tin_tgt=None, dis_UA=3.0, suc_UA=6.0, latch615=False, slow_floor=None, tc_off=-1.0, aux_room=35.0, amb_ramp=None, aux_live=False, hot_latch_C=None, hot_latch_min=None, hz_start=None, stop_fix=None, pt_snap=False, fw_end=False, room_drop_C=None, live_C=None, live_min=0.0, live_cap_hz=None, stop_cap_hz=22.0, live_wait=0.0, sens_R=0.0, sens_tau=40.0, sens_rest=1.0, sens_run=0.0, fw40=False, fw40_A=15.0, fw40_off=5.0, start_lim=False, start_ex=False, off_alt=False, fw40_rest=0.0, fw40_max=999.0, fan_stop_t=None, warm_dK=0.0, drum_heat_f=0.0, fan_dead=False, aux_ma=0.045, warm_C=60.0, hz_cap=None, h67=False, tin_fw=False):
    rng = np.random.default_rng(seed)
    cyc = Cycle2(DESIGN["charge_g"] * charge_f, DESIGN["cap_D"], DESIGN["cap_L"])
    INV = DESIGN.get("inverter", False)
    if INV:   # 12-24: 7 cc 인버터 에코 규칙 (펌웨어와 같음): 데우기 55 Hz -> 응축 60 C 처음 넘으면 45 Hz 상한 -> 64 C 넘으면 1 K 당 10 Hz 감속, 하한 35 Hz
        cyc.comp.inverter = True; cyc.comp.em0 = 0.93
        hz = hz_warm if hz_start is None else hz_start; warm_done = False; hz_log = []   # 12-28 hz_start: 34판 섬세 22.0 Hz 시작
    hz_floor = min(35.0, hz_warm, hz_run)   # 12-26: 7 cc 점 표 (22.0·32.6 Hz) 를 쓰면 하한도 내려감
    w_amb = RH_amb * w_sat(T_amb)
    # 풍량 (팬 곡선 x 계통)
    rpm = fan_rpm or PA.rpm_for(300 / 3600)["rpm"]
    op = PA.operate(rpm, lint=lint, sponge_clog=sponge) if fan_ok else dict(Q_m3h=0.0, elec_W=0.0)
    Q = op["Q_m3h"] / 3600
    ma = Q * 1.08
    P_fan = op["elec_W"] * fan_pf
    # 빨래 덩어리
    Md = load / (1 + regain)
    mi = rng.lognormal(0, 0.35, nl); mi *= Md / mi.sum()
    X = np.clip((X0 * (1 + regain) + regain) * (1 + 0.12 * rng.standard_normal(nl)), 0.2, 1.2)
    # 바람 노출: 오래 가는 부분 (큰 빨래가 말림, sigma 0.25) x 뒤집힐 때마다 바뀌는 부분 (OU 과정, 5 분, sigma 0.45)
    e_p = rng.lognormal(0, 0.25, nl)
    zt = rng.standard_normal(nl)
    def expo():
        e_ = e_p * np.exp(0.45 * zt - 0.5 * 0.45 ** 2)
        return e_ / ((e_ * mi).sum() / Md)
    e = expo()
    Xend_db = Xend * (1 + regain) + regain
    hA_tot = 320.0 * (load / 7.0) ** 0.5 * (max(ma, 1e-3) / 0.09) ** 0.6
    hA = hA_tot * (mi / Md) * e
    kk = hA / cp_a
    Tl = np.full(nl, T_amb)
    # 금속 열용량: 드럼 9 kg 강, 덕트/모듈 플라스틱 6 kg, 열교환기 구리·알루미늄 4 kg
    C_m = 9 * 500 + 6 * 1500 * 0.4 + 4 * 600
    Tm = T_amb + warm_dK   # 01-01 이어 돌림: 드럼·덕트 남은 열
    # UA_cab 6.0, UA_duct 3.0 W/K 기본 (12-24 단열 민감도용 인자로 뺌)
    Ta_in = T_amb; w_in = w_amb
    T_out, w_out = T_amb, w_amb
    comp, comp_t, aux = True, 0.0, False
    t = 0.0; E = 0.0; water = 0.0; lastc = -1e9; s = None
    phase = "dry"; t_cool = None; hist = []; contacts = []; _qa_t = 0.0; _wg = 0.0; _tmin = 0.0; _oil_until = 0.0; _oil_n = 0; _aux_t = 0.0; _aux_lock = False; _slow = False; _t64 = 0.0; _cap = None; _n62 = 0; _t62 = 0.0; _in62 = False; _conf_t = None; _conf_len = 0.0; _live = False; _live_t = 0.0; _l40 = 0.0; _w40 = False; _starts = [0.0]; _ex_used = False; _last_trip = None
    mx = dict(Tin=0, Tcl=0, Tc=0, Tdis=0, Pc=0)
    trips = []; log = []
    Wel = 0.0; mcond = 0.0; T3 = T_amb; w3 = w_amb
    t0 = time.time()
    AUD = dict(leak_sens=0.0, leak_lat=0.0, cabinet=0.0, duct=0.0, aux=0.0, shell=0.0, cloth_lat=0.0, cond_water_lat=0.0)
    T_amb0 = T_amb
    _onv = (ma, P_fan, hA_tot)
    if off_flow:
        _ol = PA.operate(PA.rpm_for(off_flow / 3600)["rpm"]); _mal = _ol["Q_m3h"] / 3600 * 1.08
        _offv = (_mal, _ol["elec_W"] * fan_pf, hA_tot * (_mal / ma) ** 0.6)
    while True:
        if off_flow: ma, P_fan, hA_tot = _offv if (not comp and phase == "dry") else _onv
        if amb_ramp is not None:   # 12-28 인증 (가): (시작분, 끝분, 끝 온도) 방 온도 직선 상승
            _a, _b, _Te = amb_ramp
            T_amb = T_amb0 + (_Te - T_amb0) * min(max((t / 60 - _a) / max(_b - _a, 1e-6), 0.0), 1.0)
            w_amb = RH_amb * w_sat(T_amb)
        if live_C is not None and not _live and phase == "dry":   # 12-31 법률 (1)+(2): 방 시계는 압축기 상태와 상관없이 셈. 팬은 압축기가 돌 때만 (보호 쪽에서), 끝까지
            _rd = T_amb + amb_bias + sens_R * math.exp(-(sens_rest + t / 60) / sens_tau) + (sens_run if t >= 600 else 0.0)   # 12-31 40판: 앞 운전 남은 열 + 운전 중 데워짐
            if fw40:   # 40판 초안 (electronics/fw_patch40_draft/room_threshold.md): 남은 열 = 15 e^(-분/40) - 5, 시작 판단 때 따뜻하면만
                if t <= dt: _w40 = _rd > live_C
                _res = (max(0.0, fw40_A * math.exp(-(t / 60 + fw40_rest) / 40.0) - fw40_off) if t / 60 < fw40_max else 0.0) if _w40 else 0.0
                _live_t = (_live_t + dt) if _rd > live_C else 0.0
                _l40 = (_l40 + dt) if (_rd - _res) > live_C else 0.0
                if _live_t >= live_min * 60 and _l40 >= 60: _live = True
            else:
                _live_t = (_live_t + dt) if (_rd > live_C and t >= live_wait * 60) else 0.0   # 40판 기다림: 이 시간 전에는 방 시계 안 셈
                if _live_t >= live_min * 60: _live = True
        zt = zt * math.exp(-dt / 300.0) + math.sqrt(1 - math.exp(-2 * dt / 300.0)) * rng.standard_normal(nl)
        e = expo(); hA = hA_tot * (mi / Md) * e; kk = hA / cp_a
        # --- 드럼 (CSTR)
        ws_l = np.array([0.622 * a_w(xx - 0.0) * psat_w(tt) / (P_atm - a_w(xx) * psat_w(tt)) for xx, tt in zip(X - 0.0, Tl)])
        ws_l = np.where(X > 1e-4, ws_l, w_out)
        hA_m = 25.0
        T_out = (ma * cp_a * Ta_in + (hA * Tl).sum() + hA_m * Tm) / (ma * cp_a + hA.sum() + hA_m) if ma > 0 else (hA * Tl).sum() / hA.sum()
        w_out = (ma * w_in + (kk * ws_l).sum()) / (ma + kk.sum()) if ma > 0 else w_out
        w_out = min(w_out, w_sat(T_out))
        Ei = np.maximum(kk * (ws_l - w_out), np.where(X > 1e-4, -1e-6, 0))
        Ei = np.where(X > 1e-5, Ei, np.minimum(Ei, 0))
        hs = 2.45e6 * (1 + 0.6 * np.exp(-np.maximum(X - regain * 0.2, 0) / 0.03))   # 낮은 수분: 흡착열
        Ql = hA * (T_out - Tl) - Ei * hs
        Cl = mi * (1340 + X * 4186)
        Tl = Tl + Ql / Cl * dt
        X = np.maximum(X - Ei / mi * dt, 0.0)
        Tm += (hA_m * (T_out - Tm) - UA_cab * (Tm - T_amb)) / C_m * dt
        # --- 누설 + 증발기 입구
        _fv = f_leak + (vent_h if aux else 0.0); _dv = vent_d if aux else 0.0
        Ta_e = (1 - _fv) * T_out + _fv * T_amb
        wa_e = (1 - _fv) * w_out + _fv * w_amb
        # --- 사이클 (dtc 마다)
        if phase == "dry" and comp and ma > 0:
            if t - lastc >= dtc or s is None:
                cyc.aux_nat = aux_nat; cyc.aux_ma = aux_ma; cyc.dis_UA = dis_UA; cyc.suc_UA = suc_UA
                if INV:
                    Tc_n = s["Tc"] + tc_off if s is not None else 30.0
                    if warm_gate:   # 성능 12-27 제안: 기동 10 분 뒤, 60 C 가 60 초 이어질 때만
                        _wg = (_wg + dtc) if (Tc_n > warm_C and t >= 600) else 0.0
                        if _wg >= 60: warm_done = True
                    elif Tc_n > warm_C: warm_done = True
                    if latch615 and t >= 600 and Tc_n >= 61.5: warm_done = True
                    _room_fan = (T_amb0 + amb_bias) > aux_room   # 12-28 법률 안: 시작 직전 방 온도로 한 번
                    if _room_fan and hot_latch_C is not None and t >= 600 and Tc_n > hot_latch_C: warm_done = True   # 안 1: 데우기 잠금 55 C
                    if _room_fan and hot_latch_min is not None and t >= hot_latch_min * 60: warm_done = True   # 안 2: 정한 시간에 45 Hz   # 12-28 데우기 잠금 61.5 C 한 번 (기동 10분 뒤)
                    base = hz_run if warm_done else hz_warm   # 12-26 10 kg: 회전수 규칙 인자로
                    if drop_at is not None and float(((X * mi).sum() / Md - regain) / (1 + regain)) <= drop_at: base = min(base, drop_hz)
                    if cap62 and t >= 600:   # 12-27 QA 안: 10분 뒤 62 C 감속 두 번째 또는 62 C 이상 누적 10분이면 바로 아래 점을 끝까지 상한 (팬 안 켬)
                        if Tc_n > 62.0:
                            _t62 += dtc
                            if not _in62: _n62 += 1; _in62 = True
                        else: _in62 = False
                        if _cap is None and (_n62 >= 2 or _t62 >= 600):
                            _pts = [22.0, 32.6, 40.0, 45.0, 49.0, 55.7]
                            _cap = max([p_ for p_ in _pts if p_ < hz - 0.3] or [22.0])
                    if _live and live_cap_hz is not None: base = min(base, live_cap_hz)
                    if fan_stop_t is not None and t >= fan_stop_t * 60: base = min(base, 45.0)   # 01-01 41판: 팬 멈추면 45 Hz
                    if hz_cap is not None: base = min(base, hz_cap)   # 41판 초안 16: 송풍 상한 -60 rpm 이면 45 Hz
                    if room_drop_C is not None and T_amb > room_drop_C: _cap = 22.0   # 12-28 법률 계기 (1): 운전 중 방 온도가 넘으면 22.0 Hz, 끝까지 (팬 안 켬)
                    if _cap is not None: base = min(base, _cap)
                    want = base - (0.0 if no_slow else max(0.0, Tc_n - 62.0) * 10.0)
                    if tin_lim is not None: want = min(want, base - max(0.0, Ta_in - ((tin_tgt if tin_tgt is not None else tin_lim) - 2.0)) * 8.0)   # 12-27 드럼 입구 한도 (섬세)
                    if law31: hz_floor = 22.0
                    if slow_floor is not None and not _aux_lock: hz_floor = slow_floor   # 12-28 법률 안: 62 C 감속 바닥, 22.0 는 64 C 강하 때만
                    if rule1227:   # 12-27 확정: 기동 올림은 start_rate, 감속이 한 번 나면 그 뒤 다시 올림은 ramp_up (분당 1 Hz)
                        if want < hz - 0.01 and t >= 120: _slow = True
                        rate = ramp_up if _slow else start_rate
                    else: rate = ramp_up
                    hz = max(hz_floor, min(want, hz + rate * dtc)) if want > hz else max(hz_floor, want)
                    if law31:   # 법률 LAW-31: 64 C 면 바로 22.0 Hz. 오일 회수 (가정): 최저 회전 연속 oil_period 마다
                        _t64 = (_t64 + dtc) if Tc_n >= 64 else 0.0
                        _ev = (Tc_n >= 64) if not lock60 else (_t64 >= 60 and t >= 600)
                        if lock60 and Tc_n >= 66 - 0.5: _ev = _ev or False
                        if _ev:
                            hz = 22.0; _oil_until = 0.0; _slow = True
                            if t >= lock_after:
                                if latch64: warm_done = True
                                if rule1227: _aux_lock = True
                        _tmin = (_tmin + dtc) if hz <= 22.5 else 0.0
                        if t < _oil_until and Tc_n < 64: hz = 45.0
                        elif _tmin >= oil_period:
                            _oil_n += 1; _tmin = 0.0
                            if oil_mode == "raise" and not aux and Tc_n < 63: _oil_until = t + 120.0; hz = 45.0
                            elif oil_mode is not None: comp, comp_t = False, 0.0; trips.append((round(t / 60, 1), "오일 회수 멈춤"))
                    _n = hz
                    if pt_snap:   # 12-28 밤: 펌웨어처럼 점에만 머묾 (원하는 값 이하의 가장 높은 점)
                        _n = max([p_ for p_ in (22.0, 32.6, 40.0, 45.0, 49.0, 55.7) if p_ <= hz + 0.01] or [22.0])
                    cyc.comp.n = _n; hz_log.append(_n)
                if vent_h or vent_d: cyc.aux_nat = 1e-4; cyc.aux_ma = 1e-4
                s = cyc.solve((Ta_e, wa_e, ma, T_amb, aux and aux_ok, foul_e, foul_c, volt))
                lastc = t
                T3, w3 = s["cond"]["Ta_out"], s["cond"]["wa_out"]
                mcond = s["evap"]["cond_w"]; Wel = s["Wel"]
        else:
            if phase != "dry" or not comp:
                T3, w3, mcond, Wel = Ta_e, wa_e, 0.0, 0.0
        # --- 팬 열, 덕트 손실, 드럼 입구 (열 지연 40 s)
        T3u, w3u = (1 - _dv) * T3 + _dv * T_amb, (1 - _dv) * w3 + _dv * w_amb
        T3f = T3u + (P_fan * 0.92 + drum_motor_W * drum_heat_f) / max(ma * cp_a, 1e-3) if ma > 0 else T3u   # 01-01 인증 202-4: 드럼 일도 바람 열로
        T_tgt = T3f - UA_duct * (T3f - T_amb) / max(ma * cp_a, 1e-3)
        Ta_in += (T_tgt - Ta_in) * dt / 40.0
        w_in = w3u
        water += mcond * dt
        AUD["leak_sens"] += f_leak * ma * cp_a * (T_out - T_amb) * dt
        AUD["leak_lat"] += f_leak * ma * (w_out - w_amb) * 2.45e6 * dt
        AUD["cabinet"] += UA_cab * (Tm - T_amb) * dt
        AUD["duct"] += UA_duct * (T3f - T_amb) * dt
        if s is not None and comp and phase == "dry":
            AUD["aux"] += s["Qaux"] * dt; AUD["shell"] += 0.08 * s["Wel"] * dt
        AUD["cloth_lat"] += float(Ei.sum()) * 2.45e6 * dt
        P_aux = 3.6 if (aux and not (vent_h or vent_d)) else 0.0
        P_inv = (9.0 + 0.025 * Wel) if (INV and inv_loss and Wel > 0) else 0.0   # 12-24 전장 loss_map: 인버터 + PFC (35~55 Hz 에서 15~22 W)
        E += (Wel + P_inv + P_fan + drum_motor_W + (ctrl_W if INV else 8.0 + 1.5) + P_aux) * dt
        mx["Tin"] = max(mx["Tin"], Ta_in); mx["Tduct"] = max(mx.get("Tduct", 0.0), T3f); mx["Tcl"] = max(mx["Tcl"], Tl.max())
        if snap_t is not None and abs(t - snap_t) < dt / 2 and s is not None:   # 12-24 성능 요청: 순간 열수지 한 줄 [W]
            SNAP.update(t_min=t / 60, comp_W=Wel, inv_pfc_W=P_inv, fan_W=P_fan, drum_W=drum_motor_W, ctrl_W=(ctrl_W if INV else 9.5),
                        cond_to_air_W=s["Qc"], evap_from_air_W=s.get("Qe", None), aux_reject_W=s["Qaux"], shell_loss_W=0.08 * s["Wel"],
                        fan_heat_to_air_W=P_fan * 0.92, duct_loss_W=UA_duct * (T3f - T_amb), cabinet_loss_W=UA_cab * (Tm - T_amb),
                        leak_sens_W=f_leak * ma * cp_a * (T_out - T_amb), leak_lat_W=f_leak * ma * (w_out - w_amb) * 2.45e6,
                        air_to_cloth_sens_W=float((hA * (T_out - Tl)).sum()), evaporation_W=float((Ei * hs).sum()),
                        cloth_storage_W=float((Ql).sum()), metal_W=hA_m * (T_out - Tm),
                        drum_in_C=Ta_in, drum_out_C=T_out, w_out_gkg=w_out * 1e3, evap_in_C=Ta_e, cond_in_air_C=s['evap']['Ta_out'], Pc_bar=s['Pc'] / 1e5, cond_out_air_C=T3, Tc_C=s["Tc"], Te_C=s["Te"],
                        SH_K=s["SH"], SC_K=s["SC"], Tdis_C=s["T2"], hz=(cyc.comp.n if INV else 48.0), airflow_kg_s=ma, cloth_T_mean_C=float((Tl * mi).sum() / Md),
                        X_mean=float(((X * mi).sum() / Md - regain) / (1 + regain)), cond_water_g_h=mcond * 3.6e6, m_ref_g_s=s["m"] * 1e3, Pe_bar=s["Pe"] / 1e5, T_suct_C=s["Te"] + s["SH"])
        # --- 보호·제어
        comp_t += dt
        if s is not None and comp and phase == "dry":
            if t >= 60: mx["Tc"] = max(mx["Tc"], s["Tc"]); mx["Tdis"] = max(mx["Tdis"], s["T2"]); mx["Pc"] = max(mx["Pc"], s["Pc"] / 1e5)   # 01-01 인증 177: 0분 첫 풀이 점은 최고값에 안 넣음
            Tc_ntc = s["Tc"] + tc_off            # 응축기 중간 굽힘 NTC (12-28 tc_off, 기본 −1)
            if law31 and rule1227:   # 12-27 QA·법률 확정: 62 C 약풍 없음, 64 C 강하 때 팬 고속 끝까지, 35 C 넘는 방은 압축기 도는 내내 (hp_ctrl.c 704)
                aux = (_aux_lock and not (fan_dead and fan_stop_t is not None and t >= fan_stop_t * 60)) or ((_live or ((T_amb if aux_live else T_amb0) + amb_bias) > aux_room) and not (fan_stop_t is not None and t >= fan_stop_t * 60))
                if Tc_ntc >= 66 and comp_t >= 180: comp, comp_t = False, 0.0; trips.append((round(t / 60, 1), "SW 66 C"))
            elif law31:
                if cyc.comp.n <= 22.5 and Tc_ntc >= 62 and not aux: aux = True; _aux_t = t
                elif aux and Tc_ntc <= 60 and t - _aux_t >= 180: aux = False
                if Tc_ntc >= 66 and comp_t >= 180: comp, comp_t = False, 0.0; trips.append((round(t / 60, 1), "SW 66 C"))
            elif Tc_ntc >= 66: aux = True
            elif Tc_ntc <= 62: aux = False
            trip = None
            if s["T2"] >= 105: trip = "토출 105 C"
            elif s["Pc"] >= 26e5: trip = "고압 26 bar"
            elif Ta_in >= 70: trip = "드럼 입구 70 C"
            elif tin_lim is not None and Ta_in >= (tin_lim if (tin_tgt is not None or tin_fw) else tin_lim + 0.5) and cyc.comp.n <= hz_floor + 0.5: trip = "입구 한도"
            if no_trip: trip = None
            if trip and comp_t >= 180:
                comp, comp_t = False, 0.0; trips.append((round(t / 60, 1), trip)); _last_trip = trip
                if stop_fix is not None and sum(1 for _x in trips if _x[1] == "입구 한도") >= stop_fix: _cap = stop_cap_hz   # 12-28 법률 안: 한도 정지 N번 뒤 22.0 Hz 고정, 끝까지 안 올림
        elif h67 and not comp and phase == "dry" and comp_t >= 180 and Ta_in < ((tin_lim - restart_dT) if tin_lim is not None else 62) and sum(1 for _x in _starts if t - _x < 3600.0) >= 6:
            phase, t_cool = "cool", t; trips.append((round(t / 60, 1), "H67"))   # 01-01 전장: 시간당 기동 6번 넘으면 운전 끝 (H67)
        elif not comp and phase == "dry" and comp_t >= (180 if not off_alt else ((900 if _live else 420) if (_w40 and _last_trip == "입구 한도") else 180)) and Ta_in < ((tin_lim - restart_dT) if tin_lim is not None else 62) and (not start_lim or sum(1 for _x in _starts if t - _x < 3600.0) < 6 or (start_ex and _live and not _ex_used)):
            if start_lim and sum(1 for _x in _starts if t - _x < 3600.0) >= 6: _ex_used = True   # 인증 156절 (가): 더운 방 판단 뒤 첫 기동 하나만 뺌
            comp, comp_t = True, 0.0; s = None; _starts.append(t)   # 12-31 인증 147절: 펌웨어 CMP_HR_N 시간당 6번
        # --- 수분 전극
        if phase == "dry":
            i = rng.choice(nl, p=mi / Md)
            contacts.append((t, X[i] > Xend_db + Xend_tol))
            while contacts and contacts[0][0] < t - 120:
                contacts.pop(0)
            _xm = float(((X * mi).sum() / Md - regain) / (1 + regain))
            _qa_ok = _xm <= Xend + 0.005   # 12-27: 끝 목표 Xend (기본 0) 반영
            _qa_t = (_qa_t + dt) if _qa_ok else 0.0
            if fw_end:   # 12-28 밤: 펌웨어 끝 = 전극 2분 젖음 없음 → 확인 회전 2~5분 (감지 60→120분 직선) → 식힘
                if _conf_t is None and t > 600 and len(contacts) >= 20 and not any(w_ for _, w_ in contacts):
                    _conf_t = t; _conf_len = 120.0 + 180.0 * min(max((t / 60 - 60.0) / 60.0, 0.0), 1.0)
                if _conf_t is not None and t - _conf_t >= _conf_len:
                    phase, t_cool = "cool", t
            elif t > 600 and _qa_t >= 60:   # 성능 12-27: QA 끝 판정 (평균 조건 함수율 0 % + 0.5 %p 에 60 초)
                phase, t_cool = "cool", t
            if t >= tmax:
                phase, t_cool = "cool", t; trips.append((round(t / 60, 1), "최대 시간"))
        elif t - t_cool >= 180:
            break
        if trace and int(t) % int(os.environ.get("SIMQ_TRACE_S", "60")) == 0:
            log.append(dict(t=t / 60, Tin=Ta_in, Tout=T_out, Xm=float((X * mi).sum() / Md), Xmax=float(X.max()),
                            Te=s["Te"] if s and comp and phase == "dry" else None, Tc=s["Tc"] if s and comp and phase == "dry" else None,
                            Tdis=s["T2"] if s and comp and phase == "dry" else None, W=Wel, SH=s["SH"] if s and comp and phase == "dry" else None,
                            SC=s["SC"] if s and comp and phase == "dry" else None, cond_gh=mcond * 3600, aux=aux, hz=float(hz_log[-1]) if hz_log else None, comp=bool(comp),
                            res=(float(max(abs(v_) for v_ in s.get('resid', [0]))) if s else None), Mev=s["M"]["evap"] * 1000 if s else None, Mco=s["M"]["cond"] * 1000 if s else None))
        if verbose and int(t) % 600 == 0:
            print(name, round(t / 60), round(Ta_in, 1), round(float((X * mi).sum() / Md), 3), s and round(s["Tc"], 1), round(time.time() - t0), flush=True)
        t += dt
    wr = (Md * (X0 * (1 + regain) + regain)) - (X * mi).sum()
    Xc = (X - regain) / (1 + regain)
    Xmean = float(((X * mi).sum() / Md - regain) / (1 + regain))
    res = dict(name=name, load_kg=load, time_min=round(t / 60, 1), energy_kWh=round(E / 3.6e6, 3),
               kWh_per_kg=round(E / 3.6e6 / load, 3), water_removed_kg=round(float(wr), 2), condensate_kg=round(water, 2),
               Cw_pct=round(100 * water / max(wr, 1e-6), 1), SMER=round(float(wr) / (E / 3.6e6), 2),
               final_moist_mean_pct=round(100 * Xmean, 2), final_moist_max_pct=round(100 * float(Xc.max()), 2),
               final_moist_min_pct=round(100 * float(Xc.min()), 2),
               max_drum_in_C=round(mx["Tin"], 1), max_duct_air_C=round(mx.get("Tduct", 0.0), 1), max_cloth_C=round(mx["Tcl"], 1), max_Tc_C=round(mx["Tc"], 1),
               max_Tdis_C=round(mx["Tdis"], 1), max_Pc_bar=round(mx["Pc"], 2), airflow_m3h=round(Q * 3600, 0), fan_W=round(P_fan, 1),
               trips=trips, wall_s=round(time.time() - t0), audit_kWh={k: round(v / 3.6e6, 3) for k, v in AUD.items()},
               final_moist_p95_pct=round(100 * float(np.percentile(Xc, 95)), 2), lumps_over_3pct=int((Xc > 0.03).sum()),
               hz_mean=round(float(np.mean(hz_log)), 1) if INV and hz_log else None, hz_min=round(float(min(hz_log)), 1) if INV and hz_log else None, oil_n=_oil_n)
    return (res, log) if trace else res
