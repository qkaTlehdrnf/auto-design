"""손가락 탐침: 공 모양 손가락이 바깥에서 들어갈 수 있는 자리 중, 문을 조금 더 열거나 닫으면 피하지 못하고 눌리는 자리를 찾는다.
디자인 부서 pinch_probe_d2.py 의 방법을 아무 회전문에나 쓰게 고친 것. 여는 방향과 닫는 방향을 따로 센다 (닫는 방향은 QA probe_qa.py). 고무 막이는 딱딱하다고 본다.
reach: 경첩 축에서 이 거리 안의 눌림만 센다 (지렛대가 큰 구역. QA 2026-12-27 기준 40 mm).
back: 이 y 보다 뒤는 모두 막힌 것으로 봄 (앞판이 들어간 만큼). shift: 닫힌 문을 (x, y, z) 로 틀어 놓고 보기."""
import numpy as np
from matplotlib.path import Path
from scipy import ndimage as nd
H, HZ, STEP, SPAN = .75, 1.5, 4.0, 4.0      # SPAN: 손가락이 비킬 새 없이 문이 움직인다고 보는 각도

ANG = [0.0]
HARD = [None]
OUT = {}
def run(M, door, axis, zc, amax, soft=(), rubber=True, half=126, dias=(8, 12, 16, 20), reach=40, back=0.0, shift=(0.0, 0.0, 0.0), step=STEP, amin=0.0):
    """axis: 세로 경첩 축 (x, y). rubber=False 면 고무 막이를 빼고 본다. 반환: [(여닫는 방향, 지름, 눌리는 자리 수, 각도, 위치)]"""
    px, py = axis; X = np.arange(px - 85, min(px + 75, max(m.bounds[1][0] for m in M.values())), H); Y = np.arange(py - 73, 6 if back <= 0 else back + 2.5, H); Z = np.arange(zc - half, zc + half + .1, HZ)
    XX, YY = np.meshgrid(X, Y, indexing="ij"); q = np.c_[XX.ravel(), YY.ravel()]; lo, hi = np.array([X[0], Y[0], Z[0]]), np.array([X[-1], Y[-1], Z[-1]])
    def vox(ns):
        V = np.zeros((len(X), len(Y), len(Z)), bool)
        for n in ns:
            m = M[n]
            if np.any(m.bounds[0] > hi) or np.any(m.bounds[1] < lo): continue
            for k, z in enumerate(Z):
                if not m.bounds[0][2] < z < m.bounds[1][2]: continue
                s = m.section(plane_origin=(0, 0, z + .013), plane_normal=(0, 0, 1))
                if s is None: continue
                f = np.zeros(len(q), bool)
                for L in s.discrete:
                    b0, b1 = L[:, :2].min(0), L[:, :2].max(0); c = np.all((q >= b0) & (q <= b1), 1)
                    if c.any(): f[c] ^= Path(L[:, :2]).contains_points(q[c])
                V[:, :, k] |= f.reshape(XX.shape)
        return V
    if any(shift): M = {n: (m.copy().apply_translation([*shift, 0, 0][:3]) if n in door else m) for n, m in M.items()}
    D = vox(door); sf = [n for n in M if n in soft]; hard = vox([n for n in M if n not in door and n not in sf]); hard[:, Y > back, :] = True; hard = HARD[0](hard, X, Y, Z) if HARD[0] else hard; fix = hard | vox(sf) if rubber and sf else hard
    def rot(a):
        t = np.radians(-a); dx, dy = XX - px, YY - py; x = px + dx * np.cos(t) - dy * np.sin(t); y = py + dx * np.sin(t) + dy * np.cos(t)
        i, j = np.rint((x - X[0]) / H).astype(int), np.rint((y - Y[0]) / H).astype(int); ok = (i >= 0) & (i < len(X)) & (j >= 0) & (j < len(Y)); r = np.zeros_like(D); r[ok] = D[i[ok], j[ok]]; return r
    A = np.arange(amin, amax + .1, step); lag = int(round(SPAN / step)); nh, nz = int(np.ceil(2.3 / H)), int(np.ceil(2.3 / HZ)); ball = np.array([[[(i * H) ** 2 + (j * H) ** 2 + (k * HZ) ** 2 <= 2.3 ** 2 for k in range(-nz, nz + 1)] for j in range(-nh, nh + 1)] for i in range(-nh, nh + 1)])
    DF = nd.distance_transform_edt(~fix, sampling=(H, H, HZ)).astype(np.float32); hit = {(w, d): [] for w in ("열 때", "닫을 때") for d in dias}
    near = np.hypot(XX - px, YY - py) <= reach; ii, jj = np.where(near); box = (slice(max(ii.min() - nh - 1, 0), ii.max() + nh + 2), slice(max(jj.min() - nh - 1, 0), jj.max() + nh + 2)); nb = near[box][..., None] & np.ones(len(Z), bool)
    nb[:, :, :4] = False; nb[:, :, -4:] = False; o = np.array([box[0].start, box[1].start, 0]); DB = DF[box]
    def pinned(now, nxt, d):
        """now 자세에서 손가락이 들어갈 수 있는데 nxt 자세가 되면 비킬 곳이 없는 자리. 먼저 축 둘레만 잘라 보고, 후보가 있을 때만 바깥에서 닿는지 본다"""
        T = nb & (now[box] >= d / 2) & (DB < d / 2 + 2)
        T &= nxt[box] < d / 2
        if T.any(): T &= ~nd.binary_dilation(nxt[box] >= d / 2, ball)
        if not T.any(): return []
        lab, _ = nd.label(now >= d / 2); xd, yd = px + (X-px)*np.cos(np.radians(-ANG[0])) - (Y[1]-py)*np.sin(np.radians(-ANG[0])), py + (X-px)*np.sin(np.radians(-ANG[0])) + (Y[1]-py)*np.cos(np.radians(-ANG[0])); seed = np.unique(lab[:, 1, :][~((yd > -36) & (yd < -3) & (xd < px))]); ok = np.zeros(lab.max() + 1, bool); ok[seed[seed > 0]] = True
        return np.argwhere(T & ok[lab[box]]) + o
    Q = []
    for a in A:
        E = nd.distance_transform_edt(~(fix | rot(a)), sampling=(H, H, HZ)).astype(np.float32); Q.append(E)
        if len(Q) > lag:
            old = Q.pop(0)
            for d in dias:
                for w, now, nxt, at in (("열 때", old, E, a - SPAN), ("닫을 때", E, old, a)):
                    ANG[0] = at; k = pinned(now, nxt, d)
                    if len(k): m = k[len(k) // 2]; OUT.setdefault((w,d),[]).append(np.c_[X[k[:,0]],Y[k[:,1]],Z[k[:,2]],np.full(len(k),at)]); hit[w, d].append((float(at), len(k), [float(X[m[0]]), float(Y[m[1]]), float(Z[m[2]])]))
    return [(w, d, sum(h[1] for h in hit[w, d]), [h[0] for h in hit[w, d]], max(hit[w, d], key=lambda h: h[1])[2] if hit[w, d] else None) for w, d in hit]
