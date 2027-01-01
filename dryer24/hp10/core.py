"""hp2 공통: 좌표계, 모듈 태그, 조립 단계, 체결 위치표(JOINTS)와 구멍 자동 가공.

좌표: X 폭(왼 0 -> 오 600), Y 깊이(앞 0 -> 뒤 640), Z 높이(바닥 0). 단위 mm.
체결은 부품보다 먼저 joint() 로 위치표에 올리고, 부품을 add() 할 때 그 부품이 관련된 체결의
여유 구멍(clamps)과 파일럿 구멍(thread_into)을 자동으로 뚫는다. 판금(Sheet)은 판/플랜지 구멍으로
넣어 전개도에도 구멍이 나오게 한다.
"""
import math, os, sys, json
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import V, cyl_axis, tube_axis, ycyl, ytube, box, union, Sheet, SCREW_HEAD

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
PARTS, FASTENERS = lib.PARTS, lib.FASTENERS
MODULES = {
    "M1": "외장·구조", "M2": "드럼·구동", "M3": "히트펌프 냉매 회로", "M4": "송풍·공기 경로",
    "M5": "물 관리", "M6": "도어·조작부", "M7": "전장·센서",
}
CUR = {"module": None}
def module(m):
    CUR["module"] = m

# ------------------------------------------------------------------ 주요 치수
W, D, H = 600.0, 647.0, 850.0   # 10 kg (12-26): 본체 647 (D2 문 38 포함 전체 685)
CX, CZ, R_DR = 300.0, 538.0, 278.0   # 10 kg: 드럼 Ø556, 축 +8 (바닥 틈 그대로 z260)
DOOR_Z = 530.0                 # 문·문 구멍 중심 (D2 그대로, 드럼 축보다 8 mm 아래)
DR_Y0, DR_Y1 = 95.0, 565.0   # 10 kg: 드럼 460 -> 470 (뒤 칸막이·덕트 +10, 뒤판 +7)
FAN_C = (470.0, 150.0)          # 송풍기 축 (y, z), 축 X
FAN_X = (87.0, 141.0)           # 임펠러 폭 (x)
MOT = (525.0, 125.0)            # 드럼 모터 축 (x, z), 축 Y
IDL = (505.0, 284.3)   # 12-25 생산기술·QA: (478, 262) -> 피벗에서 80 mm, 120° (느슨 25 mm·늘어남 32 mm 동안 풀리가 모듈 덮개·배관·드럼과 5 mm 이상)
BELT_Y = (365.0, 375.0)
CMP = (525.0, 115.0)            # 압축기 중심 (x, y)
MODX = (150.0, 455.0)           # 히트펌프 모듈 바깥 x
SECC, STS, SPCC = "SECC 아연도 강판", "STS430 스테인리스", "SPCC 냉연 강판"
LASER = "레이저 절단 + 절곡"
PROG = "프로그레시브 프레스"
PPT = "PP-T20 (탤크 20 %)"
MOLD = "사출"

STEPS = []
def step(no, title, direction, travel, bench=False, pre=None, allow=()):
    STEPS.append(dict(no=no, title=title, dir=direction, travel=travel, bench=bench, pre=pre, allow=list(allow),
                      module=CUR["module"]))

def xcyl(d, x0, x1, y, z):
    return cyl_axis(d, (x0, y, z), (x1, y, z))

def zcyl(d, z0, z1, x, y):
    return cyl_axis(d, (x, y, z0), (x, y, z1))

def xtube(do, di, x0, x1, y, z):
    return tube_axis(do, di, (x0, y, z), (x1, y, z))

def ztube(do, di, z0, z1, x, y):
    return tube_axis(do, di, (x, y, z0), (x, y, z1))

def pipe(pts, d, di=None, bend_r=None):
    s = _pipe(pts, d, di, bend_r)
    if not s.isValid() and bend_r is not None:
        s2 = _pipe(pts, d, di, min(2.0 * d, min((V(*a) - V(*b)).Length for a, b in zip(pts[:-1], pts[1:])) / 2.05))
        if s2.isValid():
            return s2
    return s

def _pipe(pts, d, di=None, bend_r=None):
    """꺾인 선을 따라 관. bend_r 를 주면 꺾이는 곳을 원호(토러스 조각)로 만든다."""
    pts = [V(*p) for p in pts]
    if bend_r:
        segs, arcs = [], []
        new = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            u1 = (b - a).normalized(); u2 = (c - b).normalized()
            cosang = max(-1, min(1, u1.dot(u2)))
            ang = math.acos(cosang)
            if ang < 1e-3:
                new.append(b); continue
            t = bend_r * math.tan(ang / 2)
            p1 = b - u1 * t; p2 = b + u2 * t
            new += [p1, ("arc", p1, b, p2), p2]
        new.append(pts[-1])
        s = None; prev = None
        for item in new:
            if isinstance(item, tuple):
                _, p1, b, p2 = item
                u1 = (b - p1).normalized(); u2 = (p2 - b).normalized()
                n1 = (u2 - u1 * u2.dot(u1)).normalized()
                center = p1 + n1 * bend_r
                am = center + (b - center).normalized() * bend_r
                path = cq.Workplane().add(cq.Edge.makeThreePointArc(p1, am, p2))
                prof = cq.Workplane(cq.Plane(origin=p1, xDir=_perp(u1), normal=u1)).circle(d / 2)
                if di:
                    prof = prof.circle(di / 2)
                sw = prof.sweep(path).val()
                s = sw if s is None else s.fuse(sw)
                prev = p2
                continue
            if prev is not None and (item - prev).Length > 1e-6:
                c = tube_axis(d, di, prev, item) if di else cyl_axis(d, prev, item)
                s = c if s is None else s.fuse(c)
            prev = item
        return s.clean()
    # 12-27: 속 빈 관 토막과 속 빈 구를 하나씩 합치면 안쪽 면이 엉켜 깨진 모양 (내보내면 부피 1~2 %) 이 나옴
    #        -> 바깥 꽉 찬 관 (원기둥 + 구) 을 먼저 만들고, 같은 길의 안쪽 꽉 찬 관 (양 끝 0.5 연장) 을 뺌
    def _solid(dd, ext):
        q = None
        n_ = len(pts)
        cs = []
        for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            u = (b - a).normalized()
            a2 = a - u * (ext if k == 0 else dd / 2)        # 꺾이는 곳은 양쪽 원기둥을 반지름만큼 늘려 겹침
            b2 = b + u * (ext if k == n_ - 2 else dd / 2)   #   (구를 합치면 OCC 가 원기둥을 잃는 버그가 있어 구는 안 씀)
            cs.append(cyl_axis(dd, a2, b2))
        q = cs[0]
        if len(cs) > 1:
            q = q.fuse(*cs[1:], tol=0.01)   # 12-28: 가는 관 (모세관 Ø2) 은 퍼지 없이 합치면 토막 3개가 사라짐 (976 -> 352 mm³)
        return q.clean()
    s = _solid(d, 0.0)
    if di:
        s = s.cut(_solid(di, 0.5))
    s = s.clean()
    # 12-28: 퍼지 합치기가 꺾이는 곳에 부피 0 인 조각 솔리드를 남김 (모양이 invalid, 검사기 교차가 엉뚱한 큰 값) -> 버림
    sols = [q for q in s.Solids() if abs(q.Volume()) > 1e-3]
    if len(sols) != len(s.Solids()):
        s = sols[0] if len(sols) == 1 else cq.Compound.makeCompound(sols)
    return s

def _perp(v):
    v = v.normalized()
    a = V(1, 0, 0) if abs(v.x) < 0.9 else V(0, 1, 0)
    return v.cross(a).normalized()

def hollow_box(x0, x1, y0, y1, z0, z1, t, open_faces=()):
    o = box(x0, x1, y0, y1, z0, z1)
    i = [x0 + t, x1 - t, y0 + t, y1 - t, z0 + t, z1 - t]
    ext = {"x0": (0, -t - 1), "x1": (1, t + 1), "y0": (2, -t - 1), "y1": (3, t + 1), "z0": (4, -t - 1), "z1": (5, t + 1)}
    for f in open_faces:
        k, dv = ext[f]; i[k] += dv
    return o.cut(box(*i))

def xz_prism(pts, y0, y1):
    return cq.Workplane("XZ", origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1 - y0)).val()

def yz_prism(pts, x0, x1):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0).val()

def xy_prism(pts, z0, z1):
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0).val()

def torus_bend(p0, p1, normal, d, di=None):
    """p0 와 p1 을 잇는 반원 U 벤드. normal 은 반원이 튀어나가는 방향."""
    p0, p1, n = V(*p0), V(*p1), V(*normal).normalized()
    c = (p0 + p1) * 0.5; r = (p1 - p0).Length / 2
    mid = c + n * r
    path = cq.Workplane().add(cq.Edge.makeThreePointArc(p0, mid, p1))
    prof = cq.Workplane(cq.Plane(origin=p0, xDir=(p1 - p0).normalized(), normal=n)).circle(d / 2)
    if di:
        prof = prof.circle(di / 2)
    return prof.sweep(path).val()

# ------------------------------------------------------------------ 체결 위치표
JOINTS = []
# 구매 부서 (12-22, 한국 생산): 서비스에 필요 없는 나사 -> 일체 성형 스냅 핀(갈래 화살촉) / 판금 클린칭
SNAP_PREFIX = ("scr_door_", "scr_pcb_", "scr_fascia_", "scr_lint_", "scr_tankh_", "scr_pump_", "scr_auxfan_", "scr_mainpcb_",
               "scr_fan_225", "scr_fan_290")   # 송풍기 다리 3개 중 2개 스냅 (QA 12-22 4차: 예압 리브, 나사 1개 유지)
TAB_PREFIX = ("scr_top_L_", "scr_top_R_", "scr_fp_L_", "scr_fp_R_", "scr_fp_base_")   # QA 12-22 허용 목록 (42개)
CLINCH_PREFIX = ("scr_auxts_",)
SNAPS = []
# 수축·열팽창 흡수용 구멍 여유 (반경, mm): shrink_fit.py 가 계산해 out/float.json 에 씀. 기준 구멍(패턴 가운데에 가장 가까운 것)은 0
_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "float.json")
FLOAT = json.load(open(_fp)) if os.path.exists(_fp) else {}
CLEAR = {2.5: 2.9, 3: 3.4, 3.5: 4.0, 4: 4.5, 4.2: 4.8, 4.8: 5.5, 5: 5.5, 6: 6.6, 8: 9.0, 10: 11.0}

def joint(name, spec, p_head, axis, d, L, step_no, thread_into=None, clamps=(), head=None, nut=None, kind="screw",
          pilot=None, module_=None, sub=0):
    fl = FLOAT.get(name, 0.0)
    if fl > 0:
        hd, hh = head or SCREW_HEAD.get(d, (d * 1.8, d * 0.7))
        hole = CLEAR.get(d, d + 0.6) + 2 * fl
        if hd < hole + 2.5:
            wd = math.ceil(hole + 4.0)
            head = (wd, hh + 1.0)
            spec = spec + f" + 평와셔 Ø{wd}x1 (여유 구멍 Ø{hole:.1f})"
        else:
            spec = spec + f" (여유 구멍 Ø{hole:.1f})"
    if kind == "screw" and name.startswith(SNAP_PREFIX):
        kind = "snap"; spec = f"스냅 핀 (갈래 화살촉, 구멍 Ø{CLEAR.get(d, d + 0.6) + 2 * fl:.1f}) - 이전: " + spec
    elif kind == "screw" and name.startswith(TAB_PREFIX):
        kind = "clinch"; spec = "판금 걸림 탭 (스프링 탭 + 슬롯, 서비스 때 드라이버로 눌러 풂) - 이전: " + spec
    elif kind == "screw" and name.startswith(CLINCH_PREFIX):
        kind = "clinch"; spec = "판금 클린칭 (TOX 둥근 점, 작업대 부분조립) - 이전: " + spec
    JOINTS.append(dict(name=name, spec=spec, p=p_head, axis=axis, d=d, L=L, step=step_no, thread_into=thread_into, sub=sub,
                       clamps=list(clamps), head=head, nut=nut, kind=kind, pilot=pilot or round(0.82 * d, 2),
                       module=module_ or CUR["module"]))

def _jholes(part):
    """part 에 뚫을 (p0, p1, dia) 목록."""
    out = []
    for j in JOINTS:
        if j["kind"] == "clinch":
            continue
        ax = V(*j["axis"]).normalized(); p = V(*j["p"])
        if j["kind"] == "snap":
            if part in j["clamps"]:
                d = CLEAR.get(j["d"], j["d"] + 0.6) + 2 * FLOAT.get(j["name"], 0.0)
                out.append((p - ax * 2, p + ax * (j["L"] + 1), d))
            continue
        if part in j["clamps"]:
            d = CLEAR.get(j["d"], j["d"] + 0.6) + 2 * FLOAT.get(j["name"], 0.0)
            out.append((p - ax * 2, p + ax * (j["L"] + 1), d))
        if part == j["thread_into"]:
            out.append((p - ax * 1, p + ax * (j["L"] + 0.5), j["pilot"]))
    return out

def snap_pins(part):
    """part 가 나사를 받던 쪽이면 스냅 핀(축 Ø구멍-0.5, 끝 화살촉 Ø구멍+1.0 x 1.2)을 만든다."""
    out = []
    for j in JOINTS:
        if j["kind"] != "snap" or j["thread_into"] != part:
            continue
        ax = V(*j["axis"]).normalized(); p = V(*j["p"])
        hd = CLEAR.get(j["d"], j["d"] + 0.6) + 2 * FLOAT.get(j["name"], 0.0)
        pin = cyl_axis(hd - 0.5, p.toTuple(), (p + ax * j["L"]).toTuple())
        barb = cyl_axis(hd + 1.0, (p - ax * 1.2).toTuple(), p.toTuple())
        out.append(pin.fuse(barb))
    return out

def snap_cores(part):
    """스냅 핀 속 (갈래 화살촉의 가운데 틈 = 나사 파일럿 지름). 보스가 속까지 차서 싱크·기공이 생기지 않게 (12-22 사출 재해석)."""
    out = []
    for j in JOINTS:
        if j["kind"] != "snap" or j["thread_into"] != part:
            continue
        ax = V(*j["axis"]).normalized(); p = V(*j["p"])
        out.append(cyl_axis(j["pilot"], (p - ax * 1.5).toTuple(), (p + ax * (j["L"] + 0.5)).toTuple()))
    return out

def add(name, shape, material, process, step_no, kind="custom", color=None, note="", qty=1, sheet=None, mass_kg=None,
        nohole=False, fuse=None, sub=0):
    flat = None
    if sheet is not None:
        rest = []
        for (p0, p1, d) in ([] if nohole else _jholes(name)):
            ax = (p1 - p0).normalized()
            if abs(ax.dot(sheet.ez)) > 0.95:
                sheet.hole(((p0 + p1) * 0.5).toTuple(), d)
                continue
            done = False
            for e, nv in (("u0", sheet.ex), ("u1", sheet.ex), ("v0", sheet.ey), ("v1", sheet.ey)):
                if e in sheet.fl and abs(ax.dot(nv)) > 0.95:
                    # 해당 플랜지 판 위치에 있는지
                    x0, x1, y0, y1, z0, z1 = sheet._flange_box(e)
                    lp0 = sheet.loc(p0.toTuple()); lp1 = sheet.loc(p1.toTuple())
                    k = 0 if e in ("u0", "u1") else 1
                    lo, hi = (x0, x1) if k == 0 else (y0, y1)
                    a, b = sorted((lp0[k], lp1[k]))
                    if a <= hi + 0.01 and b >= lo - 0.01:
                        mid = ((p0 + p1) * 0.5).toTuple()
                        # 플랜지 면 위의 점으로 옮김
                        lm = list(sheet.loc(mid)); lm[k] = (lo + hi) / 2
                        g = sheet.o + sheet.ex * lm[0] + sheet.ey * lm[1] + sheet.ez * lm[2]
                        sheet.fhole(e, g.toTuple(), d)
                        done = True; break
            if not done:
                rest.append((p0, p1, d))
        flat = sheet.flat()
        shape = sheet.solid()
        for f_ in (fuse or []):
            shape = shape.fuse(f_)
        if fuse:
            shape = shape.clean()
        for (p0, p1, d) in rest:
            shape = shape.cut(cyl_axis(d, p0.toTuple(), p1.toTuple()))
    else:
        if isinstance(shape, cq.Workplane):
            vals = shape.vals()
            shape = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
        if not nohole:
            hs = [cyl_axis(d, p0.toTuple(), p1.toTuple()) for (p0, p1, d) in _jholes(name)]
            if hs and isinstance(shape, cq.Compound) and len(shape.Solids()) > 1:
                sols = []
                for so in shape.Solids():
                    for h in hs:
                        if so.BoundingBox().xmax >= h.BoundingBox().xmin - 1 and so.distance(h) < 0.01:
                            so = so.cut(h)
                    sols.append(so)
                shape = cq.Compound.makeCompound(sols)
            else:
                for h in hs:
                    shape = shape.cut(h)
    pins = snap_pins(name) if not nohole else []
    cores = snap_cores(name) if pins else []
    if pins:
        if isinstance(shape, cq.Compound) and len(shape.Solids()) > 1:
            sols = list(shape.Solids())
            for pn in pins:
                k = min(range(len(sols)), key=lambda i: sols[i].distance(pn))
                sols[k] = sols[k].fuse(pn).clean()
            for co in cores:
                sols = [s.cut(co) if s.distance(co) < 0.01 else s for s in sols]
            shape = cq.Compound.makeCompound(sols)
        else:
            for pn in pins:
                shape = shape.fuse(pn)
            for co in cores:
                shape = shape.cut(co)
            shape = shape.clean()
    lib.add(name, shape, material, process, step_no, kind=kind, color=color, note=note, qty=qty, flat=flat)
    PARTS[name]["module"] = CUR["module"]
    PARTS[name]["sub"] = sub
    PARTS[name]["mass_kg"] = mass_kg
    if sheet is not None:
        PARTS[name]["sheet"] = dict(t=sheet.t, L=sheet.L, Wd=sheet.Wd, fl={k: dict(v) for k, v in sheet.fl.items()},
                                    cuts=list(sheet.cuts), fcuts=list(sheet.fcuts))
    return shape

def realize_fasteners():
    for j in JOINTS:
        if j["kind"] in ("snap", "clinch"):
            SNAPS.append(dict(name=j["name"], spec=j["spec"], kind=j["kind"], step=j["step"], p=list(j["p"]), axis=list(j["axis"]),
                              part=j["thread_into"], mates=j["clamps"], module=j["module"]))
            continue
        lib.fastener(j["name"], j["spec"], j["p"], j["axis"], j["d"], j["L"], j["step"], thread_into=j["thread_into"],
                     clamps=j["clamps"], kind=j["kind"], head=j["head"], nut=j["nut"])
        FASTENERS[-1]["module"] = j["module"]; FASTENERS[-1]["sub"] = j["sub"]
        if j["nut"]:
            FASTENERS[-2]["sub"] = j["sub"]
            FASTENERS[-2]["module"] = j["module"]; FASTENERS[-1]["module"] = j["module"]
