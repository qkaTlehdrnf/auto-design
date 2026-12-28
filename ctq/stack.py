"""조립 기준 사슬과 공차 누적. 체결·접촉으로 부품 연결망을 만들고, 두 부품 사이 위치가 어느 부품 치수에 달렸는지 계산한다."""
import re, heapq, json
import numpy as np, trimesh, fcl

SOFT = re.compile(r"gasket|seal|foam|felt|harness|sponge|hose|belt|ntc|spring|grommet|cord|bars|skirt")
ISO2768M = [(6, .1), (30, .2), (120, .3), (400, .5), (1000, .8), (2000, 1.2)]
CTE = {"plastic": 95e-6, "steel": 12e-6, "alu": 23e-6, "glass": 9e-6, "rubber": 200e-6}   # 1/K, 재질군 대표값
LINK_T = {"screw": .30, "snap": .20, "pin": .10, "contact": .15, "weld": .30, "slide": .40}   # ± mm, 위치 결정 여유(가정)

FREE = 20.0   # ± mm, 미끄러지는 방향처럼 자리를 잡지 않는 쪽

def family(meta):
    s = f"{meta.get('material','')} {meta.get('process','')}".upper()
    if re.search(r"실리콘|EPDM|펠트|스펀지|폼", s): return "rubber"
    if re.search(r"유리(?!섬유)", s): return "glass"
    if re.search(r"ABS|PP|PC\b|PC |PMMA|PA66|ASA|PBT|사출|블로우", s): return "plastic"
    if re.search(r"\bAL\b|AL |ADC", s): return "alu"
    return "steel"

def proc_tol(meta, L):
    """길이 L 의 ± 공차 (3σ 로 봄)"""
    L = abs(L); s = meta.get("process", "") + meta.get("material", "")
    if "블로우" in s: return max(.3, .01 * L)
    if family(meta) == "plastic": return max(.10, .003 * L)
    if family(meta) == "rubber": return max(.3, .01 * L)
    t = next((t for m, t in ISO2768M if L <= m), 2.0)
    return t * .5 if re.search(r"가공|선반|헤딩|표준품", s) else t

def bvh(m):
    b = fcl.BVHModel(); b.beginModel(len(m.vertices), len(m.faces)); b.addSubModel(np.asarray(m.vertices), np.asarray(m.faces)); b.endModel(); return b

def boxdist(a, b): return float(np.linalg.norm(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1]))))

def dist(oa, ob):
    r = fcl.DistanceResult(); d = fcl.distance(oa, ob, fcl.DistanceRequest(enable_nearest_points=True), r)
    if d > 0: return d, np.array(r.nearest_points[0]), np.array(r.nearest_points[1])
    c = fcl.CollisionResult(); fcl.collide(oa, ob, fcl.CollisionRequest(num_max_contacts=200, enable_contact=True), c)
    if not c.contacts: return 0.0, None, None
    k = max(c.contacts, key=lambda q: q.penetration_depth); return -abs(k.penetration_depth), np.array(k.pos), np.array(k.pos)

class Net:
    def __init__(s, M, meta, joints, tol=.15):
        """joints: [(a, b, kind, [p..], 체결 축)]. """
        s.M, s.meta = M, dict(meta); s.rep = {}
        s.adj = {n: {} for n in M}
        def put(a, b, kind, pts, w, ax=None, free=None):
            a, b = s.rep.get(a, a), s.rep.get(b, b)
            if a not in M or b not in M or a == b: return
            o = s.adj[a].get(b)
            if o and o["w"] <= w:
                if o["kind"] == kind and o["w"] == w: o["pts"] = np.vstack([o["pts"], pts])
                return
            s.adj[a][b] = s.adj[b][a] = dict(kind=kind, pts=np.array(pts, float).reshape(-1, 3), w=w, ax=None if ax is None else np.abs(np.array(ax, float)), free=None if free is None else np.abs(np.array(free, float)))
        for a, b, kind, pts, ax, *fr in joints: put(a, b, kind, pts, {"pin": .8, "screw": 1, "snap": 1, "weld": 1, "slide": 1.5}.get(kind, 1), ax, fr[0] if fr else None)
        s.g = {n: bvh(m) for n, m in M.items()}; s.bb = {n: m.bounds for n, m in M.items()}; ns = list(M)
        s.contacts = {}
        for i, a in enumerate(ns):
            for b in ns[i + 1:]:
                A, B = s.bb[a], s.bb[b]
                if np.any(A[0] - tol > B[1]) or np.any(B[0] - tol > A[1]): continue
                d, p, q = dist(fcl.CollisionObject(s.g[a]), fcl.CollisionObject(s.g[b]))
                if d > tol: continue
                s.contacts[a, b] = d
                lo, hi = np.maximum(A[0], B[0]), np.minimum(A[1], B[1])
                put(a, b, "contact", [[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], 3.0)
        s.build()
    def path(s, a, b, ban=()):
        a, b = s.rep.get(a, a), s.rep.get(b, b)
        Q, seen = [(0, a, [a])], set()
        while Q:
            c, n, p = heapq.heappop(Q)
            if n == b: return p
            if n in seen: continue
            seen.add(n)
            for m, l in s.adj[n].items():
                if m not in seen and (m == b or not (SOFT.search(m) or m in ban)): heapq.heappush(Q, (c + l["w"], m, p + [m]))
        return None
    def link_tol(s, l, n):
        """체결 축 방향은 면끼리 눌려 붙으므로 ±0.1, 직각 방향은 구멍 여유"""
        if l["free"] is not None and l["free"] @ np.abs(n) > .5: return FREE
        c = 0.0 if l["ax"] is None else abs(float(l["ax"] @ np.abs(n))); t = LINK_T[l["kind"]]
        return .3 * c + t * (1 - c) if l["kind"] == "pin" else .1 * c + t * (1 - c)
    def tols(s, l, k):
        """좌표축 k 방향 위치 여유. 맞닿음은 접촉면에 수직인 쪽만 잡고 옆으로는 마찰뿐이라 ±1.0"""
        if l["kind"] == "contact": return .15 if int(np.argmin(np.ptp(np.unique(l["pts"].round(3), axis=0), axis=0))) == k else 1.0
        return s.link_tol(l, np.eye(3)[k])
    # ---- 강체 연결망: 모든 체결점을 한꺼번에 풀어 부품 위치 산포를 구한다 (여러 곳에서 잡힌 판은 서로 보완됨)
    def build(s):
        s.idx = {n: i for i, n in enumerate(s.M)}; s.c0 = {n: s.bb[n].mean(0) for n in s.M}; N = 6 * len(s.M); H = np.eye(N) / 60.0 ** 2; s.rows = []
        # 부품 치수의 기준점: 방향마다 가장 단단히 잡는 체결점 쪽으로 (여유 제곱의 역수로 가중 평균). 느슨한 자리는 기준이 못 됨
        ctr = {}
        for n in s.M:
            L = [l for m, l in s.adj[n].items() if not SOFT.search(m)] or list(s.adj[n].values()); X, w = [], []
            for l in L:
                for p in np.unique(l["pts"].round(3), axis=0): X.append(p); w.append([1 / s.tols(l, k) ** 2 for k in range(3)])
            ctr[n] = np.average(X, axis=0, weights=np.array(w)) if X else s.c0[n]
        s.ctr = ctr
        for a in s.adj:
            for b, l in s.adj[a].items():
                if s.idx[a] >= s.idx[b] or SOFT.search(a) or SOFT.search(b): continue
                X = np.unique(l["pts"].round(3), axis=0)
                for p in X:
                    for k in range(3):
                        e = np.eye(3)[k]; tl = s.tols(l, k)
                        ta, tb = proc_tol(s.meta.get(a, {}), (p - ctr[a])[k]), proc_tol(s.meta.get(b, {}), (p - ctr[b])[k])
                        j = np.concatenate([s._j(b, p, e), -s._j(a, p, e)]); ix = np.r_[6 * s.idx[b]:6 * s.idx[b] + 6, 6 * s.idx[a]:6 * s.idx[a] + 6]
                        v = tl ** 2 + ta ** 2 + tb ** 2; H[np.ix_(ix, ix)] += np.outer(j, j) / v; s.rows.append((a, b, l["kind"], ix, j, v, tl, ta, tb, (p - ctr[a])[k], (p - ctr[b])[k], k))
        s.Hi = np.linalg.inv(H)
    def _j(s, n, p, e): r = (np.asarray(p) - s.c0[n]) / 100.0; return np.concatenate([e, np.cross(r, e)])
    def stack(s, a, b, p, n, temps, T0=23.0):
        """n: a -> b 단위벡터. 3σ(RSS), 최악 합, 열팽창 변화, 기여 목록. 위치를 잡아 주는 연결이 없으면 None"""
        P = s.path(a, b)
        if P is None: return None
        n = np.asarray(n, float); p = np.asarray(p, float); g = np.zeros(len(s.Hi))
        g[6 * s.idx[b]:6 * s.idx[b] + 6] += s._j(b, p, n); g[6 * s.idx[a]:6 * s.idx[a] + 6] -= s._j(a, p, n); y = s.Hi @ g
        D = {}
        def put(k, c, tol, **kw):
            q = D.setdefault(k, dict(kw, var=0.0, tol=0.0)); q["var"] += c * c * tol * tol; q["tol"] = max(q["tol"], tol)
        for A, B, kind, ix, j, v, tl, ta, tb, La, Lb, k in s.rows:
            c = float(j @ y[ix]) / v
            if abs(c) < 1e-6: continue
            put(("조립", A, B), c, tl, type="조립", part=A, to=B, kind=kind); put(("치수", A, B), c, ta, type="치수", part=A, frm=B, to=None, L=abs(La)); put(("치수", B, A), c, tb, type="치수", part=B, frm=A, to=None, L=abs(Lb))
        for x in (a, b):
            L = float(abs((p - s.ctr[x]) @ n)); put(("치수", x, None), 1.0, proc_tol(s.meta.get(x, {}), L), type="치수", part=x, frm=None, to=None, L=L)
        C = list(D.values()); tot = sum(c["var"] for c in C)
        for c in C: c["share"] = c["var"] / tot
        rss = float(np.sqrt(tot))
        if rss > 12: return None
        pos = [float(p @ n)] + [float(s.adj[x][y_]["pts"].mean(0) @ n) for x, y_ in zip(P[:-1], P[1:])] + [float(p @ n)]; hot = cold = 0.0
        for i, x in enumerate(P):
            L = pos[i + 1] - pos[i]; al = CTE[family(s.meta.get(x, {}))]; lo, hi = temps(x); hot -= al * L * (hi - T0); cold -= al * L * (lo - T0)
        return dict(path=P, parts=C, rss=rss, worst=float(sum(np.sqrt(c["var"]) for c in C)), hot=hot, cold=cold)
