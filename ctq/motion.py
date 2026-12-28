"""움직이는 부품을 실제로 돌리고 빼 보며 가장 좁은 곳을 찾는다."""
import numpy as np, trimesh, fcl
from stack import dist, boxdist

def pose(m, s):
    if m["type"] == "회전": return trimesh.transformations.rotation_matrix(np.radians(s), m["axis"], m["point"])
    T = np.eye(4); T[:3, 3] = np.array(m["axis"], float) * s; return T

def bounds(b, T):
    c = trimesh.bounds.corners(b); c = c @ T[:3, :3].T + T[:3, 3]; return np.array([c.min(0), c.max(0)])

def sweep(net, m, steps, near=6.0, others=None, skip=()):
    """fixed 부품마다 최소 간격과 그때의 위치. others: 같이 움직여 놓은 다른 부품 {이름: T}. skip: 정상 접촉 쌍"""
    mv = [b for b in m["bodies"] if b in net.M]; res = {}
    fx = [n for n in (others or net.M) if n not in mv]; oT = others or {}
    for s in steps:
        T = pose(m, s)
        for a in mv:
            A = bounds(net.bb[a], T); oa = None
            for b in fx:
                if (a, b) in skip or (b, a) in skip: continue
                Tb = oT.get(b); B = net.bb[b] if Tb is None else bounds(net.bb[b], Tb); cur = res.get((a, b), (near,))[0]
                if boxdist(A, B) >= cur: continue
                if oa is None: oa = fcl.CollisionObject(net.g[a], fcl.Transform(T[:3, :3], T[:3, 3]))
                ob = fcl.CollisionObject(net.g[b], fcl.Transform() if Tb is None else fcl.Transform(Tb[:3, :3], Tb[:3, 3]))
                d, p, q = dist(oa, ob)
                if d < cur: res[a, b] = (d, s, p, q, T)
    return res
