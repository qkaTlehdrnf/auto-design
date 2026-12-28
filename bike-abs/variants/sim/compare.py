"""대안 형상 비교 시뮬레이션 (뒷바퀴, 1D, dt=2e-5 s).
감지부: 플라이휠 오버런(V1 톱니/V2 볼 램프/V3 롤러 구동) 또는 홀 센서 펄스(V6).
해제부: 케이블 앵커(V1~V3), 유압 릴리프(V4), 림 누들(V5), 서보(V6).
python3 compare.py  -> compare.json"""
import math, json, random
g = 9.81; M = 85.0; L = 1.05; Lr = 0.42; Lf = L - Lr; h = 1.0; R = 0.34; Iw = 0.12
SURF = {"dry": 0.90, "wet": 0.60, "gravel": 0.40, "ice": 0.15}

def mu(s, D):
    B, C, E = 10.0, 1.9, 0.97; x = B * s
    return D * math.sin(C * math.atan(x - E * (x - math.atan(x))))

def ramp_factor(mu_r, tan_a=1.0):
    return (tan_a + mu_r) / (1 - mu_r * tan_a)

def a_th_saw(mu_r):            # 기준안: 45° 톱니, mu=0.10에서 1.0 g로 맞춤
    return 1.0 * ramp_factor(mu_r) / ramp_factor(0.10)

def a_th_ball(mu_roll):        # V2: 볼 램프 (각도 tan=1.222 → 같은 예압으로 1.0 g), 구름 마찰
    t = ramp_factor(0.10)
    return 1.0 * ramp_factor(mu_roll, t) / ramp_factor(0.0, t)

def run(surface="wet", v0=25.0, Tr=150.0, Tf=0.0, grab=0.15, det="fly", a_th=1.0,
        If=8.52e-5, G=10.0, Is=1.2e-6, theta_trip=0.04, tau_rel=0.005, tau_app=0.25, knee=0.3,
        roller=None, pulses=None, servo_tau=0.04, servo_dead=0.01, airborne=None, abs_on=True,
        brake_lag=0.02, dt=2e-5, tend=15.0):
    """roller=dict(mu_c, Np, r) 이면 V3 마찰 구동. pulses=N 이면 V6 전자식(펄스 N/회전)."""
    D = SURF[surface]; v = v0 / 3.6; w = v / R
    Tpre = a_th * g / R * If * G
    ws = G * w; wf = ws; th = 0.0
    latched = True; rec = False; Tb = 0.0; x = 0.0; t = 0.0
    trips = 0; cur = 0.0; max_lock = 0.0; flip = False; ft = 0.0; roll_slip_t = 0.0
    phi = 0.0; last_pulse = None; per = []; e_rel = False; e_t = -1; servo = 0.0  # 전자식 상태
    while v > 0.05 and t < tend:
        Tcmd = Tr * min(1.0, t / grab)
        # ---------- 해제 상태 → 목표 토크
        if det == "elec":
            target = Tcmd * (1 - servo)
        else:
            target = Tcmd if (latched or not abs_on) else 0.0
        if target > Tb:
            tau = tau_app if rec else brake_lag
        else:
            tau = tau_rel if (not latched and det != "elec") else (servo_tau if det == "elec" and e_rel else brake_lag)
        Tb += (target - Tb) * dt / tau
        if rec and Tb >= 0.98 * target: rec = False
        # ---------- 타이어/하중 (앞브레이크 Tf는 잠기지 않는 정상 제동)
        slip = max(0.0, min(1.0, (v - w * R) / max(v, 0.1)))
        mt = mu(slip, D)
        Ff = min(Tf * min(1.0, t / grab) / R, D * M * g * 0.9)
        Nr = (M * g * Lf / L - Ff * h / L) / (1 + mt * h / L)
        if Nr < 0: Nr = 0.0; ft += dt; flip = flip or ft > 0.15
        else: ft = 0.0
        if airborne and airborne[0] <= t < airborne[1]: Nr = 0.0
        Fx = mt * Nr
        if w <= 0 and Tb >= Fx * R: w = 0.0; alpha = 0.0
        else: alpha = (Fx * R - Tb) / Iw
        w = max(0.0, w + alpha * dt)
        # ---------- 감지
        if det == "fly":
            if roller is None:
                ws_new = G * w; acc_s = (ws_new - ws) / dt; ws = ws_new
            else:
                # 마찰 구동: 붙어 있으려면 필요한 토크가 마찰 한계 이하여야 함
                acc_need = G * alpha
                Tfw = (If * acc_need if th <= 0 and -If * acc_need <= Tpre else -(Tpre if th <= 0 else Tpre + Tpre / 3 * th))
                Treq = Is * acc_need + (If * acc_need if (th <= 0 and -If * acc_need <= Tpre) else -(Tpre + Tpre / 3 * max(th, 0)))
                Np = 0.0 if (airborne and airborne[0] <= t < airborne[1]) else roller["Np"]
                Tmaxc = roller["mu_c"] * Np * roller["r"]
                vrel = w * R - ws * roller["r"] * R / R / (roller["r"] / (R / G)) if False else G * w - ws
                if abs(vrel) < 0.5 and abs(Treq) <= Tmaxc:
                    ws = G * w; acc_s = acc_need
                else:
                    roll_slip_t += dt
                    Tc = math.copysign(Tmaxc, vrel) if abs(vrel) > 1e-9 else 0.0
                    fw_on = th <= 0
                    Ieff = Is + (If if fw_on else 0.0)
                    Tfwd = 0.0 if fw_on else (Tpre + Tpre / 3 * th)
                    acc_s = (Tc + Tfwd) / Ieff
                    ws = max(0.0, ws + acc_s * dt)
            # 플라이휠 (한 방향, 램프 예압)
            if th <= 0.0:
                if -If * acc_s <= Tpre: wf = ws; th = 0.0
                else:
                    wf = max(0.0, wf - Tpre / If * dt); th += (wf - ws) * dt
            else:
                Ts = Tpre + Tpre / 3 * th
                wf = max(0.0, wf - Ts / If * dt); th += (wf - ws) * dt
                if th <= 0: th = 0.0; wf = ws
            if abs_on:
                if latched and th >= theta_trip: latched = False; trips += 1
                elif not latched and th <= 0.0:
                    latched = True; rec = True; Tb = max(Tb, knee * Tcmd) if False else Tb
        else:  # 전자식: 펄스 간격으로 속도, 연속 두 속도로 감속도
            phi += w * dt
            step = 2 * math.pi / pulses
            if phi >= step:
                phi -= step
                if last_pulse is not None:
                    per.append(t - last_pulse)
                last_pulse = t
                if len(per) >= 2:
                    w1 = step / per[-2]; w2 = step / per[-1]
                    dec = (w1 - w2) / ((per[-1] + per[-2]) / 2) * R / g
                    if abs_on and not e_rel and dec > a_th: e_rel = True; trips += 1; e_t = t
                    elif e_rel and dec < 0.0 and t - e_t > 0.03: e_rel = False; rec = True
            # 펄스가 끊기면(바퀴 멈춤) 마지막 주기의 2배를 넘기면 잠김으로 보고 해제
            if abs_on and last_pulse is not None and len(per) >= 1 and not e_rel and t - last_pulse > 2 * per[-1] and t - last_pulse > 0.02:
                e_rel = True; trips += 1; e_t = t
            tgt_s = 1.0 if e_rel else 0.0
            if t - e_t > servo_dead or not e_rel: servo += (tgt_s - servo) * dt / servo_tau
        v = max(0.0, v - (Fx + Ff) / M * dt); x += v * dt; t += dt
        if slip > 0.8: cur += dt; max_lock = max(max_lock, cur)
        else: cur = 0.0
    return dict(dist=round(x, 2), time=round(t, 2), trips=trips, max_lock=round(max_lock, 3), flip=flip,
                roller_slip_s=round(roll_slip_t, 3))

if __name__ == "__main__":
    out = {}
    # 1) 작동점 흩어짐: 마찰계수 분포(톱니 0.05~0.25, 볼 구름 0.002~0.01)
    random.seed(1)
    saw = [a_th_saw(random.uniform(0.05, 0.25)) for _ in range(2000)]
    ball = [a_th_ball(random.uniform(0.002, 0.01)) for _ in range(2000)]
    out["threshold"] = dict(saw_min=round(min(saw), 2), saw_max=round(max(saw), 2), ball_min=round(min(ball), 2), ball_max=round(max(ball), 2),
                            saw_curve=[(m, round(a_th_saw(m), 3)) for m in (0.05, 0.1, 0.15, 0.2, 0.25)],
                            ball_curve=[(m, round(a_th_ball(m), 3)) for m in (0.0, 0.005, 0.01, 0.02)])
    print(out["threshold"], flush=True)
    # 2) 노면별 성능: 각 형상
    V = {
        "V1 톱니 램프(기준)": dict(det="fly", a_th=1.0),
        "V1 톱니, 마찰 0.25(때 낀 상태)": dict(det="fly", a_th=a_th_saw(0.25)),
        "V2 볼 램프": dict(det="fly", a_th=a_th_ball(0.006)),
        "V3 롤러 마른 옆면": dict(det="fly", If=2.3e-5, G=42.5, Is=3e-7, roller=dict(mu_c=0.8, Np=15, r=0.008)),
        "V3 롤러 젖은 옆면": dict(det="fly", If=2.3e-5, G=42.5, Is=3e-7, roller=dict(mu_c=0.35, Np=15, r=0.008)),
        "V3 롤러 진흙": dict(det="fly", If=2.3e-5, G=42.5, Is=3e-7, roller=dict(mu_c=0.15, Np=15, r=0.008)),
        "V3 롤러 진흙, 30 N": dict(det="fly", If=2.3e-5, G=42.5, Is=3e-7, roller=dict(mu_c=0.15, Np=30, r=0.008)),
        "V4 유압 릴리프": dict(det="fly", tau_rel=0.001),
        "V6 전자식 12펄스": dict(det="elec", pulses=12),
        "V6 전자식 36펄스": dict(det="elec", pulses=36),
        "V6 전자식 36펄스, 빠른 서보": dict(det="elec", pulses=36, servo_tau=0.015, servo_dead=0.005),
    }
    res = {}
    for name, kw in V.items():
        row = {}
        for s in SURF:
            row[s] = run(s, Tr=150, **kw)
            row[s + "+앞"] = run(s, Tr=150, Tf=60, **kw)
        row["오작동 마른 50 N·m"] = run("dry", Tr=50, **kw)["trips"]
        row["점프 0.15 s"] = run("dry", Tr=150, airborne=(0.5, 0.65), **kw)
        res[name] = row
        print(name, {k: (v if isinstance(v, int) else (v["dist"], v["max_lock"], v["trips"])) for k, v in row.items()}, flush=True)
    # V5 림: 젖은 림은 패드 마찰 0.5→0.2 (최대 토크 40%), 케이블·하우징 길어 해제 느림
    rim = {}
    for s in SURF:
        Tr = 150 * (0.4 if s != "dry" else 1.0)
        rim[s] = run(s, Tr=Tr, det="fly", tau_rel=0.008)
        rim[s + " ABS 없음"] = run(s, Tr=Tr, det="fly", abs_on=False)
    res["V5 림(젖으면 패드 마찰 40%)"] = rim
    print("V5", {k: (v["dist"], v["max_lock"], v["trips"]) for k, v in rim.items()})
    base = {s: run(s, Tr=150, abs_on=False) for s in SURF}
    base.update({s + "+앞": run(s, Tr=150, Tf=60, abs_on=False) for s in SURF})
    res["ABS 없음"] = base
    print("none", {k: (v["dist"], v["max_lock"]) for k, v in base.items()})
    out["perf"] = res
    json.dump(out, open("compare.json", "w"), ensure_ascii=False, indent=1)
