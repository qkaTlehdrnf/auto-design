"""서비스 부서 1) 분해 간섭 지도.
hp2 CAD 메시로, 서비스 묶음(group)마다 6 방향으로 끝까지 빼 보며 어떤 묶음이 막는지 기록한다.
체결마다 공구(길이 70 mm 보통, 40 mm 직각 라쳇, 170 mm 긴 드라이버)와 손·팔 통로(반지름 35 mm, 캐비닛 밖까지 6 방향)를 막는 묶음도 기록한다.
유연 부품(전선, 호스, 벨트)은 막는 물체로 보지 않고, 분리 작업 시간으로만 센다.
실행: python3 sweep.py <snap 폴더> <out.json>
"""
import json, os, sys, numpy as np, trimesh, fcl, manifold3d as mf
from multiprocessing import Pool
from groups import G, FLEX
S = sys.argv[1]; OUT = sys.argv[2]
P = json.load(open(f"{S}/parts.json")); F = json.load(open(f"{S}/fasteners.json")); SN = json.load(open(f"{S}/snaps.json"))
BOX = {"evaporator", "condenser", "aux_condenser"}; HULL = {"drum_rear_head"}
for g in G: G[g] = [p for p in G[g] if p in P]   # CAD 판마다 부품이 조금 다름 (7 kg hp2, 10 kg hp10)
of = {p: g for g, ps in G.items() for p in ps}
un = [n for n in P if n not in of and n not in FLEX]; assert not un, un

def load(n):
    m = trimesh.load(f"{S}/parts/{n}.stl", process=True)
    if n in BOX: return trimesh.creation.box(bounds=m.bounds)
    if n in HULL: return m.convex_hull
    return m
def man(m):
    try:
        M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
        if M.status() == mf.Error.NoError and not M.is_empty(): return M
    except mf.ManifoldError: pass   # 새 manifold3d 는 닫히지 않은 메시에서 예외를 냄 (예: drain_port_P)
    out = mf.Manifold()          # 닫히지 않은 메시: 조각마다, 안 되면 볼록 껍질
    for c in m.split(only_watertight=False):
        if len(c.vertices) < 4: continue
        try: h = c if c.is_watertight else c.convex_hull
        except Exception: continue
        k = mf.Manifold(mf.Mesh(vert_properties=np.asarray(h.vertices, np.float32), tri_verts=np.asarray(h.faces, np.uint32)))
        if k.status() == mf.Error.NoError: out = out + k
    return out
def bvh(m):
    b = fcl.BVHModel(); b.beginModel(len(m.vertices), len(m.faces)); b.addSubModel(m.vertices, m.faces); b.endModel(); return b

MS = {n: load(n) for n in of}; MM = {n: man(m) for n, m in MS.items()}
# CAD 오류 보정: 아래 리브(x40~560, z257~265)가 배관 노치(x>460, z<318)를 가로지른다. 판이 없는 자리라 실제로는 있을 수 없는 띠 -> 잘라 냄
_m = (MM["rear_bulkhead"] - mf.Manifold.cube((139, 3.0, 60)).translate((460.1, MS["rear_bulkhead"].bounds[1][1] - 4, 254))); MM["rear_bulkhead"] = _m; _t = _m.to_mesh()
MS["rear_bulkhead"] = trimesh.Trimesh(np.asarray(_t.vert_properties)[:, :3], np.asarray(_t.tri_verts)); BB = {n: m.bounds for n, m in MS.items()}; BV = {n: bvh(m) for n, m in MS.items()}
DIR = {"-x": (-1, 0, 0), "+x": (1, 0, 0), "-y": (0, -1, 0), "+y": (0, 1, 0), "-z": (0, 0, -1), "+z": (0, 0, 1)}
LO, HI = np.array([0, -30, 0.]), np.array([600, BB["rear_panel_stiffener"][1][1], 850.])   # 뒤 끝은 햇 채널 (7 kg 652, 10 kg 659)
def hit(a, b, off):
    A = BB[a] + off; B = BB[b]
    if (A[1] < B[0] + .05).any() or (B[1] < A[0] + .05).any(): return False
    r = fcl.CollisionResult()
    if not fcl.collide(fcl.CollisionObject(BV[a], fcl.Transform(off)), fcl.CollisionObject(BV[b]), fcl.CollisionRequest(), r):
        # 완전히 안에 든 경우는 표면이 안 닿음
        if not ((A[0] >= B[0]).all() and (A[1] <= B[1]).all()): return False
    return (MM[a].translate(tuple(off)) ^ MM[b]).volume() > 3.0
def job(g):
    out = {}
    for d, v in DIR.items():
        v = np.array(v, float); gb = np.array([min(BB[n][0][i] for n in G[g]) for i in range(3)]), np.array([max(BB[n][1][i] for n in G[g]) for i in range(3)])
        i = int(np.argmax(abs(v))); L = (HI[i] - gb[0][i]) if v[i] > 0 else (gb[1][i] - LO[i])
        if d == "-z": out[d] = {"FLOOR": 0}; continue
        blk = {}
        for s in np.arange(3, L + 4, 4.0):
            off = v * s
            for h, ps in G.items():
                if h == g or h in blk: continue
                for a in G[g]:
                    k = next((b for b in ps if hit(a, b, off)), None)
                    if k: blk[h] = [round(float(s)), a, k]; break
        out[d] = blk
    return g, out
def cyl(p, q, r):
    m = trimesh.creation.cylinder(radius=r, segment=[p, q], sections=20); return m
def vs(m, skip=()):
    M = man(m); b = m.bounds; r = {}
    for n in of:
        if n in skip or (b[1] < BB[n][0]).any() or (BB[n][1] < b[0]).any(): continue
        v = (M ^ MM[n]).volume()
        if v > 5: r[of[n]] = max(r.get(of[n], 0), round(v))
    return r
def fjob(f):
    r = {n: freach(f, n) for n in (70, 40, 170)}
    return f["name"], dict(**r[70], alt=[r[40], r[170]])
def freach(f, length):
    ax = np.array(f["axis"], float); hd = {3: 5.5, 4: 7, 4.2: 8, 4.8: 9, 5: 8.5, 6: 11, 8: 14}.get(f["d"], 9)
    top = np.array(f["p"], float) - ax * (f["d"] * 0.8 + 1.0); end = top - ax * length
    r = dict(tool=vs(cyl(top, end, hd / 2)), arm={})
    for d, v in DIR.items():
        if d == "-z" and end[2] > 0 and not ax[2] > .5: continue
        v = np.array(v, float); i = int(np.argmax(abs(v))); L = (HI[i] - end[i]) if v[i] > 0 else (end[i] - LO[i])
        st = end + v * 8
        r["arm"][d] = vs(cyl(st, st + v * L, 35)) if L > 45 else {}
    return r
if __name__ == "__main__":
    with Pool(4) as po:
        A = dict(po.imap_unordered(job, sorted(G, key=lambda g: -len(G[g]))))
        B = dict(po.imap_unordered(fjob, [f for f in F if f["kind"] != "nut"], chunksize=4))
    json.dump(dict(block=A, fast=B), open(OUT, "w"), indent=1, ensure_ascii=False)
    for g in G: print(g, {d: sorted(b) for d, b in A[g].items() if d != "-z"})
