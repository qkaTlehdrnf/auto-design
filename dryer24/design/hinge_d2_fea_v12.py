"""D2 숨은 1축 경첩 FEA (gmsh C3D10 + CalculiX, 선형). 문 끝에 15 kg + 강화유리 문 3.6 kg.
핀과 마디는 접촉 대신 결합 (hp2/fea2.py 와 같은 가정). 사용: python hinge_d2_fea.py <작업 폴더> <문 각도> <요소 크기 mm>"""
import sys, os, re, json, math, subprocess, numpy as np, cadquery as cq, gmsh
WD, ANG, H = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
src = open('/mnt/project-files/dryer24/hp2/fea2.py').read(); ns = dict(os=os, np=np, math=math, subprocess=subprocess)
exec(src[src.index('def write_inp'):src.index('def run_ccx')] + src[src.index('def on_cyl'):src.index('RES =')], ns)       # hp2 의 입출력 함수를 그대로 씀
PX, PY, CZ = 525., -22., 530.; V = cq.Vector
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane().add(cq.Solid.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0)))
def cz(x, y, r, z0, z1): return cq.Workplane().add(cq.Solid.makeCylinder(r, z1-z0, V(x, y, z0), V(0, 0, 1)))
def cy(x, z, r, y0, y1): return cq.Workplane().add(cq.Solid.makeCylinder(r, y1-y0, V(x, y0, z), V(0, 1, 0)))
BOLT = [(523, 454), (528, 485), (528, 575), (523, 606)]; SCR = [(300 + math.sqrt(212**2 - d*d), CZ + d) for d in (-160, -143, 143, 160)]; XS = sum(x for x, z in SCR)/4
SD = os.environ.get('STEPDIR', '/mnt/project-files/dryer24/design/step_d2')
fixed = cq.importers.importStep(f'{SD}/hinge_fixed.step')
for b_ in (1, 2): fixed = fixed.union(cq.importers.importStep(f'{SD}/hinge_bush_{b_}.step'))      # 부시도 강철로 봄
leaf = cq.importers.importStep(f'{SD}/hinge_door.step')
leaf = leaf.rotate((PX, PY, 0), (PX, PY, 1), ANG)
pin = cz(PX, PY, 3.0, 475, 585)
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); vols = []
for n, w in (('f', fixed.cut(pin)), ('l', leaf.cut(pin)), ('p', pin)):
    p = f'{WD}/{n}_{ANG}_{H}.step'; cq.exporters.export(w, p); vols += [(d, t) for d, t in gmsh.model.occ.importShapes(p) if d == 3]
gmsh.model.occ.fragment(vols, []); gmsh.model.occ.synchronize()
for k, v in (("Mesh.CharacteristicLengthMax", H), ("Mesh.CharacteristicLengthMin", H*.4), ("Mesh.ElementOrder", 2), ("Mesh.Algorithm3D", 10), ("Mesh.MeshSizeFromCurvature", 16)): gmsh.option.setNumber(k, v)
gmsh.model.mesh.generate(3); nt, X, _ = gmsh.model.mesh.getNodes(); X = X.reshape(-1, 3)
i = [(a, b.reshape(-1, 10)) for t, a, b in zip(*gmsh.model.mesh.getElements(3)) if t == 11][0]; gmsh.finalize()
used = np.isin(nt, np.unique(i[1])); nt, X = nt[used], X[used]
fix = np.concatenate([nt[ns['on_cyl'](X, (x, 0, z), (0, 1, 0), 2.75, tol=.12, span=(-.1, 5.1))] for x, z in BOLT])
g, W15, WD_ = 9.81, 15., 3.6; M = (W15*g*(PX-60) + WD_*g*(PX-300)); FZ = -(W15+WD_)*g; ca, sa = math.cos(math.radians(ANG)), math.sin(math.radians(ANG)); S2 = sum((z-CZ)**2 for x, z in SCR); loads = []
for x, z in SCR:
    d = np.array([x-PX, -26-PY]); c = np.array([d[0]*ca-d[1]*sa, d[0]*sa+d[1]*ca]) + [PX, PY]; ax = (-sa, ca, 0)
    ids = nt[ns['on_cyl'](X, (c[0], c[1], z), ax, 2.1, tol=.12, span=(-2.2, 2.2))]
    M2 = M - (-FZ)*(PX-XS)                       # 나사 줄 중심 기준 모멘트
    fx = -M2*(z-CZ)/S2                              # 위 나사는 문 바깥쪽(축에서 멀어지는 쪽)으로 당김
    loads += ns['dist_load'](ids, (fx*ca, fx*sa, FZ/4))
job = f'h{ANG:g}_{H:g}'; ns['write_inp'](f'{WD}/{job}.inp', nt, X, i, fix, loads)
subprocess.run(['ccx', '-i', job], cwd=WD, env=dict(os.environ, OMP_NUM_THREADS='2'), stdout=subprocess.DEVNULL)
U, S = ns['read_frd'](f'{WD}/{job}.frd'); pos = {int(n): x for n, x in zip(nt, X)}
nid = np.array(list(S)); v = np.array([ns['vm'](S[n]) for n in nid]); P = np.array([pos[n] for n in nid]); fp = np.array([pos[int(n)] for n in fix])
from scipy.spatial import cKDTree
lp = np.array([pos[int(l[0])] for l in loads]); far = (cKDTree(fp).query(P)[0] > 2) & (cKDTree(lp).query(P)[0] > 2)
rr = np.hypot(P[:, 0]-PX, P[:, 1]-PY); seam = (rr > 2.8) & (rr < 6.1) & ((abs(P[:, 2]-501.2) < 1.5) | (abs(P[:, 2]-558.8) < 1.5))      # 마디 사이 틈 끝은 결합 가정 때문에 생기는 특이점
raw = float(v[far].max()); far &= ~seam; k = np.argmax(np.where(far, v, 0))
pinr = np.hypot(P[:, 0]-PX, P[:, 1]-PY) < 2.9
ld = np.array([U[int(l[0])][:3] for l in loads]); lz = lp[:, 2]; tilt = np.polyfit(lz, ld @ np.array([ca, sa, 0]), 1)[0]
R = dict(각도=ANG, 요소=H, 절점=len(nt), 문끝모멘트_Nm=round(M/1e3, 1), 최대_MPa=round(float(v[k]), 1), 틈끝_포함_MPa=round(raw, 1), 위치=[round(float(c), 1) for c in P[k]], p99_MPa=round(float(np.percentile(v[far], 99)), 1), 핀_최대_MPa=round(float(v[pinr & far].max()), 1), 문끝_처짐_mm=round(abs(float(tilt))*(PX-60), 2))
print(json.dumps(R, ensure_ascii=False)); json.dump(R, open(f'{WD}/{job}.json', 'w'), ensure_ascii=False)
