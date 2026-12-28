"""조립 가능성 검사.

1) static: 모든 부품 쌍의 겹침 부피 (B-rep 불리언)
2) fast:   나사 구멍 정렬 - 나사 심(0.7d)이 어디에도 안 막히고, 나사산 부품에만 물리고,
           머리/너트가 다른 부품을 파고들지 않으면서 표면에 앉아 있는지
3) rot:    드럼(나사 머리 포함)과 임펠러가 돌 때 쓸고 지나가는 공간의 간섭과 최소 틈
4) sweep:  조립 순서대로 각 단계 부품을 정해진 방향으로 밀어 넣으며 이미 조립된 부품과 부딪히는지
5) tool:   나사를 조일 때 드라이버/렌치 원기둥이 그 시점에 조립된 부품과 부딪히는지
실행: python3 checks.py [static fast rot sweep tool]  ->  out/checks.json, out/checks_summary.txt
"""
import os, sys, json, time
import numpy as np
import cadquery as cq
import trimesh, fcl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from lib import PARTS, FASTENERS, V, ytube

OUT = B.OUT
TOL = 1.0   # mm3 이하 겹침은 접촉으로 봄
STAGES = [a for a in sys.argv[1:]] or ["static", "fast", "rot", "sweep", "tool"]
RES = os.path.join(OUT, "checks.json")
res = json.load(open(RES)) if os.path.exists(RES) else {}
t0 = time.time()
shapes = {n: p["shape"] for n, p in PARTS.items()}
fshape = {f["name"]: f["shape"] for f in FASTENERS}
bench = {s["no"]: s["bench"] for s in B.STEPS}
CAB = ("scr_rbh_", "scr_fbh_", "scr_rp_", "scr_fp_")
BB = {n: s.BoundingBox() for n, s in shapes.items()}

def save():
    json.dump(res, open(RES, "w"), indent=1, ensure_ascii=False)

def log(*a):
    print(*a, f"({time.time() - t0:.0f} s)"); sys.stdout.flush()

def bbox_hit(a, b, m=0.5, Bb=None):
    A = a.BoundingBox(); Bb = Bb or b.BoundingBox()
    return not (A.xmax < Bb.xmin - m or Bb.xmax < A.xmin - m or A.ymax < Bb.ymin - m or Bb.ymax < A.ymin - m
                or A.zmax < Bb.zmin - m or Bb.zmax < A.zmin - m)

def ivol(a, b, Bb=None):
    if not bbox_hit(a, b, Bb=Bb):
        return 0.0
    try:
        return a.intersect(b).Volume()
    except Exception:
        return -1.0

def f_in_cabinet(f):
    return (not bench.get(f["step"], False)) or f["name"].startswith(CAB)

def dist(a, b):
    d = a.distance(b)
    return d[0] if isinstance(d, tuple) else d


def stage_static():
    names = list(shapes); clash = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = ivol(shapes[names[i]], shapes[names[j]], Bb=BB[names[j]])
            if abs(v) > TOL:
                clash.append(dict(a=names[i], b=names[j], mm3=round(v, 1)))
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
    drum_group = {"drum_shell", "drum_front_ring", "drum_rear_head", "drum_hub", "drum_lifters_x3", "drum_belt",
                  "drum_roller_1", "drum_roller_2", "front_felt_seal", "rear_felt_seal", "bearing_6204",
                  "circlip_DIN471_20"}
    env = ytube(540, 538.8, B.DR_Y0, B.DR_Y1, B.CX, B.CZ)
    for y in B.LIFT_Y:
        env = env.fuse(ytube(546, 539.9, y - 4.75, y + 4.75, B.CX, B.CZ))
    gaps = {}
    for n, s in shapes.items():
        if n in drum_group:
            continue
        v = ivol(env, s, Bb=BB[n])
        if v > TOL:
            rot.append(dict(rotor="drum", part=n, mm3=round(v, 1)))
        if bbox_hit(env, s, 30, Bb=BB[n]):
            gaps[n] = round(dist(env, s), 1)
    imp_env = B.ycyl(150.5, 74.8, 128, B.MX, B.MZ)
    igaps = {}
    for n, s in shapes.items():
        if n in ("blower_impeller_D150", "motor_quarterHP"):
            continue
        v = ivol(imp_env, s, Bb=BB[n])
        if v > TOL:
            rot.append(dict(rotor="impeller", part=n, mm3=round(v, 1)))
        if bbox_hit(imp_env, s, 10, Bb=BB[n]):
            igaps[n] = round(dist(imp_env, s), 1)
    res["rotation"] = dict(clashes=rot, drum_gaps=dict(sorted(gaps.items(), key=lambda x: x[1])[:8]),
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
        movf = [f["name"] for f in FASTENERS if f["step"] == k and st["bench"] and not f["name"].startswith(CAB)]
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
            obs = [n for n, p in PARTS.items() if p["step"] == k]
            obsf = [g["name"] for g in FASTENERS if g["step"] == k and g["name"] != f["name"] and not f_in_cabinet(g)]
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


for st in STAGES:
    globals()["stage_" + st]()

r = res
with open(os.path.join(OUT, "checks_summary.txt"), "w") as fo:
    if "static_clash" in r:
        fo.write(f"정적 간섭 {len(r['static_clash'])}건\n")
        for c in r["static_clash"]: fo.write(f"  {c}\n")
    if "fasteners" in r:
        fo.write(f"나사 {r['fasteners']['ok']}/{r['fasteners']['total']} 통과\n")
        for p in r["fasteners"]["problems"]: fo.write(f"  {p['name']}: {'; '.join(p['problems'])}\n")
    if "rotation" in r:
        fo.write(f"회전 간섭 {r['rotation']['clashes']}\n  드럼 틈 {r['rotation']['drum_gaps']}\n  임펠러 틈 {r['rotation']['impeller_gaps']}\n")
    if "sweep" in r:
        for s in r["sweep"]:
            fo.write(f"단계 {s['step']} {s['title']}: 충돌 {len(s['collisions'])}\n")
            for c in s["collisions"]: fo.write(f"    {c}\n")
    if "tool_access" in r:
        fo.write(f"공구 접근 막힘 {len(r['tool_access']['blocked'])}건\n")
        for t in r["tool_access"]["blocked"]: fo.write(f"  {t}\n")
print(open(os.path.join(OUT, "checks_summary.txt")).read())
