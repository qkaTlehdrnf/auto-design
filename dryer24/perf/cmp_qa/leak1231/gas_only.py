# 12-31 인증 102절: 냉매가 거의 다 빠져 액이 없는 경우 (기체만 도는 상태) 의 흡입압 어림.
# 질량 보존 (고압 쪽 기체 + 저압 쪽 기체 + 기름에 녹은 양) + 압축기 체적 효율 (재팽창) = 모세관 등온 Fanno 유량.
import math, json
R = 8.314 / 0.0441; k = 1.13; mu = 8.5e-6
D, L = 1.4e-3, 1.82; A = math.pi * D * D / 4
V_hi = (550 + 119 + 48 + 16.8 + 15.1 + 9.7 + 18) * 1e-6   # 쉘 빈 곳·응축기·보조·토출·액관·드라이어 [m3]
V_lo = (102 + 36.8 + 8.3) * 1e-6                          # 증발기·흡입·헤더
V_tot = V_hi + V_lo + 2.8e-6
Vd = 7.0e-6; oil = 0.16
def Psat(Tc):   # R290 포화압 어림 (Antoine 맞춤: −42.1 °C 1.013, 0 °C 4.74, 23 °C 8.9, 50 °C 17.1 bar 에 1 % 안)
    T = Tc + 273.15; return 1e5 * math.exp(9.598 - 2116.0 / (T - 10.27))
def oil_g(P, Tsh):   # sim2q 와 같은 라울트 식 (z = P/Psat(쉘))
    z = min(P / Psat(Tsh), 0.95); w = 0.75 * z * 44.1 / (z * 44.1 + (1 - z) * 350); return oil * w / (1 - w)
def m_cap(Ph, Pl, T):
    G = 50.0
    for _ in range(200):
        Re = G * D / mu; f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25
        Pst = G * math.sqrt(R * T)                     # 등온 막힘 출구 압력
        Pe = max(Pl, Pst)
        rhs = (f * L / D + 2 * math.log(Ph / Pe)) * G * G * R * T
        Gn = G * math.sqrt(max(Ph * Ph - Pe * Pe, 1.0) / max(rhs, 1e-9))
        if abs(Gn - G) < 1e-6 * G: break
        G = 0.5 * (G + Gn)
    return G * A
def m_comp(Ph, Pl, T, hz, c):
    r = Ph / Pl; ev = max(0.0, 1 - c * (r ** (1 / k) - 1)); return Pl / (R * T) * Vd * hz * ev
def solve(M, Troom, hz=55.7, c=0.04, Thi_gas=None, Tsh=80.0):
    Thi = Thi_gas or Troom + 15
    best = None
    for i in range(1, 4000):
        Pl = i * 250.0          # 0.0025 ~ 10 bar
        # 질량으로 Ph 찾기
        lo, hi = Pl, 40e5
        for _ in range(80):
            Ph = 0.5 * (lo + hi)
            m = (Ph * V_hi / (R * (Thi + 273.15)) + Pl * V_lo / (R * (Troom + 273.15)) + oil_g(Ph, Tsh))
            lo, hi = (Ph, hi) if m < M else (lo, Ph)
        Ph = 0.5 * (lo + hi)
        if m < M * 0.98: continue
        d = m_comp(Ph, Pl, Troom + 273.15, hz, c) - m_cap(Ph, Pl, Thi + 273.15)
        if best is None or abs(d) < best[0]: best = (abs(d), Pl, Ph, m_comp(Ph, Pl, Troom + 273.15, hz, c))
        if d > 0: break
    return dict(Pl_bar=round(best[1] / 1e5, 3), Ph_bar=round(best[2] / 1e5, 2), m_g_s=round(best[3] * 1e3, 3))
if __name__ == "__main__":
    print("냉매 길 부피 L:", round(V_tot * 1e3, 3), "고압", round(V_hi * 1e3, 3), "저압", round(V_lo * 1e3, 3))
    out = []
    for Troom in (5.0, 23.0, 35.0):
        M1 = 1.013e5 * V_tot / (R * (Troom + 273.15)) + oil_g(1.013e5, Troom)
        for nm, M in (("10% 14 g", 0.014), ("5% 7 g", 0.007), ("1기압만", M1)):
            for c in (0.03, 0.06):
                for hz in (28.2, 55.7):
                    r = solve(M, Troom, hz=hz, c=c); r.update(room=Troom, case=nm, M_g=round(M * 1e3, 2), c=c, hz=hz); out.append(r); print(r)
    json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/leak1231/gas_only.json", "w"), ensure_ascii=False, indent=1)
