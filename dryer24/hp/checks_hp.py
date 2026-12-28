"""히트펌프 건조기 조립 검사: static(정적 간섭), rot(드럼·송풍기 회전 궤적), sweep(조립 순서대로 밀어 넣기).
실행: python3 checks_hp.py [static rot sweep] -> out/checks.json, out/checks_summary.txt"""
import os, sys, json, time
import numpy as np
import cadquery as cq
import trimesh, fcl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_hp as B
from lib import PARTS, FASTENERS, V, ytube, ycyl, cyl_axis
OUT = B.OUT; TOL = 1.0
STAGES = sys.argv[1:] or ["static", "rot", "sweep"]
RES = os.path.join(OUT, "checks.json")
res = json.load(open(RES)) if os.path.exists(RES) else {}
t0 = time.time()
shapes = {n: p["shape"] for n, p in PARTS.items()}
fshape = {}
CAB = ()
BB = {n: s.BoundingBox() for n, s in shapes.items()}
def save(): json.dump(res, open(RES, "w"), indent=1, ensure_ascii=False)
def log(*a): print(*a, f"({time.time() - t0:.0f} s)"); sys.stdout.flush()
def bbox_hit(a, b, m=0.5, Bb=None):
    A = a.BoundingBox(); Bb = Bb or b.BoundingBox()
    return not (A.xmax < Bb.xmin - m or Bb.xmax < A.xmin - m or A.ymax < Bb.ymin - m or Bb.ymax < A.ymin - m
                or A.zmax < Bb.zmin - m or Bb.zmax < A.zmin - m)
def ivol(a, b, Bb=None):
    if not bbox_hit(a, b, Bb=Bb): return 0.0
    try: return a.intersect(b).Volume()
    except Exception: return -1.0
def dist(a, b):
    d = a.distance(b); return d[0] if isinstance(d, tuple) else d

def stage_static():
    names = list(shapes); clash = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = ivol(shapes[names[i]], shapes[names[j]], Bb=BB[names[j]])
            if abs(v) > TOL:
                clash.append(dict(a=names[i], b=names[j], mm3=round(v, 1)))
    res["static_clash"] = clash; save(); log("static", len(clash))



def stage_rot():
    rot = []
    drum_group = {"drum_shell", "drum_front_ring", "drum_rear_head", "drum_hub", "drum_lifters_x3", "drum_belt",
                  "drum_roller_1", "drum_roller_2", "front_felt_seal", "rear_felt_seal", "bearing_6204", "circlip_DIN471_20"}
    env = ycyl(540.2, B.DR_Y0, B.DR_Y1, B.CX, B.CZ)
    gaps = {}
    for n, s in shapes.items():
        if n in drum_group: continue
        v = ivol(env, s, Bb=BB[n])
        if v > TOL: rot.append(dict(rotor="drum", part=n, mm3=round(v, 1)))
        if bbox_hit(env, s, 30, Bb=BB[n]): gaps[n] = round(dist(env, s), 1)
    imp_env = cyl_axis(170.5, (B.FAN_X[0] - 0.2, B.FAN_C[0], B.FAN_C[1]), (B.FAN_X[1] + 0.2, B.FAN_C[0], B.FAN_C[1]))
    igaps = {}
    for n, s in shapes.items():
        if n in ("fan_impeller_D170", "fan_bldc_motor"): continue
        v = ivol(imp_env, s, Bb=BB[n])
        if v > TOL: rot.append(dict(rotor="fan", part=n, mm3=round(v, 1)))
        if bbox_hit(imp_env, s, 15, Bb=BB[n]): igaps[n] = round(dist(imp_env, s), 1)
    res["rotation"] = dict(clashes=rot, drum_gaps=dict(sorted(gaps.items(), key=lambda x: x[1])[:8]),
                           fan_gaps=dict(sorted(igaps.items(), key=lambda x: x[1])[:5]))
    save(); log("rotation", rot)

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



for st in STAGES:
    globals()["stage_" + st]()
r = res
with open(os.path.join(OUT, "checks_summary.txt"), "w") as fo:
    if "static_clash" in r:
        fo.write(f"정적 간섭 {len(r['static_clash'])}건\n")
        for c in r["static_clash"]: fo.write(f"  {c}\n")
    if "rotation" in r:
        fo.write(f"회전 간섭 {r['rotation']['clashes']}\n  드럼 틈 {r['rotation']['drum_gaps']}\n  송풍기 틈 {r['rotation']['fan_gaps']}\n")
    if "sweep" in r:
        for s in r["sweep"]:
            fo.write(f"단계 {s['step']} {s['title']}: 충돌 {len(s['collisions'])}\n")
            for c in s["collisions"]: fo.write(f"    {c}\n")
print(open(os.path.join(OUT, "checks_summary.txt")).read())
