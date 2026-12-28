"""새 형상 국부 FEA (gmsh 2차 사면체 C3D10 + CalculiX 2.21, 선형 탄성).

1) 문 경첩 (위 경첩, 날개 2장 + 핀을 붙인 상태로 봄): 열린 문 끝에 15 kg + 문 1.6 kg.
   경계: 앞판 쪽 날개 볼트 구멍 4개 고정. 하중: 문 쪽 날개 나사 구멍 2개에 짝힘 355 N (x) + 수직 81 N.
2) 롤러 브래킷 + 앞 칸막이 국부 (1.2 mm): 롤러 반력 158 N x 동적 계수 1.3 를 축 구멍(앞벽·뒷벽·칸막이)에 나눠 줌.
   경계: 칸막이 옆 플랜지 바깥면 고정, 잘라낸 경계(x=260, z=440) 고정.
메시 수렴: 크기 2단계. 결과: out/fea2.json
"""
import os, sys, json, math, subprocess, time
import numpy as np
import gmsh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *

PD = os.path.join(OUT, "parts")
WD = os.path.join(OUT, "fea"); os.makedirs(WD, exist_ok=True)

def mesh_parts(names, clip=None, h=1.0, hmap=None, tag="m", cyls=()):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add(tag)
    vols = []
    for n in names:
        out = gmsh.model.occ.importShapes(os.path.join(PD, n + ".step"))
        vv = [t for (d, t) in out if d == 3]
        if clip and n in clip:
            bx = gmsh.model.occ.addBox(*clip[n])
            r, _ = gmsh.model.occ.intersect([(3, t) for t in vv], [(3, bx)])
            vv = [t for (d, t) in r if d == 3]
        vols.append((n, vv))
    for k, (x, y, z0, dz, r) in enumerate(cyls):   # 핀을 구멍 지름으로 넣어 접촉 대신 결합 (선형 해석)
        vols.append((f"cyl{k}", [gmsh.model.occ.addCylinder(x, y, z0, 0, 0, dz, r)]))
    gmsh.model.occ.synchronize()
    allv = [(3, t) for _, vv in vols for t in vv]
    out, omap = gmsh.model.occ.fragment(allv, [])
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.CharacteristicLengthMax", h)
    gmsh.option.setNumber("Mesh.CharacteristicLengthMin", h * 0.3)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.option.setNumber("Mesh.HighOrderOptimize", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    if hmap:
        for (n, hh) in hmap.items():
            for (nm, vv) in vols:
                if nm == n:
                    pts = gmsh.model.getBoundary([(3, t) for t in vv], combined=False, oriented=False, recursive=True)
                    gmsh.model.mesh.setSize(pts, hh)
    gmsh.model.mesh.generate(3)
    ntags, coords, _ = gmsh.model.mesh.getNodes()
    X = coords.reshape(-1, 3)
    et, etags, enodes = gmsh.model.mesh.getElements(3)
    els = None
    for t_, tg, nd in zip(et, etags, enodes):
        if t_ == 11:   # 10절점 사면체
            els = (tg, nd.reshape(-1, 10))
    gmsh.finalize()
    return ntags, X, els

def write_inp(path, ntags, X, els, fixed, loads, E=210000.0, nu=0.3):
    tg, conn = els
    # gmsh 10절점 순서 -> ccx C3D10: 0,1,2,3,4,5,6,7,9,8
    conn = conn[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    with open(path, "w") as f:
        f.write("*NODE\n")
        for n, x in zip(ntags, X):
            f.write(f"{int(n)},{x[0]:.5f},{x[1]:.5f},{x[2]:.5f}\n")
        f.write("*ELEMENT,TYPE=C3D10,ELSET=EALL\n")
        for e, c in zip(tg, conn):
            f.write(f"{int(e)}," + ",".join(str(int(v)) for v in c) + "\n")
        f.write("*NSET,NSET=NFIX\n")
        for i, n in enumerate(fixed):
            f.write(f"{int(n)}" + (",\n" if i % 8 == 7 else ","))
        f.write("\n*MATERIAL,NAME=STEEL\n*ELASTIC\n%g,%g\n*SOLID SECTION,ELSET=EALL,MATERIAL=STEEL\n" % (E, nu))
        f.write("*STEP\n*STATIC\n*BOUNDARY\nNFIX,1,3,0\n*CLOAD\n")
        for (n, fx, fy, fz) in loads:
            for k, v in enumerate((fx, fy, fz)):
                if abs(v) > 0:
                    f.write(f"{int(n)},{k+1},{v:.6e}\n")
        f.write("*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n")

def read_frd(path):
    U, S = {}, {}
    mode = None
    with open(path) as f:
        for line in f:
            if line.startswith(" -4  DISP"):
                mode = "U"; continue
            if line.startswith(" -4  STRESS"):
                mode = "S"; continue
            if line.startswith(" -3"):
                mode = None; continue
            if mode and line.startswith(" -1"):
                n = int(line[3:13]); vals = [float(line[13 + 12 * i: 25 + 12 * i]) for i in range((len(line.rstrip()) - 13) // 12)]
                (U if mode == "U" else S)[n] = vals
    return U, S

def vm(s):
    sx, sy, sz, sxy, syz, szx = s[:6]
    return math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (sxy ** 2 + syz ** 2 + szx ** 2))

def run_ccx(job):
    t = time.time()
    env = dict(os.environ, OMP_NUM_THREADS="2")
    subprocess.run(["ccx", "-i", job], cwd=WD, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3000)
    return time.time() - t

def on_cyl(X, p, ax, r, tol=0.25, span=None):
    p, ax = np.array(p, float), np.array(ax, float) / np.linalg.norm(ax)
    d = X - p
    t = d @ ax
    rad = np.linalg.norm(d - np.outer(t, ax), axis=1)
    m = np.abs(rad - r) < tol
    if span is not None:
        m &= (t >= span[0]) & (t <= span[1])
    return m

def dist_load(ids, F):
    n = len(ids)
    return [(i, F[0] / n, F[1] / n, F[2] / n) for i in ids]

RES = json.load(open(os.path.join(OUT, "fea2.json"))) if os.path.exists(os.path.join(OUT, "fea2.json")) else {}
HH = [float(v) for v in os.environ.get("HH", "1.0,0.6").split(",") if v]
HR = [float(v) for v in os.environ.get("HR", "2.0,1.2").split(",") if v]
# ------------------------------------------------------------------ 1. 경첩 (위 경첩 h=2)
zc = HINGE_Z[1]
for h in HH:
    import cadquery as cq
    pb = cq.importers.importStep(os.path.join(PD, "hinge_pin_2.step")).val().BoundingBox()
    ntags, X, els = mesh_parts(["hinge_frame_leaf_2", "hinge_door_leaf_2"], h=h, tag="hinge",
                               cyls=[((pb.xmin + pb.xmax) / 2, (pb.ymin + pb.ymax) / 2, pb.zmin, pb.zmax - pb.zmin, 4.1)])
    print("pin", pb.xmin, pb.xmax, pb.ymin, pb.ymax, pb.zmin, pb.zmax)
    fixed = []
    for (x, dz) in [(58, -20), (92, -20), (58, 20), (92, 20)]:
        fixed += list(ntags[on_cyl(X, (x, -5, zc + dz), (0, 1, 0), 2.75, tol=0.15)])
    loads = []
    for x in (130, 150):
        ids = ntags[on_cyl(X, (x, -30, zc), (0, 1, 0), 2.25, tol=0.15)]
        loads += dist_load(ids, (355.0 / 2, 0, -81.0 / 2))
    job = f"hinge_h{h}"
    write_inp(os.path.join(WD, job + ".inp"), ntags, X, els, fixed, loads)
    dt = run_ccx(job)
    U, S = read_frd(os.path.join(WD, job + ".frd"))
    nid = np.array(list(S.keys())); v = np.array([vm(S[n]) for n in nid])
    pos = {int(n): X[i] for i, n in enumerate(ntags)}
    # 볼트 구멍 고정 경계 바로 옆(2 mm 안) 은 경계 특이점이라 빼고 본다
    fx = np.array([pos[int(n)] for n in fixed])
    far = np.array([np.min(np.linalg.norm(fx - pos[int(n)], axis=1)) > 2.0 for n in nid])
    i_max = int(np.argmax(np.where(far, v, 0)))
    umax = max(np.linalg.norm(U[n][:3]) for n in U)
    RES[f"hinge_h{h}"] = dict(nodes=len(ntags), elements=len(els[0]), vm_max_MPa=round(float(v[far].max()), 1),
                              vm_max_at=[round(float(c), 1) for c in pos[int(nid[i_max])]], vm_p99_MPa=round(float(np.percentile(v[far], 99)), 1),
                              u_max_mm=round(float(umax), 3), solve_s=round(dt), yield_MPa=205)
    print(RES[f"hinge_h{h}"]); sys.stdout.flush()
    json.dump(RES, open(os.path.join(OUT, "fea2.json"), "w"), indent=1, ensure_ascii=False, default=float)

# ------------------------------------------------------------------ 2. 롤러 브래킷 + 앞 칸막이 국부
xr, zr = ROLL[0]
er = np.array([-math.sin(math.radians(40)), 0, -math.cos(math.radians(40))])
F = er * 158.0 * 1.3
for h in HR:
    ntags, X, els = mesh_parts(["front_bulkhead", "roller_bracket_1"], clip={"front_bulkhead": (0, 30, 250, 260, 40, 190)},
                               h=h, hmap={"roller_bracket_1": h * 0.6}, tag="roller")
    m_fix = (X[:, 0] < 2.05) | (X[:, 0] > 259.9) | (X[:, 2] > 439.9)
    fixed = list(ntags[m_fix])
    loads = []
    ids_r = ntags[on_cyl(X, (xr, 0, zr), (0, 1, 0), 4.5, tol=0.2, span=(RBR_Y[2] - 0.1, RBR_Y[3] + 0.1))]
    ids_f = ntags[on_cyl(X, (xr, 0, zr), (0, 1, 0), 4.5, tol=0.2, span=(FB_Y - 0.1, RBR_Y[1] + 0.1))]
    loads += dist_load(ids_r, F * 0.55) + dist_load(ids_f, F * 0.45)
    job = f"roller_h{h}"
    write_inp(os.path.join(WD, job + ".inp"), ntags, X, els, fixed, loads)
    dt = run_ccx(job)
    U, S = read_frd(os.path.join(WD, job + ".frd"))
    nid = np.array(list(S.keys())); v = np.array([vm(S[n]) for n in nid])
    pos = {int(n): X[i] for i, n in enumerate(ntags)}
    # 하중 구멍 테두리 1 mm 안은 점하중 집중이라 따로 보고
    lid = set(int(i) for i in list(ids_r) + list(ids_f))
    lp = np.array([pos[i] for i in lid])
    far = np.array([np.min(np.linalg.norm(lp - pos[int(n)], axis=1)) > 1.5 for n in nid])
    i_max = int(np.argmax(np.where(far, v, 0)))
    uax = max(abs(float(np.dot(U[n][:3], er))) for n in lid if n in U)
    RES[f"roller_h{h}"] = dict(nodes=len(ntags), elements=len(els[0]), vm_max_MPa=round(float(v[far].max()), 1),
                               vm_max_at=[round(float(c), 1) for c in pos[int(nid[i_max])]], vm_hole_edge_MPa=round(float(v[~far].max()), 1),
                               axle_disp_mm=round(uax, 3), solve_s=round(dt), yield_MPa=205,
                               old_design=dict(disp_mm=5.2, vm_MPa="470~740 (서버 2.5 mm 셸)"))
    print(RES[f"roller_h{h}"]); sys.stdout.flush()
    json.dump(RES, open(os.path.join(OUT, "fea2.json"), "w"), indent=1, ensure_ascii=False, default=float)
json.dump(RES, open(os.path.join(OUT, "fea2.json"), "w"), indent=1, ensure_ascii=False)
