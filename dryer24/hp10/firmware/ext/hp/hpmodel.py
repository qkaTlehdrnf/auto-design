"""R290 히트펌프 + 닫힌 공기 순환 모델 (준정상 냉매 사이클 + 동적 빨래/공기).

냉매 사이클 (CoolProp R290):
  압축기: 행정체적 Vd, 회전수 n, 체적효율 eta_v = 0.96 - 0.035*(Pc/Pe), 단열효율 0.62, 모터효율 0.88
  증발기 (습코일): 바이패스 계수 BF, 코일 표면(ADP) = Te + 3 K
  응축기: 공기 쪽 효과도 eps_c
  과열 5 K, 과냉 4 K
  보조 응축기(실내 공기 냉각, 팬): 응축온도 > 66 C 면 켜짐 (넘치는 압축기 일 W 를 밖으로 버림)
공기: 드럼 출구 -> 린트필터 2단 -> 증발기 -> 응축기 -> 팬(열 60 W) -> 드럼
  누설: 매 순환 공기의 f_leak 만큼 실내 공기와 섞임
참고값: ORNL/OSTI 2406767 표1 (응축 65 C, 증발 26 C, 드럼 공기 0.02 kg/s),
        UMD 논문 (가열 1.48 kW, 냉각 1.18 kW, 제습 0.372 g/s, 누설 24-45%)
"""
import math
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import fsolve

R = "R290"
cp_a, cp_v, cp_w, hfg = 1006.0, 1860.0, 4186.0, 2.40e6
P_atm = 101325.0

def psat(Tc):
    return 610.94 * math.exp(17.625 * Tc / (Tc + 243.04))

def w_sat(Tc):
    p = min(psat(Tc), 0.95 * P_atm)
    return 0.622 * p / (P_atm - p)

def h_air(T, w):
    return cp_a * T + w * (2.501e6 + cp_v * T)

def a_w(X):
    return 1.0 - math.exp(-(max(X, 0) / 0.05) ** 1.3)

class Cycle:
    def __init__(self, Vd_cc=9.5, rpm=2900, eta_is=0.62, eta_m=0.88, SH=5.0, SC=4.0):
        self.Vd, self.n, self.eis, self.em, self.SH, self.SC = Vd_cc * 1e-6, rpm / 60, eta_is, eta_m, SH, SC

    def state(self, Te, Tc):
        K = 273.15
        Pe = CP.PropsSI("P", "T", Te + K, "Q", 1, R); Pc = CP.PropsSI("P", "T", Tc + K, "Q", 0, R)
        T1 = Te + self.SH + K
        h1 = CP.PropsSI("H", "T", T1, "P", Pe, R); s1 = CP.PropsSI("S", "T", T1, "P", Pe, R)
        rho1 = CP.PropsSI("D", "T", T1, "P", Pe, R)
        h2s = CP.PropsSI("H", "P", Pc, "S", s1, R)
        h2 = h1 + (h2s - h1) / self.eis
        T2 = CP.PropsSI("T", "P", Pc, "H", h2, R) - K
        h3 = CP.PropsSI("H", "T", Tc - self.SC + K, "P", Pc, R)
        ev = max(0.96 - 0.035 * Pc / Pe, 0.3)
        m = ev * rho1 * self.Vd * self.n
        Wsh = m * (h2 - h1)
        return dict(Pe=Pe / 1e5, Pc=Pc / 1e5, m=m, Qe=m * (h1 - h3), Qc=m * (h2 - h3), W=Wsh / self.em,
                    Wsh=Wsh, Tdis=T2, PR=Pc / Pe, ev=ev)

def coils(T1, w1, ma, Te, Tc, BF=0.18, eps_c=0.78, Tamb=22.0, aux_on=False, UA_aux=9.0):
    """증발기/응축기 공기 쪽. 반환: 공기 쪽 Qe, Qc(공기로 간 열), 증발기·응축기 출구 상태, 응축수"""
    Tadp = Te + 3.0
    wadp = w_sat(Tadp)
    T2 = Tadp + BF * (T1 - Tadp)
    w2 = min(w1, wadp + BF * (w1 - wadp)) if w1 > wadp else w1
    w2 = min(w2, w_sat(T2))
    Qe = ma * (h_air(T1, w1) - h_air(T2, w2))
    T3 = T2 + eps_c * (Tc - T2)
    Qc_air = ma * (cp_a + w2 * cp_v) * (T3 - T2)
    Qaux = UA_aux * (Tc - Tamb) if aux_on else 0.0
    return Qe, Qc_air + Qaux, T2, w2, T3, ma * (w1 - w2), Qaux

def balance(cyc, T1, w1, ma, aux_on, guess=(25.0, 60.0), **kw):
    def f(x):
        Te, Tc = min(x[0], 60.0), min(x[1], 92.0)
        Te = min(Te, Tc - 5)
        s = cyc.state(Te, Tc)
        Qe, Qc, *_ = coils(T1, w1, ma, Te, Tc, aux_on=aux_on, **kw)
        return [(s["Qe"] - Qe) / 1000, (s["Qc"] - Qc) / 1000]
    x, info, ier, _ = fsolve(f, guess, full_output=True)
    Te, Tc = x
    s = cyc.state(Te, Tc)
    Qe, Qc, T2, w2, T3, mcond, Qaux = coils(T1, w1, ma, Te, Tc, aux_on=aux_on, **kw)
    s.update(Te=Te, Tc=Tc, Qe_air=Qe, T2=T2, w2=w2, T3=T3, mcond=mcond, Qaux=Qaux, ok=ier == 1)
    return s
