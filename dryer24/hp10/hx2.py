"""관 하나하나를 나눈 핀-관 열교환기 모델 + 모세관·충전량으로 닫는 R290 사이클 (hp2 형상).

열교환기: 열(row) x 단(tube) x 길이 분할(seg) 격자. 공기는 열 방향으로 지나가고, 냉매는 CAD 의 실제 회로 순서
(한 회로, 열 사이 U 벤드)대로 칸을 하나씩 지나감. 공기 쪽 입구는 앞 열 출구라서 가우스-자이델로 몇 번 되풀이.
  공기 쪽: Gray & Webb (1986) 평판 핀 j 계수 + 열 수 보정, Schmidt 핀 효율. 젖은 면은 엔탈피 퍼텐셜 (Threlkeld 식).
  냉매 쪽: 단상 Gnielinski, 증발 Gungor-Winterton (1987), 응축 Shah (1979). 2상 압력손실 Müller-Steinhagen & Heck (1986),
           U 벤드 손실 K = 0.5 (2상 균질 밀도). 냉매량: Zivi (1964) 공극률.
사이클: 압축기 (체적효율·단열효율 지도), 모세관 (등엔탈피 질량유량: 미리 맞춘 계수 x sqrt(rho*(Pc - Psat(T3)) ...)),
  미지수 Pe, Pc 두 개를 [모세관 유량 = 압축기 유량], [계 안 냉매량 = 충전량] 두 식으로 뉴턴 풀이.
물성: CoolProp 포화 물성을 미리 표로 만들어 보간 (속도), 압축 과정만 CoolProp 직접 호출.
"""
import math, numpy as np
import CoolProp.CoolProp as CP

FL = "R290"; K0 = 273.15
cp_a, cp_v, hfg0 = 1006.0, 1860.0, 2.501e6
P_atm = 101325.0

# ---------------------------------------------------------------- 포화 물성 표
_T = np.linspace(230.0, 360.0, 521)
_tab = {}
for k, (q, name) in {"P": (0, "P"), "rl": (0, "D"), "rv": (1, "D"), "hl": (0, "H"), "hv": (1, "H"),
                     "mul": (0, "V"), "muv": (1, "V"), "kl": (0, "L"), "kv": (1, "L"),
                     "cpl": (0, "C"), "cpv": (1, "C"), "sig": (0, "I")}.items():
    _tab[k] = np.array([CP.PropsSI(name, "T", t, "Q", q, FL) for t in _T])
_lnP = np.log(_tab["P"])
Pcrit = CP.PropsSI("Pcrit", FL)

def sat_T(P):            # 포화온도 [K]
    return float(np.interp(math.log(P), _lnP, _T))

def sat(P):
    T = sat_T(P)
    return {k: float(np.interp(T, _T, v)) for k, v in _tab.items()} | {"T": T}

def T_of(P, h, s=None):
    s = s or sat(P)
    if h >= s["hv"]:
        return s["T"] + (h - s["hv"]) / s["cpv"]
    if h <= s["hl"]:
        return s["T"] - (s["hl"] - h) / s["cpl"]
    return s["T"]

def quality(P, h, s=None):
    s = s or sat(P)
    return (h - s["hl"]) / (s["hv"] - s["hl"])

# ---------------------------------------------------------------- 습공기
def psat_w(Tc):
    return 610.94 * math.exp(17.625 * Tc / (Tc + 243.04))

def w_sat(Tc):
    p = min(psat_w(Tc), 0.95 * P_atm)
    return 0.622 * p / (P_atm - p)

def h_air(T, w):
    return cp_a * T + w * (hfg0 + cp_v * T)

def T_air(h, w):
    return (h - w * hfg0) / (cp_a + w * cp_v)

def dew(w):
    pv = w * P_atm / (0.622 + w)
    a = math.log(max(pv, 1.0) / 610.94)
    return 243.04 * a / (17.625 - a)

# ---------------------------------------------------------------- 형상
class Coil:
    def __init__(self, name, rows, ntube, Pt, Pl, Fp, L, Do=7.0, Di=6.5, tf=0.11, nseg=8, order="counter", kf=200.0,
                 bends_between_rows=True, ncirc=1):
        self.name, self.R, self.N, self.S = name, rows, ntube, nseg
        self.ncirc = int(ncirc)   # 12-27 성능 요청: 냉매 회로 수 (경로를 앞에서부터 같은 관 수로 나눔, 입구는 분배기 하나, 출구는 헤더에서 섞음)
        self.Pt, self.Pl, self.Fp, self.L, self.Do, self.Di, self.tf = Pt * 1e-3, Pl * 1e-3, Fp * 1e-3, L * 1e-3, Do * 1e-3, Di * 1e-3, tf * 1e-3
        self.Dc = self.Do + 2 * self.tf
        self.kf = kf
        Ls = self.L / nseg
        nfin = Ls / self.Fp
        self.Af = 2 * nfin * (self.Pt * self.Pl - math.pi * self.Dc ** 2 / 4)          # 칸 하나 핀 넓이
        self.At = math.pi * self.Dc * (Ls - nfin * self.tf)
        self.Ao = self.Af + self.At
        self.Ai = math.pi * self.Di * Ls
        self.Vi = math.pi * self.Di ** 2 / 4 * Ls
        self.Ls = Ls
        self.Aface = self.N * self.Pt * self.L
        self.sigma = (self.Fp - self.tf) * (self.Pt - self.Dc) / (self.Fp * self.Pt)
        # 냉매 경로: 공기 하류 열부터 (대향류), 단마다 위아래 지그재그, 관마다 x 방향 바뀜
        rows_order = list(range(rows))[::-1] if order == "counter" else list(range(rows))
        path = []
        for k, r in enumerate(rows_order):
            js = list(range(ntube)) if k % 2 == 0 else list(range(ntube))[::-1]
            for j in js:
                path.append((r, j))
        self.path = path
        self.ntubes = len(path)
        # Schmidt 핀 효율용 등가 반지름 (엇갈림 배열)
        X_M, X_L = self.Pt / 2, 0.5 * math.sqrt((self.Pt / 2) ** 2 + self.Pl ** 2)
        rr = self.Dc / 2
        self.re_r = 1.27 * (X_M / rr) * math.sqrt(max(X_L / X_M - 0.3, 0.01))
        self.phi = (self.re_r - 1) * (1 + 0.35 * math.log(self.re_r))
        self.rr = rr

    def h_air(self, ma, T=40.0):
        rho = 1.1; mu = 1.9e-5; Pr = 0.71
        V = ma / rho / self.Aface
        Vmax = V / self.sigma
        Re = rho * Vmax * self.Dc / mu
        s = self.Fp - self.tf
        j4 = 0.14 * Re ** -0.328 * (self.Pt / self.Pl) ** -0.502 * (s / self.Dc) ** 0.0312
        jN = j4 * (0.991 * (2.24 * Re ** -0.092 * (self.R / 4) ** -0.031) ** (0.607 * (4 - self.R)))
        h = jN * rho * Vmax * cp_a / Pr ** (2 / 3)
        return h, V, Re

    def fin_eff(self, h):
        m = math.sqrt(2 * h / (self.kf * self.tf))
        x = m * self.rr * self.phi
        ef = math.tanh(x) / x
        return 1 - self.Af / self.Ao * (1 - ef)

def h_single(G, D, mu, k, cp):
    Re = max(G * D / mu, 50.0); Pr = cp * mu / k
    if Re < 2300:
        Nu = 4.36
    else:
        f = (0.79 * math.log(Re) - 1.64) ** -2
        Nu = (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f / 8) * (Pr ** (2 / 3) - 1))
    return Nu * k / D * 1.6, Re      # 1.6 = 내면홈관 향상 계수 (마이크로핀, 보수적)

def h_evap(G, D, x, q, s):
    x = min(max(x, 0.01), 0.99)
    hl, _ = h_single(G * (1 - x), D, s["mul"], s["kl"], s["cpl"])
    hl /= 1.6
    Bo = abs(q) / max(G * (s["hv"] - s["hl"]), 1e-9)
    Xtt = ((1 - x) / x) ** 0.9 * (s["rv"] / s["rl"]) ** 0.5 * (s["mul"] / s["muv"]) ** 0.1
    E = 1 + 24000 * Bo ** 1.16 + 1.37 * (1 / Xtt) ** 0.86
    Pr_red = s["P"] / Pcrit
    M = 44.1
    hpool = 55 * Pr_red ** 0.12 * (-math.log10(Pr_red)) ** -0.55 * M ** -0.5 * max(abs(q), 100) ** 0.67
    Sf = 1 / (1 + 1.15e-6 * E ** 2 * (G * (1 - x) * D / s["mul"]) ** 1.17)
    return (E * hl + Sf * hpool) * 1.6

def h_cond(G, D, x, s):
    x = min(max(x, 0.01), 0.99)
    hlo, _ = h_single(G, D, s["mul"], s["kl"], s["cpl"])
    hlo /= 1.6
    pr = s["P"] / Pcrit
    return hlo * ((1 - x) ** 0.8 + 3.8 * x ** 0.76 * (1 - x) ** 0.04 / pr ** 0.38) * 1.6

def dpdz_tp(G, D, x, s):
    """Müller-Steinhagen & Heck 2상 마찰 구배 [Pa/m]"""
    def f(Re):
        return 64 / Re if Re < 2000 else 0.3164 * Re ** -0.25
    ReL, ReV = G * D / s["mul"], G * D / s["muv"]
    A = f(ReL) * G ** 2 / (2 * D * s["rl"])
    B = f(ReV) * G ** 2 / (2 * D * s["rv"])
    x = min(max(x, 0.0), 1.0)
    Gm = A + 2 * (B - A) * x
    return Gm * (1 - x) ** (1 / 3) + B * x ** 3

def void(x, s):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 / (1 + (1 - x) / x * (s["rv"] / s["rl"]) ** (2 / 3))

def rho_ref(P, h, s):
    x = quality(P, h, s)
    if x >= 1:
        T = T_of(P, h, s)
        return s["rv"] * s["T"] / T
    if x <= 0:
        return s["rl"] * (1 + 0.0025 * (s["hl"] - h) / s["cpl"])     # 과냉 액체 약간 무거움
    a = void(x, s)
    return a * s["rv"] + (1 - a) * s["rl"]

# ---------------------------------------------------------------- 코일 풀이 (냉매 경로를 따라 행진)
def solve_coil(c, mode, P_in, h_in, mr, Ta_in, wa_in, ma, Twall_fouling=1.0, air_maldist=None, iters=6, state=None, circ_frac=None):
    """mode 'evap' / 'cond'. 반환: P_out, h_out, 공기 출구 평균, 냉매량, 열량, 칸별 기록."""
    R, N, S = c.R, c.N, c.S
    ho, Vface, Re_a = c.h_air(ma)
    ho *= Twall_fouling
    eta_o = c.fin_eff(ho)
    mseg = ma / (N * S)
    wt = np.ones((N, S)) if air_maldist is None else air_maldist
    nc = max(1, getattr(c, "ncirc", 1))
    cf = [1.0 / nc] * nc if circ_frac is None else [f / sum(circ_frac) for f in circ_frac]   # 회로별 유량 몫 (막힘 진단: 0 에 가깝게)
    per = len(c.path) // nc
    G0 = mr / (math.pi * c.Di ** 2 / 4)
    # 공기 칸 상태 (열 입구) 초기값
    if state is None:
        Ta = np.full((R + 1, N, S), Ta_in); wa = np.full((R + 1, N, S), wa_in)
    else:
        Ta, wa = state
        Ta[0] = Ta_in; wa[0] = wa_in
    for it in range(iters):
        P, h = P_in, h_in
        M = 0.0; Q = 0.0; cond_w = 0.0
        Twall_max = -99
        outs = []
        for ti, (r, j) in enumerate(c.path):
            ci = min(ti // per, nc - 1)
            if ti % per == 0 and ti // per < nc:
                if ti > 0: outs.append((P, h))
                P, h = P_in, h_in
            mrc = max(mr * cf[ci], 1e-6); G = G0 * cf[ci] if cf[ci] > 1e-6 else G0 * 1e-6
            ks = range(S) if ti % 2 == 0 else range(S - 1, -1, -1)
            for k in ks:
                s = sat(P)
                x = quality(P, h, s)
                Tr = T_of(P, h, s) - K0
                ma_k = mseg * wt[j, k]
                Ti, wi = Ta[r, j, k], wa[r, j, k]
                hoA = eta_o * ho * c.Ao
                if 0 < x < 1:
                    q_guess = abs(Ti - Tr) * 0.5 * hoA / c.Ai
                    hi = h_evap(G, c.Di, x, q_guess, s) if mode == "evap" else h_cond(G, c.Di, x, s)
                else:
                    hi, _ = h_single(G, c.Di, s["muv"] if x >= 1 else s["mul"], s["kv"] if x >= 1 else s["kl"],
                                     s["cpv"] if x >= 1 else s["cpl"])
                hiA = hi * c.Ai
                UA = 1 / (1 / hoA + 1 / hiA)
                Ca = ma_k * (cp_a + wi * cp_v)
                eps = 1 - math.exp(-UA / Ca)
                Qd = eps * Ca * (Ti - Tr)                       # 공기 -> 냉매 (+)
                Tw = Tr + Qd / hiA
                if mode == "evap" and Tw < dew(wi):
                    # 젖은 면: 엔탈피 퍼텐셜
                    bw = (h_air(Tw + 0.5, w_sat(Tw + 0.5)) - h_air(Tw - 0.5, w_sat(Tw - 0.5)))
                    UAh = 1 / (cp_a / hoA + bw / hiA)
                    epsh = 1 - math.exp(-UAh / ma_k)
                    hai = h_air(Ti, wi)
                    hs_r = h_air(Tr, w_sat(Tr))
                    Qw = max(epsh * ma_k * (hai - hs_r), Qd)
                    hao = hai - Qw / ma_k
                    Tw = Tr + Qw / hiA
                    ws = w_sat(Tw)
                    fr = (hai - hao) / max(hai - h_air(Tw, ws), 1.0)
                    fr = min(max(fr, 0.0), 1.0)
                    wo = max(wi - fr * (wi - ws), ws)
                    To = T_air(hao, wo)
                    if To < dew(wo):
                        wo = w_sat(To)
                    Qk = Qw
                    cond_w += ma_k * (wi - wo)
                else:
                    To = Ti - Qd / Ca; wo = wi; Qk = Qd
                Ta[r + 1, j, k] = To; wa[r + 1, j, k] = wo
                Twall_max = max(Twall_max, Tw)
                # 냉매 쪽
                dh = Qk / mrc
                rho = rho_ref(P, h, s)
                M += rho * c.Vi
                if 0 < x < 1:
                    dP = dpdz_tp(G, c.Di, x, s) * c.Ls
                else:
                    rr = s["rv"] if x >= 1 else s["rl"]; mu = s["muv"] if x >= 1 else s["mul"]
                    Re = G * c.Di / mu
                    f = 0.3164 * max(Re, 3000) ** -0.25
                    dP = f * c.Ls / c.Di * G ** 2 / (2 * rr)
                h += dh; P -= dP; Q += Qk
            # U 벤드 (관 끝마다)
            if ti < len(c.path) - 1 and (ti + 1) % per != 0:
                s = sat(P); x = quality(P, h, s)
                rhom = 1 / (min(max(x, 0), 1) / s["rv"] + (1 - min(max(x, 0), 1)) / s["rl"])
                P -= 0.5 * G ** 2 / (2 * rhom) * (1.6 if 0 < x < 1 else 1.0)
                M += rho_ref(P, h, s) * math.pi * c.Di ** 2 / 4 * 0.035
        outs.append((P, h))
        if nc > 1:   # 헤더에서 섞음: 엔탈피는 유량 가중, 압력은 유량 가중 평균 (회로 압력 손실 차이는 작다고 봄)
            P = sum(cf[i] * outs[i][0] for i in range(nc)); h = sum(cf[i] * outs[i][1] for i in range(nc))
    # 공기 출구 평균 (질량 가중)
    wts = wt / wt.sum()
    To = float((Ta[R] * wts).sum()); wo = float((wa[R] * wts).sum())
    return dict(P_out=P, h_out=h, Ta_out=To, wa_out=wo, M=M, Q=Q, cond_w=cond_w, ho=ho, eta_o=eta_o, Vface=Vface,
                Re_a=Re_a, Twall_max=Twall_max, grid=(Ta, wa))

# ---------------------------------------------------------------- 압축기, 모세관, 배관
class Comp:
    """정속 로터리. Vd [cc], 체적효율·단열효율은 압력비 함수 (가정용 R290 로터리 카탈로그 경향에 맞춘 형태)."""
    def __init__(self, Vd=9.5, rpm=2880, Vshell_free=0.55e-3, oil_kg=0.16):
        self.Vd, self.n, self.Vf, self.oil = Vd * 1e-6, rpm / 60, Vshell_free, oil_kg
        self.em0 = 0.88          # 유도전동기 0.88, 인버터 BLDC 0.93 (12-24)
        self.inverter = False

    def run(self, Pe, Pc, h1, s_e, volt=230.0):
        n = self.n if self.inverter else self.n * (1 - 0.02 * (230 - volt) / 30)        # 유도전동기 슬립 (인버터는 지령 회전수 그대로)
        x1 = quality(Pe, h1, s_e)
        PR = Pc / Pe
        ev = max(0.98 - 0.045 * PR, 0.3)
        if x1 >= 1:
            T1 = T_of(Pe, h1, s_e); rho1 = s_e["rv"] * s_e["T"] / T1
            hs = h1
        else:
            rho1 = s_e["rv"]; hs = s_e["hv"]                  # 어큐뮬레이터가 액을 거름, 기름 구멍으로 조금씩
        m_vap = ev * rho1 * self.Vd * n
        m = m_vap / max(x1, 0.85) if x1 < 1 else m_vap
        # 단열 압축 (CoolProp)
        try:
            T1k = T_of(Pe, hs, s_e)
            s1 = CP.PropsSI("S", "P", Pe, "H", hs, FL)
            h2s = CP.PropsSI("H", "P", Pc, "S", s1, FL)
        except Exception:
            h2s = hs + 1.2e5
        eis = max(0.70 - 0.012 * (PR - 3.0) ** 2, 0.45)
        em = self.em0 - (0 if self.inverter else 0.015 * abs(volt - 230) / 23)
        Wsh = m * (h2s - hs) / eis
        h_mix = (m_vap * hs + (m - m_vap) * s_e["hl"]) / m if x1 < 1 else hs
        Wel = Wsh / em
        Qloss = 0.08 * Wel                                     # 쉘 방열 (흡입 가스가 모터 냉각 후)
        h2 = h_mix + (Wel - Qloss) / m
        return dict(m=m, Wel=Wel, Wsh=Wsh, h2=h2, ev=ev, eis=eis, PR=PR, x1=x1)

def m_cap(Pc, h3, Pe, Ccap):
    """모세관 질량유량. 액 쪽 과냉이 클수록 늘고, 2상 입구면 급히 줆 (Wolf & Pate 계열 경향을 단순화)."""
    s = sat(Pc)
    x3 = quality(Pc, h3, s)
    T3 = T_of(Pc, h3, s)
    if x3 <= 0:
        Pfl = float(np.exp(np.interp(T3, _T, _lnP)))       # 액이 처음 끓는 압력
        dP = (Pc - Pfl) + 0.32 * (Pfl - Pe)                  # 액 구간 + 2상 구간 기여
        rho = s["rl"]
    else:
        rho = 1 / (x3 / s["rv"] + (1 - x3) / s["rl"])
        dP = 0.32 * (Pc - Pe) * (1 - x3) ** 1.5
    return Ccap * math.sqrt(max(rho * dP, 0.0))

LINES = dict(  # 길이 [m], 안지름 [m] (CAD 배관 경로에서 잰 길이에 여유 10 %)
    discharge=(0.95, 4.75e-3), cond_to_aux=(0.85, 4.75e-3), aux_to_drier=(0.55, 4.75e-3), drier_vol=(1, 0),
    suction=(0.75, 7.9e-3), evap_header=(0.25, 6.5e-3))
V_DRIER_FREE = 18e-6       # 필터 드라이어 빈 부피 (분자체 15 g 사이)

# ---------------------------------------------------------------- 모세관 (균질 2상, 단열, 막힘 흐름까지 행진)
def _mu_tp(x, s):
    return 1 / (x / s["muv"] + (1 - x) / s["mul"])

def _fric(Re, D, eps=1.5e-6):
    A = (2.457 * math.log(1 / ((7 / Re) ** 0.9 + 0.27 * eps / D))) ** 16
    B = (37530 / Re) ** 16
    return 8 * ((8 / Re) ** 12 + 1 / (A + B) ** 1.5) ** (1 / 12)      # Churchill (Darcy)

def cap_length(G, Pc, h3, Pe, D, nstep=60):
    """질량속도 G 로 흘렸을 때 Pe 에 닿거나 막힘(choke)이 생길 때까지 필요한 길이 [m] 와 막힘 여부."""
    s = sat(Pc)
    T3 = T_of(Pc, h3, s)
    L = 0.0
    if h3 < s["hl"]:
        Pfl = float(np.exp(np.interp(T3, _T, _lnP)))
        Pfl = max(Pfl, Pe)
        Re = G * D / s["mul"]
        f = _fric(Re, D)
        L += (Pc - Pfl) / (f * G ** 2 / (2 * D * s["rl"]))
        P0 = Pfl
    else:
        P0 = Pc
    if P0 <= Pe:
        return L, False
    Ps = np.linspace(P0, Pe, nstep + 1)
    def v_at(P):
        ss = sat(P)
        x = min(max((h3 - ss["hl"]) / (ss["hv"] - ss["hl"]), 0.0), 1.0)
        return x / ss["rv"] + (1 - x) / ss["rl"], x, ss
    v0, x0, s0 = v_at(P0)
    for i in range(nstep):
        Pa, Pb = Ps[i], Ps[i + 1]
        vb, xb, sb = v_at(Pb)
        dv_dP = (vb - v0) / (Pb - Pa)
        acc = 1 + G ** 2 * dv_dP
        if acc <= 0:
            return L, True                      # 막힘: 여기서 더 내려갈 수 없음 -> 끝단 압력 > Pe
        vm = 0.5 * (v0 + vb); xm = 0.5 * (x0 + xb)
        Re = G * D / _mu_tp(xm, sb)
        f = _fric(Re, D)
        dz = -(Pb - Pa) * acc / (f * G ** 2 * vm / (2 * D))
        L += dz
        v0, x0 = vb, xb
    return L, False

def m_cap_hom(Pc, h3, Pe, D, Lcap):
    """길이 Lcap, 안지름 D 모세관의 질량유량 [kg/s] (막힘 고려). 이분법."""
    A = math.pi * D ** 2 / 4
    lo, hi = 200.0, 30000.0
    for _ in range(40):
        G = math.sqrt(lo * hi)
        L, ch = cap_length(G, Pc, h3, Pe, D)
        if L > Lcap:          # 이 유량이면 관이 남음 -> 더 많이 흐름
            lo = G
        else:
            hi = G
        if hi / lo < 1.002:
            break
    return math.sqrt(lo * hi) * A
