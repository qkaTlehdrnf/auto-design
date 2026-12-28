"""QA 새 한도 (12-26 17:12): 문 끝 20 mm 이하에서 열림, 옆 어긋남 3.5 mm 이상, 앞판 구멍을 수지 창으로 막음. 닫힘 최악 2배. 측정 없음"""
from door_hall_field import *
LE = 465.
for D, L in ((8, 5), (10, 3), (10, 5), (12, 3), (12, 5)):
    S = {g: solve(D, L, 1.17, g, 18) for g in G}; B3 = at(solve(D, L, 1.17, 3, 0, steel=False), 0, 0)
    for e in (1.7, 2.2):                       # 소자 깊이 = 창 두께 (1.0 / 1.5, 앞판 앞면과 같은 면) + 몸체 안 0.7
        c0 = [at(S[g], 0, e) for g in G]
        for lev, nm in ((427.5, "x97.5"), (225., "x300 위쪽")):
            for n in ("TLE4964-1M", "TLE4964-2M"):
                bop, brp = SENS[n]; row = []
                for gn, dg, off in ((2, .7, 3.5), (2, 1, 3.5), (2.5, 1, 3.5), (2.5, 1, 4.5)):
                    hi = np.interp(gn + dg, G, [at(S[g], off, e) for g in G]) * .9 * .95
                    op = np.arange(3, 32, .1); lo = np.exp(np.interp(gn - dg + op, G, np.log(c0))) * 1.1
                    x = next((o for o, b in zip(op, lo) if b <= brp), 99) * LE / lev
                    row.append(f"{gn}±{dg}/옆{off}: {hi/bop:.2f}배 {x:.1f}mm{' O' if hi/bop >= 2 and x <= 20 else ''}")
                print(f"Ø{D}x{L} ({B3:.0f} mT) 소자{e} {nm} {n[-2:]} |", " | ".join(row))
