"""Front-wheel braking sim: bicycle + wheel + tire slip + flywheel trigger + latch release."""
import math, sys

g = 9.81
M = 85.0          # rider + bike, kg
L = 1.05          # wheelbase, m
Lf = 0.63         # CoM to front contact (horizontal), m
Lr = L - Lf       # CoM to rear contact
h = 1.00          # CoM height, m
R = 0.34          # tire radius, m
Iw = 0.12         # front wheel inertia, kg m^2

SURF = {"dry": 0.90, "wet": 0.60, "gravel": 0.40, "ice": 0.15}

def mu(slip, D):
    # Pacejka-like: peak near 10-15% slip, falls to ~0.8 D at full lock
    B, C, E = 10.0, 1.9, 0.97
    x = B * slip
    return D * math.sin(C * math.atan(x - E * (x - math.atan(x))))

def run(surface, v0_kmh=25.0, Tmax=250.0, grab=0.15, abs_on=True,
        G=5.0, If=1.6e-5, Tpre=3.5e-3, k_spring=None, theta_trip=0.15,
        tau_rel=0.005, tau_app=0.025, resid=0.15, relatch='angle', knee=0.0, dt=2e-5, tend=6.0, verbose=False,
        trace_every=None):
    D = SURF[surface]
    v = v0_kmh / 3.6
    w = v / R
    wf = G * w          # flywheel speed
    th = 0.0            # flywheel overrun angle (rad) relative to drive
    latched = True
    recovering = False
    flip_t = 0.0
    cur_lock = 0.0; max_lock = 0.0
    Tb_act = 0.0        # actual brake torque (lagged)
    t = 0.0; x = 0.0
    trips = 0; lock_time = 0.0; flip = False; min_Nr = 1e9
    max_alpha_normal = 0.0
    trace = []
    alpha_th = Tpre / (If * G)
    if k_spring is None:
        k_spring = Tpre / 3.0    # soft torsion spring: torque ~constant over trip angle
    while t < tend and v > 0.05:
        Tcmd = Tmax * min(1.0, t / grab)
        # actuator: latched -> full command; released -> residual
        target = Tcmd if (latched or not abs_on) else Tcmd * resid
        if target > Tb_act:
            tau = tau_app if recovering else 0.02   # 0.02 s = rider/cable lag in normal braking
        else:
            tau = tau_rel if not latched else 0.02
        if recovering and Tb_act >= 0.98 * target: recovering = False
        Tb_act += (target - Tb_act) * dt / tau
        # tire
        slip = max(0.0, min(1.0, (v - w * R) / max(v, 0.1)))
        m_ = mu(slip, D)
        # exact load transfer: Nf = M g Lr/L + M a h/L with a = m_ Nf / M
        den = 1.0 - m_ * h / L
        Nf = M * g * Lr / L / den if den > 0 else 1e9
        Nr = M * g - Nf
        if Nr < 0:            # rear wheel lifts: pitch-over (endo) — cap at all weight on front
            Nf = M * g
        Fx = m_ * Nf
        min_Nr = min(min_Nr, Nr)
        if Nr < 0:
            flip_t += dt
            if flip_t > 0.15: flip = True
        else:
            flip_t = 0.0
        a = Fx / M
        # wheel: tire torque spins it up, brake torque slows it (only while rotating)
        Tt = Fx * R
        if w <= 0 and Tb_act >= Tt:
            w = 0.0; alpha = 0.0
        else:
            alpha = (Tt - Tb_act) / Iw
        w = max(0.0, w + alpha * dt)
        # flywheel coupling: drive angle psi = G*phi_w; flywheel lags/overruns by th
        # spring torque on flywheel opposing overrun: preload once th>0
        drive_rate = G * w
        if th <= 0.0:
            # coupled: flywheel follows if required torque below preload
            req = If * G * alpha            # torque needed to follow (negative when decel)
            if -req <= Tpre:
                wf = drive_rate; th = 0.0
            else:
                wf = max(0.0, wf + (-Tpre / If) * dt)
                th += (wf - drive_rate) * dt
        else:
            Ts = Tpre + k_spring * th
            wf = max(0.0, wf + (-Ts / If) * dt)   # one-way: flywheel never reverses
            th += (wf - drive_rate) * dt
            if th <= 0.0:
                th = 0.0; wf = drive_rate
        if abs_on:
            if latched and th >= theta_trip:
                latched = False; trips += 1
            elif (not latched) and ((relatch == 'angle' and th <= 0.0) or (relatch == 'speed' and drive_rate >= wf and w > 0)):
                latched = True; recovering = True
                Tb_act = max(Tb_act, knee * Tcmd)   # fast pad take-up, then damped build
        if latched and abs_on is not None:
            max_alpha_normal = max(max_alpha_normal, -alpha * R / g if latched else 0)
        if slip > 0.95:
            lock_time += dt; cur_lock += dt; max_lock = max(max_lock, cur_lock)
        else:
            cur_lock = 0.0
        v = max(0.0, v - a * dt)
        x += v * dt
        t += dt
        if trace_every and int(t / dt) % trace_every == 0:
            trace.append((round(t, 4), round(v * 3.6, 2), round(w * R * 3.6, 2), round(Tb_act, 1), latched, round(slip, 3), round(th, 3), round(Nr, 0)))
    return dict(surface=surface, abs=abs_on, dist=round(x, 2), time=round(t, 2), trips=trips,
                lock_time=round(lock_time, 3), max_lock=round(max_lock, 3), flip=flip, min_Nr=round(min_Nr, 0),
                alpha_th_g=round(alpha_th * R / g, 2), trace=trace)

if __name__ == "__main__":
    for s in SURF:
        for a in (False, True):
            r = run(s, abs_on=a)
            r.pop("trace")
            print(r)
