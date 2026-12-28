"""D2 숨은 경첩 FEA (말린 눈): 핀 겉 0.3 mm 층을 반지름 방향으로만 단단한 재료로 두어 마찰 없는 접촉처럼 풂 (떨어지는 쪽은 힘 0 이 될 때까지 반복).
핀 속은 휨 강성이 Ø6 과 같게 맞춤. 응력은 요소 적분점 값이라 다른 재료와 섞이지 않음. 사용: STEPDIR=.. python fea16.py <폴더> <문 각도> <요소 mm> [구멍 끝 요소 mm]"""
import sys, os, re, json, math, subprocess, numpy as np, cadquery as cq, gmsh
WD, ANG, H = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); HF = float(sys.argv[4]) if len(sys.argv) > 4 else .6
src = open('/mnt/project-files/dryer24/hp2/fea2.py').read(); ns = dict(os=os, np=np, math=math, subprocess=subprocess)
exec(src[src.index('def write_inp'):src.index('def run_ccx')] + src[src.index('def on_cyl'):src.index('RES =')], ns)
PX, PY, CZ = 525., -22., 530.; V = cq.Vector; SD = os.environ['STEPDIR']
cz = lambda r, a, b: cq.Workplane().add(cq.Solid.makeCylinder(r, b-a, V(PX, PY, a), V(0, 0, 1)))
BOLT = [(523, 454), (528, 485), (528, 575), (523, 606)]; SCR = [(300 + math.sqrt(212**2 - d*d), CZ + d) for d in (-160, -143, 143, 160)]; XS = sum(x for x, z in SCR)/4
I = lambda n: cq.importers.importStep(f'{SD}/{n}.step')
bb = I('hinge_pin').val().BoundingBox(); PZ0, PZ1 = bb.zmin, bb.zmax; EY = CZ - 31
leaf = I('hinge_door').rotate((PX, PY, 0), (PX, PY, 1), ANG); fixed = I('hinge_fixed'); C1 = 2.7
bush = I('hinge_bush_1').union(I('hinge_bush_2')).intersect(cz(20, CZ-30.6, CZ+30.6))      # 턱과 눈 사이는 0.4 띄움
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); vols = []; tag = {}
for n, w in (('f', fixed), ('b', bush), ('l', leaf), ('c', cz(C1, PZ0, PZ1)), ('y', cz(3., PZ0, PZ1).cut(cz(C1, PZ0, PZ1)))):
    p = f'{WD}/{n}_{ANG}_{H}.step'; cq.exporters.export(w, p); a = [(d, t) for d, t in gmsh.model.occ.importShapes(p) if d == 3]; tag[n] = (len(vols), len(vols)+len(a)); vols += a
_, mp = gmsh.model.occ.fragment(vols, []); gmsh.model.occ.synchronize()
part = {n: sorted({t for m in mp[a:b] for d, t in m if d == 3}) for n, (a, b) in tag.items()}
fl = []
for z in (EY, 2*CZ-EY):
    k = gmsh.model.mesh.field.add("Ball")
    for q, v in (("VIn", HF), ("VOut", H), ("XCenter", PX), ("YCenter", PY), ("ZCenter", z), ("Radius", 4.2), ("Thickness", 5)): gmsh.model.mesh.field.setNumber(k, q, v)
    fl.append(k)
k = gmsh.model.mesh.field.add("Min"); gmsh.model.mesh.field.setNumbers(k, "FieldsList", fl); gmsh.model.mesh.field.setAsBackgroundMesh(k)
for q, v in (("Mesh.CharacteristicLengthMax", H), ("Mesh.CharacteristicLengthMin", .25), ("Mesh.ElementOrder", 2), ("Mesh.Algorithm3D", 10), ("Mesh.MeshSizeFromCurvature", 16), ("Mesh.HighOrderOptimize", 2)): gmsh.option.setNumber(q, v)
gmsh.model.mesh.generate(3); nt, X, _ = gmsh.model.mesh.getNodes(); X = X.reshape(-1, 3); et, ec, pt = [], [], []
for n in 'fblcy':
    for t in part[n]:
        T, a, b = gmsh.model.mesh.getElements(3, t); et.append(a[0]); ec.append(b[0].reshape(-1, 10)); pt += [n]*len(a[0])
gmsh.finalize(); et, ec, pt = np.concatenate(et), np.vstack(ec), np.array(pt); used = np.isin(nt, np.unique(ec)); nt, X = nt[used], X[used]
row = {int(n): k for k, n in enumerate(nt)}; con = np.vectorize(row.get)(ec); cen = X[con[:, :4]].mean(1); dz = abs(cen[:, 2]-CZ)
ca, sa = math.cos(math.radians(ANG)), math.sin(math.radians(ANG)); fix = np.concatenate([nt[ns['on_cyl'](X, (x, 0, z), (0, 1, 0), 2.75, tol=.12, span=(-.1, 5.1))] for x, z in BOLT])
g, W15, WD_ = 9.81, float(os.environ.get('W', 15)), 3.6; M = (W15*g*(PX-60) + WD_*g*(PX-300)); FZ = -(W15+WD_)*g; S2 = sum((z-CZ)**2 for x, z in SCR); loads = []
for x, z in SCR:
    d = np.array([x-PX, -26-PY]); c = np.array([d[0]*ca-d[1]*sa, d[0]*sa+d[1]*ca]) + [PX, PY]
    ids = nt[ns['on_cyl'](X, (c[0], c[1], z), (-sa, ca, 0), 2.1, tol=.12, span=(-2.2, 2.2))]; fx = -(M + FZ*(PX-XS))*(z-CZ)/S2
    loads += ns['dist_load'](ids, (fx*ca, fx*sa, FZ/4))
lay = pt == 'y'; cont = lay & (((dz > 31) & (dz < PZ1-CZ)) | ((dz > 17.5) & (dz < 30.6))); dead = lay & ~cont
# 세로 하중: 핀이 위아래로 미끄러지지 않게 층에 약한 전단만 있음 -> 무게는 눈이 부시 턱에 얹히는 대신 약한 층으로 전달 (응력에는 작음)
job = f'h{ANG:g}_{H:g}_{HF:g}'; st = lambda nm, m: f'*ELSET,ELSET={nm}\n' + ''.join(f'{int(e)},\n' for e in et[m])
QP = np.array([[.58541020 if i == j else .13819660 for j in range(4)] for i in range(4)])
sig0 = None
for it in range(8):
    ns['write_inp'](f'{WD}/{job}.inp', nt, X, (et, ec), fix, loads); T = open(f'{WD}/{job}.inp').read(); sec = '*SOLID SECTION,ELSET=EALL,MATERIAL=STEEL\n'; assert sec in T
    new = st('ESL', (pt == 'f') | (pt == 'l')) + st('ECO', pt == 'c') + st('EBU', pt == 'b') + st('ELY', lay & ~dead) + st('EDD', dead) + st('EPR', pt != 'b')
    new += '*SOLID SECTION,ELSET=ESL,MATERIAL=STEEL\n*MATERIAL,NAME=CO\n*ELASTIC\n%g,0.3\n*SOLID SECTION,ELSET=ECO,MATERIAL=CO\n*MATERIAL,NAME=BU\n*ELASTIC\n80000,0.27\n*SOLID SECTION,ELSET=EBU,MATERIAL=BU\n' % (210000*(3/C1)**4)
    new += f'*ORIENTATION,NAME=OR,SYSTEM=CYLINDRICAL\n{PX},{PY},0,{PX},{PY},1\n*MATERIAL,NAME=LY\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n210000,300,300,0,0,0,150,150\n300\n*SOLID SECTION,ELSET=ELY,MATERIAL=LY,ORIENTATION=OR\n*MATERIAL,NAME=DD\n*ELASTIC\n20,0\n*SOLID SECTION,ELSET=EDD,MATERIAL=DD\n'
    T = T.replace(sec, new).replace('*END STEP', '*EL PRINT,ELSET=EPR\nS\n*END STEP'); open(f'{WD}/{job}.inp', 'w').write(T)
    subprocess.run(['ccx', '-i', job], cwd=WD, env=dict(os.environ, OMP_NUM_THREADS="4"), stdout=subprocess.DEVNULL)
    D = [l.split() for l in open(f'{WD}/{job}.dat') if len(l.split()) >= 8 and l.split()[0].isdigit()]
    D = np.array([[float(v) for v in l[:8]] for l in D]); er = {int(e): k for k, e in enumerate(et)}; k_ = np.vectorize(er.get)(D[:, 0].astype(int)); q_ = D[:, 1].astype(int)-1; S = D[:, 2:8]
    P = np.einsum('ij,ijk->ik', QP[q_], X[con[k_][:, :4]])
    # 층의 반지름 방향 응력 (전체 좌표 성분에서 계산)
    U, _S = ns['read_frd'](f'{WD}/{job}.frd'); UA = np.array([U[int(n)][:3] for n in nt]); idx = np.where(cont)[0]; r_ = np.hypot(cen[idx, 0]-PX, cen[idx, 1]-PY); nx, ny = (cen[idx, 0]-PX)/r_, (cen[idx, 1]-PY)/r_
    C = con[idx]; Xe = X[C]; Ur = UA[C][:, :, 0]*nx[:, None] + UA[C][:, :, 1]*ny[:, None]; Rr = np.hypot(Xe[:, :, 0]-PX, Xe[:, :, 1]-PY); Rm = Rr-Rr.mean(1, keepdims=True); eps = (Rm*(Ur-Ur.mean(1, keepdims=True))).sum(1)/(Rm**2).sum(1)
    nd = lay & ~cont; nd[idx] = eps > 0; ch = int((nd != dead).sum()); vm = np.array([ns['vm']((a[0], a[1], a[2], a[3], a[5], a[4])) for a in S]); pp = pt[k_]
    print('반복', it, '바뀜', ch, '/', len(idx), '문쪽 판', round(vm[pp == 'l'].max(), 1), flush=True)
    if ch < .03*len(idx): break
    dead = nd
fp = X[[row[int(n)] for n in fix]]; lp = X[[row[int(l[0])] for l in loads]]
from scipy.spatial import cKDTree
far = (cKDTree(fp).query(P)[0] > 2) & (cKDTree(lp).query(P)[0] > 2); q = P[:, :2]-[PX, PY]; loc = np.c_[q[:, 0]*ca+q[:, 1]*sa+PX, -q[:, 0]*sa+q[:, 1]*ca+PY]; R = dict(각도=ANG, 절점=len(nt))
for n, nm, f in (('l', '문쪽판', 1), ('f', '고정팔', 1), ('c', '핀', (3/C1)**3)):
    m = far & (pp == n); f = f if n != 'c' else 1/((C1/3)*(3/C1)**4); k = np.argmax(np.where(m, vm, 0)); R[nm] = round(vm[k]*f, 1); R[nm+'_곳'] = [round(float(v), 2) for v in (*loc[k], P[k, 2])]
m = far & (pp == 'l'); k = np.argmax(np.where(m, vm, 0)); d = np.linalg.norm(P-P[k], axis=1); R['거리별'] = {a: round(vm[m & (d >= a)].max() if a == 0 else vm[m & (d > a-.2) & (d < a+.2)].max(), 1) for a in (0, .5, 1., 1.5, 2.)}
rr = np.hypot(*q.T); 
for nm, mm in (('구멍끝', (rr < 3.6) & (abs(P[:, 2]-CZ) < 32.5)), ('구멍끝_먼', (rr < 3.6) & (abs(P[:, 2]-CZ) > 32.5)), ('판모서리', (loc[:, 0] < 520))): R[nm] = round(vm[m & mm].max(), 1)
kb = np.argmax(np.where(m & (rr < 3.6), vm, 0)); 
R['구멍끝_거리별'] = {a: round(vm[m & (np.linalg.norm(P-P[kb], axis=1) > a-.2) & (np.linalg.norm(P-P[kb], axis=1) < a+.2)].max(), 1) for a in (.2, .5, 1., 1.5)}
ld = UA[[row[int(l[0])] for l in loads]]; R['처짐_mm'] = round(abs(np.polyfit(lp[:, 2], ld @ np.array([ca, sa, 0]), 1)[0])*(PX-60), 2)
print(json.dumps(R, ensure_ascii=False)); json.dump(R, open(f'{WD}/{job}.json', 'w'), ensure_ascii=False)
