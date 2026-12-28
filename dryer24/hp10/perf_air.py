"""M4 송풍·공기 경로 성능 검토: 단면적 기반 요소별 압력손실 + 전곡형 팬 곡선 교점.

손실 계수는 Idelchik (Handbook of Hydraulic Resistance, 3판) 의 대표값을 썼고, 코일은 Wang et al.
(2000, 평판 핀 공기측 마찰 계수) 상관식, 젖은 증발기는 1.4배 보정. 팬은 공급사 곡선이 없어서
전곡형(시로코) 무차원 곡선 ψ(φ) 을 썼다 (Eck, Fans 1973 의 FC 날개 대표 곡선을 2차식으로 근사).
실행: python3 perf_air.py -> out/perf_air.json, out/perf_air.png
"""
import math, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *

RHO = 1.07            # 50 C 공기
MU = 1.95e-5
Q0 = 300 / 3600       # 설계 풍량 m3/s

def dyn(v):
    return 0.5 * RHO * v * v

def n_rear_holes():
    return sum(int(2 * math.pi * rr / DRUM_HOLE_P) for rr in DRUM_HOLE_R)

def wang_f(Re_Dc, Fp, Dc, N, Pl, Pt):
    """Wang, Chi, Chang (2000) 평판 핀 마찰 계수 (N>=2)."""
    F1 = -0.764 + 0.739 * Pt / Pl + 0.177 * Fp / Dc - 0.00758 / N
    F2 = -15.689 + 64.021 / math.log(Re_Dc)
    F3 = 1.696 - 15.695 / math.log(Re_Dc)
    return 0.0267 * Re_Dc ** F1 * (Pt / Pl) ** F2 * (Fp / Dc) ** F3

def coil_dp(c, Q, wet=False):
    face = (FIN_X[1] - FIN_X[0]) * 1e-3 * (COIL_Z[1] - COIL_Z[0]) * 1e-3
    Fp, Dc, tf = c["fin"] * 1e-3, 7.2e-3, 0.11e-3
    Pt = c["pitch_z"] * 1e-3; Pl = c["depth"] / c["rows"] * 1e-3
    sigma = (Pt - Dc) * (Fp - tf) / (Pt * Fp)
    vmax = Q / face / sigma
    Re = RHO * vmax * Dc / MU
    f = wang_f(Re, Fp, Dc, c["rows"], Pl, Pt)
    # 전체 면적 / 최소 유로 면적
    A_fin = 2 * (Pt * Pl * c["rows"] - math.pi * Dc ** 2 / 4 * c["rows"]) / Fp
    A_tube = math.pi * Dc * (1 - tf / Fp) * c["rows"]
    Ao_Ac = (A_fin + A_tube) / (Pt * (1 - tf / Fp) - Dc * (1 - tf / Fp)) / 1.0
    dp = f * Ao_Ac * dyn(vmax) / 1.0
    if wet:
        dp *= 1.4
    return dp, Q / face, vmax

def system(Q, lint=0.0, sponge_clog=0.0, laundry=True):
    """요소별 손실 [Pa]. lint: 린트필터 막힘 비율 0~0.9, sponge_clog: 플린스 스펀지 막힘."""
    el = {}
    n_h = n_rear_holes(); A_h = n_h * math.pi * 0.003 ** 2
    el["드럼 뒷판 구멍 Ø6 x %d" % n_h] = dyn(Q / A_h / 0.62)
    A_b = 12 * math.pi * 0.028 ** 2
    el["뒤 칸막이 구멍 Ø56 x 12"] = dyn(Q / A_b / 0.62)
    A_ann = math.pi * (0.25 ** 2 - 0.063 ** 2)
    el["환형 플레넘 분배"] = 1.0 * dyn(Q / A_ann)
    A_r = (RISER[1] - RISER[0] - 6) * 1e-3 * (RISER[3] - RISER[2] - 6) * 1e-3
    el["세움관 + 90° 꺾임 2회 (안내 날개)"] = (0.3 + 2 * 0.35) * dyn(Q / A_r)
    A_th = (FAN_OUT[1] - FAN_OUT[0]) * 1e-3 * 0.080
    el["팬 목 -> 확산부 급확대"] = (1 - A_th / (0.122 * 0.080)) ** 2 * dyn(Q / A_th)
    el["드럼 속 빨래"] = 45.0 if laundry else 10.0
    A_lf = 2 * 0.290 * 0.070 + 0.290 * 0.020
    sig = 0.37 * (1 - lint)
    Kscr = 1.3 * (1 - sig) + (1 / sig - 1) ** 2
    el["린트필터 #80 (막힘 %.0f %%)" % (lint * 100)] = Kscr * dyn(Q / A_lf)
    A_lh = (LINT[1] - LINT[0] - 5) * 1e-3 * (91 - 61.5 - 5) * 1e-3
    el["린트 하우징 하강 + 꺾임"] = 1.2 * dyn(Q / A_lh)
    A_in = (LINT[1] - LINT[0] - 20) * 1e-3 * 0.028
    el["모듈 입구 급확대"] = 1.0 * dyn(Q / A_in)
    A_sp = 0.270 * 0.193 * (1 - sponge_clog)
    el["플린스 스펀지 20 ppi (막힘 %.0f %%)" % (sponge_clog * 100)] = 3.2e3 * 0.010 * (Q / A_sp) + 0.5 * dyn(Q / A_sp) * 8
    el["증발기 (젖음)"] = coil_dp(EVAP, Q, wet=True)[0]
    el["응축기"] = coil_dp(COND, Q)[0]
    el["뒤 플레넘 -> 팬 흡입 Ø118"] = 0.5 * dyn(Q / (math.pi * 0.059 ** 2))
    return el

# ------------------------------------------------------------------ 팬
D2, B2 = 0.170, 0.080
def fan_dp(Q, rpm):
    u2 = math.pi * D2 * rpm / 60
    phi = Q / (math.pi / 4 * D2 ** 2 * u2)
    psi = 2.45 - 1.6 * phi - 6.0 * phi ** 2       # FC 날개 전압 계수 (차단점 2.45)
    return max(psi, 0) * dyn(u2), phi, psi

def fan_eff(phi):
    return max(0.15, 0.58 - 9.0 * (phi - 0.20) ** 2)

def operate(rpm, **kw):
    lo, hi = 0.005, 0.2
    for _ in range(60):
        q = (lo + hi) / 2
        if fan_dp(q, rpm)[0] > sum(system(q, **kw).values()):
            lo = q
        else:
            hi = q
    dp, phi, psi = fan_dp(q, rpm)
    eta = fan_eff(phi)
    return dict(rpm=rpm, Q_m3h=round(q * 3600, 1), dp_Pa=round(dp, 1), phi=round(phi, 3), psi=round(psi, 2),
                eta_fan=round(eta, 2), shaft_W=round(q * dp / eta, 1), elec_W=round(q * dp / eta / 0.78, 1))

def rpm_for(Qt, **kw):
    lo, hi = 800, 6000
    for _ in range(50):
        r = (lo + hi) / 2
        if operate(r, **kw)["Q_m3h"] < Qt * 3600:
            lo = r
        else:
            hi = r
    return operate(hi, **kw)

if __name__ == "__main__":
    el = system(Q0)
    ev = coil_dp(EVAP, Q0, True); co = coil_dp(COND, Q0)
    nominal = rpm_for(Q0)
    res = dict(Q_design_m3h=300, elements={k: round(v, 1) for k, v in el.items()}, total_Pa=round(sum(el.values()), 1),
               evap_face_ms=round(ev[1], 2), evap_vmax_ms=round(ev[2], 2), cond_vmax_ms=round(co[2], 2),
               velocities=dict(lint_housing=round(Q0 / ((LINT[1] - LINT[0] - 5) * 1e-3 * 24.5e-3), 1),
                               riser=round(Q0 / ((RISER[1] - RISER[0] - 6) * 1e-3 * (RISER[3] - RISER[2] - 6) * 1e-3), 1),
                               fan_throat=round(Q0 / ((FAN_OUT[1] - FAN_OUT[0]) * 1e-3 * 0.08), 1),
                               rear_holes=round(Q0 / (n_rear_holes() * math.pi * 0.003 ** 2), 1)),
               nominal=nominal)
    cases = {}
    for name, kw in [("깨끗한 필터", {}), ("린트 50 %", dict(lint=0.5)), ("린트 80 %", dict(lint=0.8)),
                     ("린트 80 % + 스펀지 50 %", dict(lint=0.8, sponge_clog=0.5))]:
        cases[name] = operate(nominal["rpm"], **kw)
    res["fixed_rpm_cases"] = cases
    res["max_rpm_3600_lint80"] = operate(3600, lint=0.8, sponge_clog=0.5)
    json.dump(res, open(os.path.join(OUT, "perf_air.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = ["NanumGothic", "DejaVu Sans"]
    qs = np.linspace(0.01, 0.13, 60)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for rpm in (2000, 2600, 3200, 3600):
        ax.plot(qs * 3600, [fan_dp(q, rpm)[0] for q in qs], color="#888", lw=1)
        ax.text(qs[-1] * 3600, fan_dp(qs[-1], rpm)[0], f"{rpm}", fontsize=8)
    for lab, kw, c in [("시스템 (깨끗)", {}, "#1f6feb"), ("린트 80 % + 스펀지 50 %", dict(lint=0.8, sponge_clog=0.5), "#d1242f")]:
        ax.plot(qs * 3600, [sum(system(q, **kw).values()) for q in qs], color=c, lw=2, label=lab)
    ax.axvline(300, ls=":", color="k")
    ax.set_xlabel("풍량 m³/h"); ax.set_ylabel("압력 Pa"); ax.set_ylim(0, 1600); ax.legend(); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "perf_air.png"), dpi=130)
