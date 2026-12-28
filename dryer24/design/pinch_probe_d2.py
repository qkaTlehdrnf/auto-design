"""문 경첩 쪽 손가락 탐침 시험 (0~108도). 여는 방향이 기본, 환경변수 DIR=close 면 닫는 방향. W=축에서 셀 거리(mm, 기본 25).
공 모양 탐침 d 가 바깥에서 들어갈 수 있는 자리 중, 문을 4도 더 열었을 때 주변 2 mm 안으로도 피하지 못해 눌리는 자리를 찾는다.
고무 막이는 딱딱한 것으로 보고, 문이 지나가는 곳에서만 비켜난다고 본다.   python probe.py <STL 폴더> [뺄 부품,..]"""
import os, trimesh, numpy as np, sys, matplotlib; matplotlib.use('Agg')
from matplotlib.path import Path
from scipy import ndimage as nd
D = sys.argv[1]; skip = sys.argv[2].split(',') if len(sys.argv) > 2 else []
PX, PY, H = 525., -22., .75
import os; DIR = -1 if os.environ.get("DIR") == "close" else 1; RR = []
X = np.arange(PX - max(85, 0) , 600, H); Y = np.arange(-95, 8, H); ZR = float(os.environ.get('ZR','250')); Z = np.arange(530 - ZR, 530 + ZR + .1, 1.5)
XX, YY = np.meshgrid(X, Y, indexing='ij'); q = np.c_[XX.ravel(), YY.ravel()]
def vox(names):
    V = np.zeros((len(X), len(Y), len(Z)), bool)
    for n in names:
        if n in skip: continue
        import os
        if not os.path.exists(f'{D}/{n}.stl'):
            assert n == 'finger_skirt', n + ' 없음'; continue
        m = trimesh.load(f'{D}/{n}.stl', force='mesh')
        for k, z in enumerate(Z):
            s = m.section(plane_origin=(0, 0, z + .013), plane_normal=(0, 0, 1))
            if s is None: continue
            for e in [s]:
                f = np.zeros(len(q), bool)
                for L in e.discrete: f ^= Path(L[:, :2]).contains_points(q)
                V[:, :, k] |= f.reshape(XX.shape)
    return V
door = vox(['door_ring', 'door_trim', 'door_lens', 'hinge_door', 'door_bowl', 'door_gasket', 'door_magnet'] + [f[:-4] for f in os.listdir(D) if f.startswith(('hinge_barrel','pin_plug_')) and f.endswith('.stl')]); hard = vox(['body', 'control_skin', 'drawer', 'finger_guard', 'hinge_fixed', 'hinge_pin'] + [f'hinge_washer_{i}' for i in (1,2)] + [f'guard_cap_{i}' for i in range(1, 5) if os.path.exists(f'{D}/guard_cap_{i}.stl')]); soft = vox(['finger_skirt'])
hard[:, Y > float(os.environ.get("LAND","5"))+.6, :] = True
_s=[int(v) for v in os.environ.get('SH','0,0,0').split(',')]; _s=(_s+[0])[:3]; door=np.roll(door,_s,(0,1,2))
if _s[0]<0: door[_s[0]:]=False
if _s[0]>0: door[:_s[0]]=door[_s[0]:_s[0]+1]
if _s[1]>0: door[:,:_s[1]]=False
if _s[1]<0: door[:,_s[1]:]=False

def rot(a):
    t = np.radians(-a); dx, dy = XX - PX, YY - PY; x = PX + dx * np.cos(t) - dy * np.sin(t); y = PY + dx * np.sin(t) + dy * np.cos(t)
    i = np.rint((x - X[0]) / H).astype(int); j = np.rint((y - Y[0]) / H).astype(int); ok = (i >= 0) & (i < len(X)) & (j >= 0) & (j < len(Y)); r = np.zeros_like(door); r[ok] = door[i[ok], j[ok]]; return r
A = np.arange(0, 110, float(os.environ.get('STEP', 4))); E = []; DF = nd.distance_transform_edt(~(hard | soft), sampling=(H, H, 1.5))      # 고정 쪽까지 거리
for a in A:
    d = rot(a); E.append(nd.distance_transform_edt(~(hard | soft | d), sampling=(H, H, 1.5)).astype(np.float32))
ball = np.array([[[(i * H) ** 2 + (j * H) ** 2 + (k * 1.5) ** 2 <= 2.3 ** 2 for k in range(-1, 2)] for j in range(-3, 4)] for i in range(-3, 4)])
W = int(os.environ.get('W', 25))
X0 = PX - W
for d in (5.6, 8, 12, 16, 20, 25):
    tot, w = 0, []
    for n in (range(len(A) - 1) if DIR == 1 else range(1, len(A))):
        F = E[n] >= d / 2; lab, _ = nd.label(F); seed = lab[:, 1, :]; C = np.isin(lab, np.unique(seed[seed > 0]))
        T = C & ~nd.binary_dilation(E[n + DIR] >= d / 2, ball); T[np.hypot(XX - PX, YY - PY) > W] = False; T &= DF < d / 2 + 2; T[:, :, :4] = False; T[:, :, -4:] = False
        c = np.argwhere(T)
        if len(c): RR += list(np.hypot(X[c[:, 0]] - PX, Y[c[:, 1]] - PY))
        if len(c): tot += len(c); w.append((int(A[n]), len(c), [round(float(v)) for v in (X[c[:, 0]].min(), X[c[:, 0]].max(), Y[c[:, 1]].min(), Y[c[:, 1]].max(), Z[c[:, 2]].min() - 530, Z[c[:, 2]].max() - 530)]))
    R = np.array(RR); b = [5, 15, 25, 40, 55, 70, 85]; h = np.histogram(R, b)[0]
    print(d, 'mm', tot, {f'{b[i]}~{b[i+1]}': int(h[i]) for i in range(6)}, '최소 거리', round(float(R.min()), 1) if len(R) else None, '각도', (min(x[0] for x in w), max(x[0] for x in w)) if w else ''); print('   ', w); RR.clear()
C0 = E[0].copy(); g = {}
for r0 in (15, 25, 40, 55, 70):
    m = (np.abs(X - (PX - r0)) < 1.2); g[r0] = round(2 * float(C0[m][:, (Y > -28) & (Y < 0)].max()), 1)
print('닫힌 문에서 남는 가장 큰 공 지름 (축에서 거리별)', g)
