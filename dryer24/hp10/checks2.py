"""조립 가능성 검사.

1) static: 모든 부품 쌍의 겹침 부피 (B-rep 불리언)
2) fast:   나사 구멍 정렬 - 나사 심(0.7d)이 어디에도 안 막히고, 나사산 부품에만 물리고,
           머리/너트가 다른 부품을 파고들지 않으면서 표면에 앉아 있는지
3) rot:    드럼(나사 머리 포함)과 임펠러가 돌 때 쓸고 지나가는 공간의 간섭과 최소 틈
4) sweep:  조립 순서대로 각 단계 부품을 정해진 방향으로 밀어 넣으며 이미 조립된 부품과 부딪히는지
6) use:    (12-25 디자인 부서 요청) 문 0~180° 각도별로 문 묶음이 몸체에 닿는지, 그 각도에서 물통·필터 카세트·린트필터를 사용자가 빼낼 때 문이나 몸체에 걸리는지
5) tool:   나사를 조일 때 드라이버/렌치 원기둥이 그 시점에 조립된 부품과 부딪히는지
실행: python3 checks.py [static fast rot sweep tool]  ->  out/checks.json, out/checks_summary.txt
"""
import os, sys, json, time
import numpy as np
import cadquery as cq
import trimesh, fcl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build2 as B
from lib import PARTS, FASTENERS, V, ytube

OUT = B.OUT
TOL = 1.0   # mm3 이하 겹침은 접촉으로 봄
STAGES = [a for a in sys.argv[1:]] or ["static", "fast", "rot", "sweep", "tool", "use", "moving"]
RES = os.path.join(OUT, "checks.json")
res = json.load(open(RES)) if os.path.exists(RES) else {}
t0 = time.time()
shapes = {n: p.get("check_shape", p["shape"]) for n, p in PARTS.items()}
fshape = {f["name"]: f["shape"] for f in FASTENERS}
bench = {s["no"]: s["bench"] for s in B.STEPS}
BB = {n: s.BoundingBox() for n, s in shapes.items()}

def save():
    json.dump(res, open(RES, "w"), indent=1, ensure_ascii=False)

def log(*a):
    print(*a, f"({time.time() - t0:.0f} s)"); sys.stdout.flush()

_BBC = {}
def _bb(s):
    k = id(s)
    if k not in _BBC:
        _BBC[k] = (s, s.BoundingBox())
    return _BBC[k][1]

def bbox_hit(a, b, m=0.5, Bb=None):
    A = _bb(a); Bb = Bb or _bb(b)
    return not (A.xmax < Bb.xmin - m or Bb.xmax < A.xmin - m or A.ymax < Bb.ymin - m or Bb.ymax < A.ymin - m
                or A.zmax < Bb.zmin - m or Bb.zmax < A.zmin - m)

def _sols(s):
    if isinstance(s, cq.Compound) and len(s.Solids()) > 1:
        return s.Solids()
    return [s]

def ivol(a, b, Bb=None):
    if not bbox_hit(a, b, Bb=Bb):
        return 0.0
    tot = 0.0
    for sa in _sols(a):
        if not bbox_hit(sa, b, Bb=Bb):
            continue
        for sb in _sols(b):
            if not bbox_hit(sa, sb):
                continue
            try:
                tot += sa.intersect(sb).Volume()
            except Exception:
                return -1.0
    return tot

def f_in_cabinet(f):
    if not bench.get(f["step"], False):
        return True
    names = ([f["thread_into"]] if f["thread_into"] else []) + list(f["clamps"])
    if f["kind"] == "nut":
        fb = [g for g in FASTENERS if g["name"] == f["name"][:-4]][0]
        names = ([fb["thread_into"]] if fb["thread_into"] else []) + list(fb["clamps"])
    return any(PARTS[n]["step"] < f["step"] for n in names if n in PARTS)

def dist(a, b):
    d = a.distance(b)
    return d[0] if isinstance(d, tuple) else d


def _pair(ij):
    i, j = ij
    a, b = NAMES[i], NAMES[j]
    v = ivol(shapes[a], shapes[b], Bb=BB[b])
    return (a, b, v) if abs(v) > TOL else None

NAMES = list(shapes)
def stage_static():
    from multiprocessing import Pool
    pairs = []
    for i in range(len(NAMES)):
        for j in range(i + 1, len(NAMES)):
            if bbox_hit(shapes[NAMES[i]], shapes[NAMES[j]], 0.5, Bb=BB[NAMES[j]]):  # noqa
                pairs.append((i, j))
    log("static pairs", len(pairs))
    out = []
    for k, ij in enumerate(pairs):
        out.append(_pair(ij))
        if k % 100 == 0:
            log("static", k, "/", len(pairs))
    clash = [dict(a=a, b=b, mm3=round(v, 1)) for r in out if r for (a, b, v) in [r]]
    res["static_clash"] = clash; save(); log("static", len(clash))


def stage_fast():
    fprob, fok = [], 0
    for f in FASTENERS:
        probs = []
        cand = {n: s for n, s in shapes.items() if bbox_hit(f["shape"], s, 1.0, Bb=BB[n])}
        if f["kind"] != "nut":
            for n, s in cand.items():
                v = ivol(f["core"], s, Bb=BB[n])
                if v > TOL:
                    probs.append(f"심이 {n} 에 막힘 ({v:.0f} mm3): 구멍 없음/위치 틀림")
                elif n != f["thread_into"]:
                    v = ivol(f["shank"], s, Bb=BB[n])
                    if v > TOL:
                        probs.append(f"나사몸이 {n} 을 파고듦 ({v:.0f} mm3): 여유 구멍 부족")
            if f["thread_into"]:
                v = ivol(f["shank"], shapes[f["thread_into"]])
                if v <= 0.05:
                    probs.append(f"{f['thread_into']} 에 나사산이 안 물림")
        for n, s in cand.items():
            v = ivol(f["head"], s, Bb=BB[n])
            if v > TOL:
                probs.append(f"{'너트' if f['kind']=='nut' else '머리'}가 {n} 을 파고듦 ({v:.0f} mm3)")
        if f["kind"] == "nut":
            fb = [g for g in FASTENERS if g["name"] == f["name"][:-4]][0]
            seat = fb["clamps"][-1]
        else:
            seat = f["clamps"][0] if f["clamps"] else f["thread_into"]
        if seat:
            probe = f["head"].translate(f["axis"] * 0.3)
            if ivol(probe, shapes[seat]) < 0.01:
                probs.append(f"{'너트' if f['kind']=='nut' else '머리'}가 {seat} 표면에 안 닿음")
        if probs:
            fprob.append(dict(name=f["name"], spec=f["spec"], problems=probs))
        else:
            fok += 1
    res["fasteners"] = dict(ok=fok, total=len(FASTENERS), problems=fprob); save()
    log("fasteners", fok, "/", len(FASTENERS))


def stage_rot():
    rot = []
    drum_group = {"drum_hall_magnet_1", "drum_hall_magnet_2", "drum_hall_mag_holder_1", "drum_hall_mag_holder_2", "drum_shell", "drum_front_ring", "drum_rear_head", "drum_spider", "drum_hub", "drum_lifters_x3", "drum_belt",
                  "drum_roller_1", "drum_roller_2", "front_felt_seal", "rear_felt_seal", "bearing_6204", "circlip_DIN471_20"}
    env = ytube(2 * B.R_DR, 2 * B.R_DR - 1.2, B.DR_Y0, B.DR_Y1, B.CX, B.CZ)
    for y in B.LIFT_Y:
        env = env.fuse(ytube(2 * B.R_DR + 7, 2 * B.R_DR - 0.1, y - 4.75, y + 4.75, B.CX, B.CZ))
    gaps = {}
    for n, s in shapes.items():
        if n in drum_group:
            continue
        v = ivol(env, s, Bb=BB[n])
        if v > TOL:
            rot.append(dict(rotor="drum", part=n, mm3=round(v, 1)))
        if bbox_hit(env, s, 30, Bb=BB[n]):
            gaps[n] = round(dist(env, s), 1)
    imp_env = B.ycyl(171, B.FY[2], B.FY[3] - 3, B.FX, B.FZ)
    igaps = {}
    for n, s in shapes.items():
        if n in ("fan_impeller_FC170x80", "fan_motor_inner"):
            continue
        v = ivol(imp_env, s, Bb=BB[n])
        if v > TOL:
            rot.append(dict(rotor="impeller", part=n, mm3=round(v, 1)))
        if bbox_hit(imp_env, s, 10, Bb=BB[n]):
            igaps[n] = round(dist(imp_env, s), 1)
    res["rotation"] = dict(clashes=rot, drum_gaps=dict(sorted(gaps.items(), key=lambda x: x[1])[:10]),
                           impeller_gaps=dict(sorted(igaps.items(), key=lambda x: x[1])[:5]))
    save(); log("rotation", rot, res["rotation"]["drum_gaps"])


def to_mesh(s):
    vs, fs = s.tessellate(0.4, 0.5)
    return trimesh.Trimesh(np.array([v.toTuple() for v in vs]), np.array(fs), process=False)

def fcl_obj(m):
    bvh = fcl.BVHModel(); bvh.beginModel(len(m.vertices), len(m.faces))
    bvh.addSubModel(m.vertices, m.faces); bvh.endModel()
    return bvh


def stage_sweep():
    meshes = {n: to_mesh(s) for n, s in shapes.items()}
    fmesh = {n: to_mesh(s) for n, s in fshape.items()}
    log("meshes ready")
    sweep = []
    for st in B.STEPS:
        if st["travel"] <= 0:
            continue
        k = st["no"]
        mov = [n for n, p in PARTS.items() if p["step"] == k]
        movf = [f["name"] for f in FASTENERS if f["step"] == k and st["bench"] and not f_in_cabinet(f)]
        fixed = [n for n, p in PARTS.items() if p["step"] < k]
        fixedf = [f["name"] for f in FASTENERS if f["step"] < k]
        geoms, objs = {}, []
        for n in fixed + fixedf:
            g = fcl_obj(meshes[n] if n in meshes else fmesh[n])
            geoms[id(g)] = n
            objs.append(fcl.CollisionObject(g))
        hits = {}
        if objs:
            mgr = fcl.DynamicAABBTreeCollisionManager(); mgr.registerObjects(objs); mgr.setup()
            dvec = np.array(st["dir"], float)
            mobj = {mn: fcl_obj(meshes[mn] if mn in meshes else fmesh[mn]) for mn in mov + movf}
            N = 40
            offs = []
            if st.get("pre"):
                pd, pt = st["pre"]; pdv = np.array(pd, float)
                offs += [(-dvec * st["travel"] - pdv * pt * (1 - i / N), st["travel"] + pt * (1 - i / N)) for i in range(N)]
            offs += [(-dvec * st["travel"] * (1 - i / N), st["travel"] * (1 - i / N)) for i in range(N + 1)]
            allow = {tuple(a) for a in st.get("allow", [])}
            for off, s in offs:
                for mn in mov + movf:
                    o = fcl.CollisionObject(mobj[mn], fcl.Transform(off))
                    req = fcl.CollisionRequest(num_max_contacts=200, enable_contact=True)
                    rdata = fcl.CollisionData(request=req)
                    mgr.collide(o, rdata, fcl.defaultCollisionCallback)
                    others = set()
                    for c in rdata.result.contacts:
                        for g in (c.o1, c.o2):
                            if id(g) in geoms:
                                others.add(geoms[id(g)])
                    for on in others:
                        key = (mn, on)
                        if key in hits or key in allow:
                            continue
                        ms = shapes[mn] if mn in shapes else fshape[mn]
                        os_ = shapes[on] if on in shapes else fshape[on]
                        v = ivol(ms.translate(V(*off)), os_)
                        if v > TOL:
                            hits[key] = dict(moving=mn, hit=on, at_mm=round(s, 1), mm3=round(v, 1))
        sweep.append(dict(step=k, title=st["title"], moving=len(mov) + len(movf), collisions=list(hits.values())))
        log("sweep", k, len(hits))
    res["sweep"] = sweep; save()



def stage_use():
    import trimesh.transformations as TT
    door = [n for n, p in PARTS.items() if p["step"] == 26]
    pulls = {"water_tank": [((0, -1, 0), 470)], "plinth_filter_cassette": [((0, -1, 0), 150)],
             "lint_filter": [((0, 0, 1), 200), ((0, -1, 0), 80)]}
    mesh = {n: to_mesh(shapes[n]) for n in PARTS}
    for f in FASTENERS:
        mesh[f["name"]] = to_mesh(fshape[f["name"]])
    dfast = [f["name"] for f in FASTENERS if any(c in door for c in f.get("clamps", [])) or f.get("thread_into") in door]
    dgrp = door + dfast + [n for n in PARTS if n.startswith("hinge_pin")]
    DEPTH = 0.5   # mm: 레일·실 접촉 (미끄럼, 압축 실) 은 걸림으로 안 봄
    carry = {"plinth_filter_cassette": {"plinth_sponge", "plinth_cassette_seal", "filter2_lip_front", "filter2_lip_rear", "filter2_strike_1", "filter2_strike_2", "kick_flap", "flap_magnet_1", "flap_magnet_2"}, "water_tank": {"band_drawer"}}   # 12-28 D2: 카세트는 킥 덮개를 열고 뺌, 서랍 띠는 통과 같이 움직임   # 카세트와 같이 빠지거나 눌리는 것
    CM = trimesh.collision.CollisionManager
    body = CM()
    for n in mesh:
        if n not in dgrp and n not in pulls and n != "plinth_sponge":
            body.add_object(n, mesh[n])
    HX, HY = B.HX, B.HY
    sgn = -1.0 if HX < B.CX else 1.0
    def path(n):
        pts, off = [], np.zeros(3)
        for d, L in pulls[n]:
            d = np.array(d, float)
            for i in range(1, int(L // 4) + 1):
                pts.append(off + d * 4 * i)
            off = off + d * L
        return pts
    P = {n: path(n) for n in pulls}
    out = dict(hinge=dict(x=HX, y=HY, side="left" if sgn < 0 else "right"), body_block={}, angles={})
    for n in pulls:   # 몸체 (문 빼고) 에 걸리는지: 각도와 무관
        hit = None
        for k, o in enumerate(P[n]):
            T = np.eye(4); T[:3, 3] = o
            c, nm, dat = body.in_collision_single(mesh[n], T, return_names=True, return_data=True)
            deep = sorted({x for d in dat if d.depth > DEPTH for x in d.names if x != "__external" and x in body._objs} - carry.get(n, set()))
            if deep:
                hit = dict(at_mm=4 * (k + 1), parts=deep); break
        out["body_block"][n] = hit
    for a in list(range(0, 101, 10)) + [105]:   # 12-26 디자인·QA: 문 끝 멈춤 105°, 멈춤 자리 100°
        M = TT.rotation_matrix(sgn * np.radians(a), [0, 0, 1], [HX, HY, 0])
        D = CM()
        for n in dgrp:
            D.add_object(n, mesh[n], transform=M)
        c, nm, dat = body.in_collision_other(D, return_names=True, return_data=True)
        dh = {tuple(sorted(d.names)) for d in dat if d.depth > DEPTH}
        row = {"door_hits_body": sorted({p for pr in dh for p in pr if p not in dgrp and (a > 10 or "door_gasket" not in pr)})}   # 닫힘 0~10° 의 가스켓 압축은 정상
        for n in pulls:
            row[n] = None
            for k, o in enumerate(P[n]):
                T = np.eye(4); T[:3, 3] = o
                c, dat = D.in_collision_single(mesh[n], T, return_data=True)
                if c and max(d.depth for d in dat) > DEPTH:
                    row[n] = 4 * (k + 1); break
        out["angles"][a] = row
        log("use", a, row)
    free = {n: [a for a, r in out["angles"].items() if r[n] is None] for n in pulls}
    out["free_angles"] = free
    out["door_stop_deg"] = next((a for a, r in out["angles"].items() if r["door_hits_body"]), None)
    res["use"] = out; save()

def stage_tool():
    tool = []
    for f in FASTENERS:
        if f["kind"] == "nut":
            continue          # 너트는 스패너로 옆에서 잡음
        ax = f["axis"]; top = f["p"] - ax * (f["hh"] + 0.3)
        t1 = cq.Solid.makeCylinder((f["hd"] + 1.0) / 2, 10, top, -ax)
        t2 = cq.Solid.makeCylinder(4.5, 140, top - ax * 10, -ax)
        tl = t1.fuse(t2)
        k = f["step"]
        if f_in_cabinet(f):
            obs = [n for n, p in PARTS.items() if p["step"] <= k]
            obsf = [g["name"] for g in FASTENERS if g["step"] < k or (g["step"] == k and g["name"] != f["name"])]
        else:
            sf = f.get("sub", 0)
            obs = [n for n, p in PARTS.items() if p["step"] == k and p.get("sub", 0) <= sf]
            obsf = [g["name"] for g in FASTENERS if g["step"] == k and g["name"] != f["name"] and not f_in_cabinet(g)
                    and g.get("sub", 0) <= sf]
        blocked = []
        for n in obs:
            v = ivol(tl, shapes[n], Bb=BB[n])
            if v > TOL:
                blocked.append((n, round(v)))
        for n in obsf:
            v = ivol(tl, fshape[n])
            if v > TOL:
                blocked.append((n, round(v)))
        if blocked:
            tool.append(dict(name=f["name"], step=k, where="캐비닛 안" if f_in_cabinet(f) else "작업대", blocked_by=blocked))
    res["tool_access"] = dict(total=len(FASTENERS), blocked=tool); save()
    log("tool", len(tool))


MOVING = ("drum_belt", "drum_motor_pulley", "idler_pulley", "defl_pulley", "idler_arm", "fan_impeller_FC170x80", "drum_shell", "drum_rear_head", "aux_fan_120", "ipm_fan")
REFRIG_PRE = ("pipe_", "capillary_tube", "filter_drier", "hp_switch", "service_port", "lp_switch", "capillary_tube", "capillary_cap", "capillary_spool")
MOVE_MIN = 15.0   # 12-31 서비스 제안 (근거 시험 없음, 인증 답 대기): 벨트·회전체와 냉매 관 사이
def stage_moving():
    """12-31: 벨트·회전체와 냉매 관 (가는 관이 닳거나 꺾이면 R290 샘) 사이 최소 거리. 정적 간섭 0 으로는 안 보이는 가까움."""
    out = []
    ref = [n for n in PARTS if n.startswith(REFRIG_PRE)]
    for m in MOVING:
        if m not in PARTS: continue
        for n in ref:
            try: d = PARTS[m]["shape"].distance(PARTS[n]["shape"])
            except Exception: continue
            if d < 40.0: out.append(dict(moving=m, pipe=n, mm=round(d, 1), ok=d >= MOVE_MIN))
    out.sort(key=lambda r: r["mm"])
    res["moving_clear"] = dict(min_mm=MOVE_MIN, pairs=out); save()
    log("moving", [(r["moving"], r["pipe"], r["mm"]) for r in out if not r["ok"]])

def stage_float():
    """01-01 법률 65·인증 225-5: 떠 있는 조각. 부품마다 솔리드 (1 mm3 넘는 것) 하나하나가 다른 부품·나사·같은 부품의 다른 솔리드 가운데 하나에 0.3 mm 안으로 닿는지.
    안 닿으면 힘이 안 가는 조각 (공중에 뜬 혀, 잘린 부스러기, 어긋난 덧판)."""
    allsh = dict(shapes); allsh.update({"FAST__" + k: v for k, v in fshape.items()})
    bbs = {n: _bb(s) for n, s in allsh.items()}
    out, multi = [], []
    for n, s in shapes.items():
        try: sols = [q for q in s.Solids() if q.Volume() > 1.0]
        except Exception: continue
        if len(sols) > 1: multi.append(dict(part=n, solids=len(sols)))
        for i, q in enumerate(sols):
            b = q.BoundingBox(); best = 1e9
            cand = [sols[j] for j in range(len(sols)) if j != i]
            for m, bm in bbs.items():
                if m == n: continue
                if bm.xmin > b.xmax + 0.5 or bm.xmax < b.xmin - 0.5 or bm.ymin > b.ymax + 0.5 or bm.ymax < b.ymin - 0.5 or bm.zmin > b.zmax + 0.5 or bm.zmax < b.zmin - 0.5: continue
                cand.append(allsh[m])
            for c in cand:
                try: best = min(best, q.distance(c))
                except Exception: pass
                if best <= 0.3: break
            if best > 0.3:
                out.append(dict(part=n, solid=i, vol=round(q.Volume(), 1), gap=(round(best, 1) if best < 1e8 else None),
                                bb=[round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)]))
    res["float"] = dict(floating=out, multi_solid=multi); save()
    log("float", len(out), [(r["part"], r["vol"], r["gap"]) for r in out][:30])

if __name__ != '__main__':
    STAGES = []
for st in STAGES:
    globals()["stage_" + st]()

if __name__ == "__main__":
    r = res
    with open(os.path.join(OUT, "checks_summary.txt"), "w") as fo:
        if "static_clash" in r:
            fo.write(f"정적 간섭 {len(r['static_clash'])}건\n")
            for c in r["static_clash"]: fo.write(f"  {c}\n")
        if "fasteners" in r:
            fo.write(f"나사 {r['fasteners']['ok']}/{r['fasteners']['total']} 통과\n")
            for p in r["fasteners"]["problems"]: fo.write(f"  {p['name']}: {'; '.join(p['problems'])}\n")
        if "float" in r:
            fo.write(f"떠 있는 조각 {len(r['float']['floating'])}건, 솔리드 여럿 {len(r['float']['multi_solid'])}부품\n")
            for c in r["float"]["floating"]: fo.write(f"  {c}\n")
        if "rotation" in r:
            fo.write(f"회전 간섭 {r['rotation']['clashes']}\n  드럼 틈 {r['rotation']['drum_gaps']}\n  임펠러 틈 {r['rotation']['impeller_gaps']}\n")
        if "sweep" in r:
            for s in r["sweep"]:
                fo.write(f"단계 {s['step']} {s['title']}: 충돌 {len(s['collisions'])}\n")
                for c in s["collisions"]: fo.write(f"    {c}\n")
        if "use" in r:
            u = r["use"]
            fo.write(f"사용 검사 (문 각도별 빼기), 경첩 {u['hinge']['side']}, 문이 몸체에 처음 닿는 각도 {u['door_stop_deg']}\n")
            for n, h in u["body_block"].items(): fo.write(f"  {n} 몸체 걸림: {h}\n")
            for n, a in u["free_angles"].items(): fo.write(f"  {n} 빠지는 문 각도: {a}\n")
        if "moving_clear" in r:
            bad = [x for x in r["moving_clear"]["pairs"] if not x["ok"]]
            fo.write(f"회전체·벨트와 냉매 관 {r['moving_clear']['min_mm']} mm 미만 {len(bad)}건\n")
            for x in r["moving_clear"]["pairs"][:8]: fo.write(f"  {x}\n")
        if "tool_access" in r:
            fo.write(f"공구 접근 막힘 {len(r['tool_access']['blocked'])}건\n")
            for t in r["tool_access"]["blocked"]: fo.write(f"  {t}\n")
    print(open(os.path.join(OUT, "checks_summary.txt")).read())
