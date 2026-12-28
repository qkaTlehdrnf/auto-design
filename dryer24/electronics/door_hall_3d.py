"""문 홀 센서 3차원 확인 (전장 2026-12-26, 디자인 step_d2 치수). 정자기 유한체적, 스칼라 퍼텐셜, 측정 없음.
축대칭 계산 (door_hall_field.py) 은 옆으로 밀릴 때 구멍 가장자리를 못 봄 -> 자석만 옆으로 옮겨 다시 풂.
치수: 자석 면 y -2.5, 덮개 앞면 0.1, 센서 면 1.2 (소자 1.9), 강판 5.0~5.8 구멍 Ø16, 경첩 받침 강판 5.8~9.8 (x 94 까지, 구멍 Ø17.2). 자석 중심 = 원점
"""
import numpy as np, scipy.sparse as sp, pyamg, sys
def axis(fine_lo, fine_hi, h, lo, hi, g=1.25):
    a = list(np.arange(fine_lo, fine_hi + h/2, h)); s = h
    while a[-1] < hi: s = min(s*g, 4); a.append(a[-1] + s)
    s = h
    while a[0] > lo: s = min(s*g, 4); a.insert(0, a[0] - s)
    return np.array(a)
FX = axis(-13, 13, .5, -60, 60)
def solve(gap, dx=0., dz=0., Br=1.17, hole=16., steel=True, tap=True, D=10., L=5.):
    y0 = -gap; FY = axis(min(y0 - 6, -9.5), 10., .25, -70, 60)
    c = lambda f: (f[1:] + f[:-1])/2
    X, Y, Z = np.meshgrid(c(FX), c(FY), c(FX), indexing='ij'); mu = np.ones(X.shape); r = np.hypot(X, Z)
    if steel: mu[(Y > 5) & (Y < 5.8) & (r > hole/2)] = 300
    if steel and tap: mu[(Y > 5.8) & (Y < 9.8) & (X < -3.5) & (X > -38.5) & (r > 8.6) & (Z < 32)] = 300
    # 자석: 원판을 칸 안 점 6x6 으로 채움 비율 계산
    q = (np.arange(6) + .5)/6 - .5; w = np.diff(FX); f = np.zeros(X.shape[::2])
    for a in q:
        for b in q: f += np.hypot(c(FX)[:, None] + a*w[:, None] - dx, c(FX)[None] + b*w[None] - dz) < D/2
    yc = c(FY); My = Br*(f/36)[:, None, :]*((yc < y0) & (yc > y0 - L))[None, :, None]
    dX, dY = np.diff(FX), np.diff(FY); n = X.size; I = np.arange(n).reshape(X.shape); rows, cols, v = [], [], []
    def link(i, j, g): i, j, g = i.ravel(), j.ravel(), g.ravel(); rows.extend((i, j, i, j)); cols.extend((i, j, j, i)); v.extend((g, g, -g, -g))
    g = lambda m1, m2, d1, d2, A: A/(d1/2/m1 + d2/2/m2)
    a = dX[:, None, None]; b = dY[None, :, None]; e = dX[None, None, :]
    link(I[:-1], I[1:], g(mu[:-1], mu[1:], a[:-1], a[1:], b*e)); link(I[:, :-1], I[:, 1:], g(mu[:, :-1], mu[:, 1:], b[:, :-1], b[:, 1:], a*e)); link(I[:, :, :-1], I[:, :, 1:], g(mu[:, :, :-1], mu[:, :, 1:], e[:, :, :-1], e[:, :, 1:], a*b))
    rhs = np.zeros(X.shape); A = (a*e); k = np.where((FY[1:-1] == FY[1:-1]) & (np.abs(FY[1:-1] - y0) < 1e-6))[0]
    F = np.zeros((X.shape[0], X.shape[1]-1, X.shape[2])); F = np.where(My[:, :-1] == My[:, 1:], My[:, 1:], np.maximum(My[:, :-1], My[:, 1:])); F = np.where((yc[:-1] < y0)[None, :, None] & (yc[1:] > y0 - L)[None, :, None], F, 0)
    rhs[:, :-1] -= F*A; rhs[:, 1:] += F*A
    dg = np.zeros(X.shape); big = 1.
    for s in ((0, slice(None), slice(None)), (-1, slice(None), slice(None)), (slice(None), 0, slice(None)), (slice(None), -1, slice(None)), (slice(None), slice(None), 0), (slice(None), slice(None), -1)): dg[s] += big
    rows.append(I.ravel()); cols.append(I.ravel()); v.append(dg.ravel())
    M = sp.csr_matrix((np.concatenate(v), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)); ml = pyamg.ruge_stuben_solver(M, max_coarse=500)
    res = []; p = ml.solve(rhs.ravel(), tol=1e-7, accel='cg', residuals=res).reshape(X.shape); assert res[-1] < 1e-5*np.linalg.norm(rhs), res[-1]/np.linalg.norm(rhs)
    i = np.searchsorted(FX, 0); q4 = p[i-1:i+1, :, i-1:i+1].mean((0, 2)); By = -np.diff(q4)/np.diff(yc)*1e3
    return lambda y: float(np.interp(y, (yc[1:] + yc[:-1])/2, By))
if __name__ == "__main__":
    free = solve(2.5, steel=False)(.5); print(f"공기 중 면 앞 3 mm: {free:.0f} mT (축대칭 196)", flush=True); K = 196/free
    BOP, BRP = 23.5, 8.4
    for hole in (16., 18.):
        for gap in (2.5, 3.5):
            for dx, dz in ((0, 0), (3.5, 0), (-3.5, 0), (4.5, 0), (-4.5, 0), (0, -4.5), (0, 4.5)):
                if hole == 18 and (dx, dz) not in ((0, 0), (4.5, 0), (-4.5, 0)): continue
                f = solve(gap, dx, dz, hole=hole); print(f"구멍 {hole:.0f} 틈 {gap} 옆 ({dx},{dz}): " + ", ".join(f"소자 y{e} {f(e)*K:.0f} mT = 최악 {f(e)*K*.855/BOP:.2f}배" for e in (1.9, 2.4)), flush=True)
    for hole in (16.,):
        for op in (10, 12, 14, 16, 18, 20, 22):
            f = solve(1.5 + op, hole=hole); g = op*465/427.5; print(f"구멍 {hole:.0f} 열림 {op} mm (문 끝 {g:.1f}): " + ", ".join(f"y{e} 최악 {f(e)*K*1.1:.1f} mT" for e in (1.9, 1.7)) + f" (꺼짐 {BRP})", flush=True)
