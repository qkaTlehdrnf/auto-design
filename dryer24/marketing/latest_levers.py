"""최신 손익 다섯 줄을 무엇으로 메울 수 있나. 실행: python3 -B latest_levers.py -> latest_levers_table.md. latest_pnl.py 와 같은 식. 모두 어림, 견적 없음.
한 대 더 팔 때 = 고정비 전 돈 - 대수에 비례하는 조립·금형 부품·이자 (VAR_N)."""
import os
import latest_pnl as L, compete_table as t
k, f, p, b, S, VF, NM = t.k, t.f, t.p, t.b, t.SHIFT, L.VF, t.NM; MS = list(NM); N9 = 9939
fx = lambda n: f.fix(n, '위탁', 650000, 1, 0) + k.CS
VAR_N = (fx(20000) - fx(10000)) / 1e4; FIX0 = fx(10000) - VAR_N * 1e4
OWN = lambda m: '직접' if m in b.OWN else '매장'
P0 = lambda m, us=1399: us if m == 'US' else b.UP[m] if m in b.OWN else k.W[m]
Q = {(u, e): {m: x[1] for m, x in k.run(0, us=u, e=e, detail=1)[2].items()} for u, e in L.C4}
def rowpar(i):   # 부품 v, 대수와 무관한 연 만 $, 대당 $ (환급), 누설 여부
    nm, v, F, lk = L.ST[i]; per = sum(L.REF) / 2 * 1e4 / N9 if i >= 3 else 0
    base = sum(F) / 2 - (L.LEAK if lk else 0) - (sum(L.REF) / 2 if i >= 3 else 0)
    return v * VF, base, per, lk
def con(m, P, cut, i, kind=None):
    v, _, per, lk = rowpar(i); return b.con(m, P, kind or OWN(m), cut - S - v) - per - (L.LK[m] if lk else 0) - L.X(i, m) - VAR_N
def year(i, cut=t.CONF, kq=1.0, up=0.0, el=0, u=1399, e=2, fixcut=0):
    q = Q[u, e]; g = sum(q[m] * kq * (1 + up) ** -el * con(m, P0(m, u) * (1 + up), cut, i) for m in MS)
    return (g - FIX0 - rowpar(i)[1] * 1e4) / 1e4 + fixcut
def rng(**a):
    i = a.pop('i'); y = [year(i, u=u, e=e, **a) for u, e in L.C4]; return min(y), max(y)
def solve(i, key, grid, **a):
    r = [next((x for x in grid if year(i, u=u, e=e, **{key: x}, **a) >= 0), None) for u, e in L.C4]; return r
if __name__ == '__main__':
    z = k.run(t.CONF - S - L.ST[0][1] * VF) - L.xyr(0, 1399, 2) - sum(L.CAFIX) / 2; assert abs(year(0) - z) < .6, (year(0), z)
    print('대수 비례', round(VAR_N, 1), '고정', round(FIX0 / 1e4))
    for i in range(5):
        print(i + 1, '한 대 더', {m: round(con(m, P0(m), t.CONF, i)) for m in MS}, '절감75', {m: round(con(m, P0(m), 75, i)) for m in MS})
        print('  본전 대수배', {c: solve(i, 'kq', [x / 20 for x in range(10, 400)], cut=c) for c in (t.CONF, t.CANDC, 75)}, '값% 물량그대로', {c: solve(i, 'up', [x / 100 for x in range(0, 150)], cut=c) for c in (t.CONF, t.CANDC, 75)}, 'el2', {c: solve(i, 'up', [x / 100 for x in range(0, 150)], cut=c, el=2) for c in (t.CONF, t.CANDC, 75)})
        print('  조합', {(c, q): tuple(round(x) for x in rng(i=i, cut=c, kq=q)) for c in (53, 75) for q in (1, 1.25, 1.5, 2)}, '+둘째제품54', {(c, q): tuple(round(x) for x in rng(i=i, cut=c, kq=q, fixcut=53.5)) for c in (53, 75) for q in (1, 1.25, 1.5)})
        pr = {}
        for m in MS:
            z = [next(x for x in range(-50, 200) if con(m, P0(m) * (1 + x / 100), c, i) >= 0) for c in (t.CONF, t.CANDC)]; pr[m] = [(x, round(P0(m) * (1 + x / 100))) for x in z]
        print('  한 대가 0 되는 값 (절감 확정/후보)', pr)
        print('  직접판매 (EU권)', {m: round(con(m, P0(m), t.CONF, i, '직접') - p.LAWX[m]) for m in b.DIST}, '매장(OWN)', {m: round(con(m, P0(m), t.CONF, i, '매장')) for m in b.OWN})
