# 예열 전류 제어 고장: RX26T 보호가 듣지 않는다고 보고 RL78 차단만으로 몸통·권선이 얼마나 뜨거워지는가
# 집중 모델 (권선 600 J/K, 몸통 3840 J/K, 권선-몸통 0.4 K/W, 방열 1.5 W/K, 토출관 지연 시상수) 전부 가정. 시제품에서 바꿀 것
def run(P, T0, Ta, tau, lim, rate, tmax=7200):
    w = s = p = T0; hist = []; mw = ms = T0; off = None
    for t in range(tmax + 1800):
        on = off is None
        q = (w - s) / .4
        w += ((P if on else 0) - q) / 600; s += (q - 1.5 * (s - Ta)) / 3840; p += (s - p) / tau; hist.append(p)
        mw = max(mw, w); ms = max(ms, s)
        if on and (p > lim or t >= tmax or (rate and t >= 180 and p - hist[t - 180] > rate)): off = t
    return round(mw), round(ms), round(off / 60, 1)
if __name__ == "__main__":
    # RL78 은 토출관이 목표 max(10, 실내 - 5) 에 닿으면 예열을 끝낸다. 차단선은 목표 + 5 K. 비교: 60 °C 고정
    # 하드웨어 과전류 9 A 면 상저항 1.75 ohm 에서 1.5 x 9^2 x 1.75 = 213 W 가 상한
    print("P, 시작/방, 지연 s | 60 °C 고정: 권선, 몸통, 분 | 목표+5 K: 권선, 몸통, 분")
    for P in (40, 100, 150, 213, 225):
        for T0, Ta in ((-40, 23), (-20, 5), (-20, 23), (29, 35)):
            for tau in (300, 900): print(P, (T0, Ta), tau, "|", run(P, T0, Ta, tau, 60, 0), "|", run(P, T0, Ta, tau, max(10, Ta - 5) + 5, 0))
