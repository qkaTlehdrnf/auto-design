"""상세 설계용 공통 도구: 판금(Sheet), 원통 도우미, 나사 등록, 부품 등록.

좌표: X 폭(왼 0 -> 오 600), Y 깊이(앞 0 -> 뒤 600), Z 높이(바닥 0). 단위 mm.
"""
import math
import cadquery as cq

PARTS = {}       # name -> dict(shape, material, process, kind, step, color, note)
FASTENERS = []   # dict(name, kind, spec, shape, core, head, axis, p, d, thread_into, clamps, step)


def V(*a):
    return cq.Vector(*a)


def add(name, shape, material, process, step, kind="custom", color=None, note="", qty=1, flat=None):
    if isinstance(shape, cq.Workplane):
        vals = shape.vals()
        shape = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    assert name not in PARTS, name
    PARTS[name] = dict(shape=shape, material=material, process=process, kind=kind, step=step,
                       color=color, note=note, qty=qty, flat=flat)
    return shape


# ---------------------------------------------------------------- 기본 형상
def cyl_axis(d, p0, p1):
    """p0 -> p1 축의 원기둥."""
    p0, p1 = V(*p0), V(*p1)
    ax = p1 - p0
    return cq.Solid.makeCylinder(d / 2, ax.Length, p0, ax.normalized())


def tube_axis(do, di, p0, p1):
    return cyl_axis(do, p0, p1).cut(cyl_axis(di, p0, p1))


def ycyl(d, y0, y1, x, z):
    return cyl_axis(d, (x, y0, z), (x, y1, z))


def ytube(do, di, y0, y1, x, z):
    return tube_axis(do, di, (x, y0, z), (x, y1, z))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def union(*shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.clean()


# ---------------------------------------------------------------- 판금
K_FACTOR = 0.44


class Sheet:
    """직사각형 바탕판 + 네 변의 90도 플랜지 + 구멍. 날카로운 모서리로 모델링하고
    전개도는 내측 R = t, K = 0.44 로 굽힘 공제(BD)를 적용해 만든다.

    지역 좌표: u = ex 방향 [0, L], v = ey(= ez x ex) 방향 [0, Wd], n = ez 방향, 판은 n in [0, t].
    플랜지 side=+1 이면 n 양쪽으로, -1 이면 음쪽으로 선다. h 는 판 바깥면부터 잰 외형 높이.
    """

    def __init__(self, L, Wd, t, origin, ex, ez):
        self.L, self.Wd, self.t = L, Wd, t
        self.o, self.ex, self.ez = V(*origin), V(*ex).normalized(), V(*ez).normalized()
        self.ey = self.ez.cross(self.ex)
        self.fl = {}
        self.cuts = []          # (kind, data) 바탕판
        self.fcuts = []         # (edge, kind, data) 플랜지

    # 좌표 변환
    def loc(self, p):
        d = V(*p) - self.o
        return d.dot(self.ex), d.dot(self.ey), d.dot(self.ez)

    def flange(self, edge, h, side=1, span=None):
        self.fl[edge] = dict(h=h, side=side, span=span)
        return self

    def _spans(self, edge):
        sp = self.fl[edge]["span"]
        if isinstance(sp, list):
            return sp
        return [self._span(edge)]

    def _span(self, edge):
        f = self.fl[edge]
        if f["span"] is not None:
            return f["span"] if not isinstance(f["span"], list) else f["span"][0]
        t, r = self.t, 1.0
        if edge in ("v0", "v1"):
            a = t + r if ("u0" in self.fl and self.fl["u0"]["side"] == f["side"]) else 0
            b = self.L - (t + r if ("u1" in self.fl and self.fl["u1"]["side"] == f["side"]) else 0)
            return (a, b)
        return (0, self.Wd)

    # 바탕판 구멍 (전역 좌표)
    def hole(self, p, d):
        u, v, _ = self.loc(p)
        self.cuts.append(("c", (u, v, d)))
        return self

    def rect(self, p0, p1):
        u0, v0, _ = self.loc(p0); u1, v1, _ = self.loc(p1)
        self.cuts.append(("r", (min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))))
        return self

    def poly(self, pts):
        self.cuts.append(("p", [self.loc(p)[:2] for p in pts]))
        return self

    def hole_uv(self, u, v, d):
        self.cuts.append(("c", (u, v, d)))
        return self

    # 플랜지 구멍 (전역 좌표 -> 가장자리 방향 s, 판 바깥면에서의 거리 dist)
    def _fl_coords(self, edge, p):
        u, v, n = self.loc(p)
        s = v if edge in ("u0", "u1") else u
        side = self.fl[edge]["side"]
        dist = n if side > 0 else (self.t - n)
        return s, dist

    def fhole(self, edge, p, d):
        s, dist = self._fl_coords(edge, p)
        self.fcuts.append((edge, "c", (s, dist, d)))
        return self

    def frect(self, edge, s0, s1, d0, d1):
        self.fcuts.append((edge, "r", (min(s0, s1), min(d0, d1), max(s0, s1), max(d0, d1))))
        return self

    # 3D
    def _flange_box(self, edge, sp=None):
        f = self.fl[edge]; t = self.t; a, b = sp or self._span(edge)
        n0, n1 = (0, f["h"]) if f["side"] > 0 else (t - f["h"], t)
        if edge == "u0":
            return (0, t, a, b, n0, n1)
        if edge == "u1":
            return (self.L - t, self.L, a, b, n0, n1)
        if edge == "v0":
            return (a, b, 0, t, n0, n1)
        return (a, b, self.Wd - t, self.Wd, n0, n1)

    def _fl_local_point(self, edge, s, dist):
        f = self.fl[edge]; t = self.t
        n = dist if f["side"] > 0 else t - dist
        if edge == "u0": return (t / 2, s, n), (1, 0, 0)
        if edge == "u1": return (self.L - t / 2, s, n), (1, 0, 0)
        if edge == "v0": return (s, t / 2, n), (0, 1, 0)
        return (s, self.Wd - t / 2, n), (0, 1, 0)

    def solid_local(self):
        t = self.t
        plate = cq.Solid.makeBox(self.L, self.Wd, t)
        for k, dta in self.cuts:
            if k == "c":
                u, v, d = dta
                plate = plate.cut(cq.Solid.makeCylinder(d / 2, t + 2, V(u, v, -1), V(0, 0, 1)))
            elif k == "r":
                u0, v0, u1, v1 = dta
                plate = plate.cut(cq.Solid.makeBox(u1 - u0, v1 - v0, t + 2, V(u0, v0, -1)))
            else:
                w = cq.Workplane("XY", origin=(0, 0, -1)).polyline(dta).close().extrude(t + 2).val()
                plate = plate.cut(w)
        s = plate
        for e, sp in [(e, sp) for e in self.fl for sp in self._spans(e)]:
            x0, x1, y0, y1, z0, z1 = self._flange_box(e, sp)
            fb = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
            for (edge, k, dta) in self.fcuts:
                if edge != e:
                    continue
                if k == "c":
                    s_, dist, d = dta
                    (px, py, pz), ax = self._fl_local_point(e, s_, dist)
                    p0 = V(px, py, pz) - V(*ax) * 5
                    fb = fb.cut(cq.Solid.makeCylinder(d / 2, 10, p0, V(*ax)))
                else:
                    s0, d0, s1, d1 = dta
                    for (sa, da) in [(s0, d0)]:
                        pass
                    (pa, ax) = self._fl_local_point(e, s0, d0)
                    (pb, _) = self._fl_local_point(e, s1, d1)
                    lo = [min(pa[i], pb[i]) for i in range(3)]; hi = [max(pa[i], pb[i]) for i in range(3)]
                    for i in range(3):
                        if ax[i]:
                            lo[i] -= 5; hi[i] += 5
                    fb = fb.cut(cq.Solid.makeBox(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], V(*lo)))
            s = s.fuse(fb)
        return s.clean()

    def solid(self):
        pl = cq.Plane(origin=self.o, xDir=self.ex, normal=self.ez)
        return self.solid_local().moved(cq.Location(pl))

    # 전개도
    def flat(self):
        """전개도 요소: outline 사각형들, 구멍, 굽힘선. 반환 dict."""
        t = self.t; r = t
        BA = math.pi / 2 * (r + K_FACTOR * t); OS = r + t
        rects, circles, polys, bends = [], [], [], []
        # 바탕판: 플랜지 있는 변은 굽힘 접선까지
        u0 = OS if "u0" in self.fl else 0; u1 = self.L - (OS if "u1" in self.fl else 0)
        v0 = OS if "v0" in self.fl else 0; v1 = self.Wd - (OS if "v1" in self.fl else 0)
        rects.append((u0, v0, u1, v1))
        for k, dta in self.cuts:
            if k == "c": circles.append(dta)
            elif k == "r": polys.append([(dta[0], dta[1]), (dta[2], dta[1]), (dta[2], dta[3]), (dta[0], dta[3])])
            else: polys.append(dta)
        for e, f, (a, b) in [(e, f, sp) for e, f in self.fl.items() for sp in self._spans(e)]:
            h = f["h"]
            if e == "u0":
                zb = (OS - BA, OS); rects.append((OS - BA, a, OS, b)); rects.append((OS - BA - (h - OS), a, OS - BA, b))
                bends.append(((OS - BA / 2, a), (OS - BA / 2, b)))
                m = lambda s, dist: (OS - BA - (dist - OS), s)
            elif e == "u1":
                base = self.L - OS
                rects.append((base, a, base + BA, b)); rects.append((base + BA, a, base + BA + (h - OS), b))
                bends.append(((base + BA / 2, a), (base + BA / 2, b)))
                m = lambda s, dist, base=base: (base + BA + (dist - OS), s)
            elif e == "v0":
                rects.append((a, OS - BA, b, OS)); rects.append((a, OS - BA - (h - OS), b, OS - BA))
                bends.append(((a, OS - BA / 2), (b, OS - BA / 2)))
                m = lambda s, dist: (s, OS - BA - (dist - OS))
            else:
                base = self.Wd - OS
                rects.append((a, base, b, base + BA)); rects.append((a, base + BA, b, base + BA + (h - OS)))
                bends.append(((a, base + BA / 2), (b, base + BA / 2)))
                m = lambda s, dist, base=base: (s, base + BA + (dist - OS))
            for (edge, k, dta) in self.fcuts:
                if edge != e or not (a - 1 <= dta[0] <= b + 1 or (k != 'c' and a - 1 <= dta[2] <= b + 1)): continue
                if k == "c":
                    s_, dist, d = dta; x, y = m(s_, dist); circles.append((x, y, d))
                else:
                    s0, d0, s1, d1 = dta
                    xa, ya = m(s0, d0); xb, yb = m(s1, d1)
                    polys.append([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
        return dict(rects=rects, circles=circles, polys=polys, bends=bends, t=t, BA=BA, BD=2 * OS - BA)


# ---------------------------------------------------------------- 나사
SCREW_HEAD = {  # d: (머리 지름, 머리 높이)
    2.5: (4.5, 1.7), 3: (5.5, 2.0), 3.5: (6.5, 2.4), 4: (7.5, 2.6), 4.2: (8.0, 3.0), 4.8: (9.5, 3.5),
    5: (8.5, 3.5), 6: (10.0, 6.0), 8: (13.0, 8.0),
}


def fastener(name, spec, p_head, axis, d, L, step, thread_into=None, clamps=(), kind="screw",
             head=None, nut=None):
    """p_head: 머리 밑면 중심(부품 표면), axis: 머리에서 박히는 방향.
    thread_into: 나사산이 물리는 부품 이름 (파일럿 구멍), clamps: 지나가는 부품 (여유 구멍).
    nut: (두께, 맞변, 머리면부터 너트 시작까지 거리) 이면 너트를 단다 (nut 은 별도 체결 부품으로 등록)."""
    ax = V(*axis).normalized(); p = V(*p_head)
    hd, hh = head or SCREW_HEAD.get(d, (d * 1.8, d * 0.7))
    shank = cq.Solid.makeCylinder(d / 2, L, p, ax)
    core = cq.Solid.makeCylinder(d * 0.35, L - 0.6, p + ax * 0.3, ax)
    hd_s = cq.Solid.makeCylinder(hd / 2, hh, p - ax * hh, ax)
    shape = shank.fuse(hd_s).clean()
    FASTENERS.append(dict(name=name, spec=spec, shape=shape, shank=shank, core=core, head=hd_s, axis=ax, p=p,
                          d=d, L=L, hh=hh, hd=hd, thread_into=thread_into, clamps=list(clamps), step=step, kind=kind))
    if nut:
        nt, af, s0 = nut
        pn = p + ax * s0
        nshape = cq.Solid.makeCylinder(af / 2 * 1.1, nt, pn, ax).cut(cq.Solid.makeCylinder(d / 2, nt, pn, ax))
        FASTENERS.append(dict(name=name + "_nut", spec=f"너트 M{d:g}", shape=nshape, shank=None, core=None, head=nshape,
                              axis=-ax, p=pn + ax * nt, d=d, L=0, hh=nt, hd=af * 1.1, thread_into=None, clamps=[],
                              step=step, kind="nut"))
    return shape
