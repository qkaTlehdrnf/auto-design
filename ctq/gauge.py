"""가상 틈 게이지: 완성품을 앞·옆·위에서 광선으로 훑어 보이는 부품을 찾고, 이음새를 가로질러 틈·단차를 잰다."""
import os, glob, fnmatch
import numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy import ndimage as ND
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh

VIEWS = {  # 보는 방향, 가로축, 세로축
    "앞": ((0, 1, 0), 0, 2), "왼쪽": ((1, 0, 0), 1, 2), "오른쪽": ((-1, 0, 0), 1, 2), "위": ((0, 0, -1), 0, 1), "뒤": ((0, -1, 0), 0, 2),
}

def load_meshes(dirs, drop=(), tess=0.05, keep=()):
    """뒤 폴더가 같은 이름을 덮어쓴다. STL 이 없으면 STEP 을 삼각형으로 바꾼다."""
    M = {}
    for d in dirs:
        names = {os.path.basename(f).rsplit(".", 1)[0] for f in glob.glob(f"{d}/*.st[el]*")}
        for n in sorted(names):
            if n.startswith(("FAST", "scr_", "bolt_")) and not any(fnmatch.fnmatch(n, p) for p in keep): continue
            stl = f"{d}/{n}.stl"
            if os.path.exists(stl): m = trimesh.load(stl, force="mesh")
            else:
                import cadquery as cq
                vs, fs = cq.importers.importStep(f"{d}/{n}.step").combine().val().tessellate(tess, 0.1)
                m = trimesh.Trimesh(np.array([v.toTuple() for v in vs]), np.array(fs), process=False)
            if len(m.faces): M[n] = m
    return {n: m for n, m in M.items() if not any(fnmatch.fnmatch(n, p) for p in drop)}

class Scene:
    def __init__(s, M):
        s.names = list(M)
        s.V = np.concatenate([M[n].triangles for n in s.names]); s.own = np.repeat(np.arange(len(s.names)), [len(M[n].faces) for n in s.names])
        s.lo, s.hi = s.V.reshape(-1, 3).min(0), s.V.reshape(-1, 3).max(0)
        s.sc = rs.EmbreeScene(); TriangleMesh(s.sc, s.V.astype(np.float32))
    def shoot(s, O, d):
        """첫 부품 번호(-1 없음)와 거리"""
        O = np.asarray(O, np.float32); D = np.broadcast_to(np.asarray(d, np.float32), O.shape).copy()
        o = s.sc.run(O, D, output=True); h = o["primID"] >= 0
        i = np.full(len(O), -1); i[h] = s.own[o["primID"][h]]; t = np.full(len(O), np.nan); t[h] = o["tfar"][h]
        return i, t

def cast(S, view, res=.5):
    d, iu, iv = VIEWS[view]; d = np.array(d, float); iw = int(np.argmax(np.abs(d)))
    us, vs = np.arange(S.lo[iu] - 2, S.hi[iu] + 2, res) + .013, np.arange(S.lo[iv] - 2, S.hi[iv] + 2, res) + .017
    start = S.lo[iw] - 10 if d[iw] > 0 else S.hi[iw] + 10
    O = np.zeros((len(us) * len(vs), 3)); O[:, iu] = np.tile(us, len(vs)); O[:, iv] = np.repeat(vs, len(us)); O[:, iw] = start
    i, t = S.shoot(O, d)
    return dict(S=S, names=S.names, ID=i.reshape(len(vs), -1), T=t.reshape(len(vs), -1), us=us, vs=vs, res=res, d=d, iu=iu, iv=iv, iw=iw, start=start, view=view)

def visible(I, window=25.0, wide=2.0):
    """겉면(넓게 보이는 부품)과 틈으로 비쳐 보이는 부품을 나눈다. T 는 작을수록 앞."""
    ID, T, res = I["ID"], I["T"], I["res"]; med = np.nanmedian(T); near = T < med + window
    face, peek = {}, {}
    for k in np.unique(ID[ID >= 0]):
        r, c = np.nonzero(ID == k); a = len(r) * res ** 2 / 100
        sl = np.s_[r.min():r.max() + 1, c.min():c.max() + 1]
        m = np.pad((ID[sl] == k) & near[sl], 1); w = ND.distance_transform_edt(m).max() * res
        if w >= wide: face[I["names"][k]] = m.sum() * res ** 2 / 100
        elif a >= .3 and near[r, c].mean() > .5: peek[I["names"][k]] = a
    return face, peek

def seams(I, faces, gmax=10.0, min_len=12.0, nmax=90):
    """이음새 찾기(거친 영상) 뒤 가로지르는 측정선(0.02 mm)으로 틈·단차를 잰다. 단차 + 는 a 가 b 보다 튀어나온 양."""
    ID, T, res = I["ID"], I["T"], I["res"]; nm = I["names"]; near = T < np.nanmedian(T) + 25
    E = {}
    for n in faces:
        m = (ID == nm.index(n)) & near; r, c = np.nonzero(m); r0, c0 = r.min(), c.min()
        m = np.pad(m[r0:r.max() + 1, c0:c.max() + 1], 1); er, ec = np.nonzero(m & ~ND.binary_erosion(m))
        uv = np.c_[I["us"][ec + c0 - 1], I["vs"][er + r0 - 1]]
        E[n] = (uv, cKDTree(uv))
    out, ks = [], list(E)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            A, B = E[a], E[b]
            if np.any(A[0].min(0) - gmax > B[0].max(0)) or np.any(B[0].min(0) - gmax > A[0].max(0)): continue
            d, j = B[1].query(A[0], distance_upper_bound=gmax); ok = np.isfinite(d)
            if ok.sum() * res < min_len: continue
            pa, pb = A[0][ok], B[0][j[ok]]; d = d[ok]; db, _ = A[1].query(pb); mu = np.abs(db - d) < 1.01 * res
            pa, pb = pa[mu], pb[mu]
            if len(pa) * res < min_len: continue
            L = len(pa) * res; s = np.linspace(0, len(pa) - 1, min(nmax, len(pa))).astype(int)
            n = _normal(pa, pb, s); r = profile(I, (pa[s] + pb[s]) / 2, n, nm.index(a), nm.index(b), others=[nm.index(k) for k in ks if k not in (a, b)])
            if r is None: continue
            r.update(a=a, b=b, view=I["view"], length=L); out.append(r)
    return out

def _normal(pa, pb, s):
    """이음새 접선(둘레 점의 주성분)에 직각인 방향, a -> b"""
    q = (pa + pb) / 2; t = cKDTree(q); c = (pb - pa).mean(0); N = []
    for k in s:
        nb = t.query_ball_point(q[k], 6.0); X = q[nb] - q[nb].mean(0)
        v = np.linalg.svd(X, full_matrices=False)[2][0] if len(nb) > 2 else np.array([1., 0]); n = np.array([-v[1], v[0]])
        dd = (pb[nb] - pa[nb]).mean(0); N.append(n * (1 if n @ dd >= 0 else -1))
    return np.array(N)

def profile(I, q, n, ka, kb, half=14.0, st=.02, drop=.6, others=()):
    S = I["S"]; x = np.arange(-half, half, st); N = len(q); X = q[:, None, :] + x[None, :, None] * n[:, None, :]
    O = np.zeros((N * len(x), 3)); O[:, I["iu"]] = X[..., 0].ravel(); O[:, I["iv"]] = X[..., 1].ravel(); O[:, I["iw"]] = I["start"]
    i, t = S.shoot(O, I["d"]); i = i.reshape(N, -1); t = t.reshape(N, -1); G, Fl, P, NN, K = [], [], [], [], []
    for r in range(N):
        ia, ib = np.nonzero(i[r] == ka)[0], np.nonzero(i[r] == kb)[0]
        ia, ib, sg = ia[x[ia] < .7], ib[x[ib] > -.7], 1          # n 은 a -> b 방향
        if len(ia) < 50 or len(ib) < 50: continue
        # 각 면의 평평한 높이는 이음새에서 3~8 mm 떨어진 곳. 그 높이에 이른 자리를 눈에 보이는 모서리로 본다
        def edge(ix, side):
            xe = x[ix].max() if side < 0 else x[ix].min(); far = ix[(np.abs(x[ix] - xe) > 3) & (np.abs(x[ix] - xe) < 9)]
            if len(far) < 20: far = ix
            h = np.nanpercentile(t[r][far], 20); on = ix[np.abs(t[r][ix] - h) < drop]
            if len(on) == 0: return None
            return (x[on].max() if side < 0 else x[on].min()), h, xe
        ea, eb = edge(ia, -1), edge(ib, 1)
        if ea is None or eb is None: continue
        if eb[1] - ea[1] > 1.5: ea = (ea[2], ea[1])              # 앞으로 나온 부품은 바깥 윤곽이 곧 모서리
        elif ea[1] - eb[1] > 1.5: eb = (eb[2], eb[1])
        # 바로 옆에 더 앞으로 나온 제3의 겉면이 있으면, 여기 보이는 것은 이음새가 아니라 틈의 바닥
        def floor(e, side):
            z = (x > e[0]) & (x < e[0] + 6) if side > 0 else (x < e[0]) & (x > e[0] - 6)
            z &= np.isin(i[r], others); return z.sum() > 25 and np.nanmedian(t[r][z]) < e[1] - 1.0
        if floor(eb, 1) or floor(ea, -1): continue
        g = eb[0] - ea[0] - st; f = (eb[1] - ea[1]) * sg        # t 작을수록 앞. a 가 앞이면 +
        if g > (5.5 if abs(eb[1] - ea[1]) > 8 else 8): continue
        G.append(g); Fl.append(f); c = q[r] + n[r] * (ea[0] + eb[0]) / 2; p = np.zeros(3); p[I["iu"]], p[I["iv"]] = c; p[I["iw"]] = I["start"] + I["d"][I["iw"]] * min(ea[1], eb[1])
        P.append(p); v = np.zeros(3); v[I["iu"]], v[I["iv"]] = n[r]; NN.append(v)
    if len(G) < 5: return None
    G, Fl, P, NN = map(np.array, (G, Fl, P, NN)); lay = None
    if np.median(G) < .6 and np.median(np.abs(Fl)) > 1.5:       # 겹침형: 앞 부품 뒷면과 뒤 부품 앞면 사이를 잰다
        fr, bk, s = (ka, kb, -1) if np.median(Fl) > 0 else (kb, ka, 1); lay = layer(I, P, NN * s, fr, bk)
    return dict(p=P, n=NN, gap=G, flush=Fl, layer=lay)

_one = {}
def layer(I, P, n, front, back, under=2.5):
    S = I["S"]
    for k in (front, back):
        if (id(S), k) not in _one:
            sc = rs.EmbreeScene(); TriangleMesh(sc, S.V[S.own == k].astype(np.float32)); _one[id(S), k] = sc
    def hit(k, O, d):
        o = _one[id(S), k].run(O.astype(np.float32), np.broadcast_to(np.asarray(d, np.float32), O.shape).copy(), output=True)
        return np.where(o["primID"] >= 0, o["tfar"], np.nan)
    O = P + n * under; O[:, I["iw"]] = I["start"]; tb = hit(back, O, I["d"]); ok = np.isfinite(tb); g = np.full(len(P), np.nan)
    if ok.any():
        Q = O[ok] + I["d"] * (tb[ok, None] - .001); g[ok] = hit(front, Q, -I["d"])
    return g if np.isfinite(g).sum() >= 5 else None

def one(S, k, O, d):
    """부품 하나만 놓고 쏘기"""
    if (id(S), k) not in _one:
        sc = rs.EmbreeScene(); TriangleMesh(sc, S.V[S.own == k].astype(np.float32)); _one[id(S), k] = sc
    o = _one[id(S), k].run(np.asarray(O, np.float32), np.broadcast_to(np.asarray(d, np.float32), O.shape).copy(), output=True); h = o["primID"] >= 0
    return h, np.where(h, o["tfar"], np.nan)
