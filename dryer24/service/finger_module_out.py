"""서비스 부서) 냉매 모듈을 뗀 채 덮개를 모두 단 건조기에서 시험 손가락 (지름 12, 길이 80 mm, 손등 자리는 반지름 25 공으로 봄) 이 닿는 부품. python3 finger_module_out.py [칸 mm]
CAD 는 hp10/out/parts STL. 방법: 면을 칸으로 바꾸고, 바깥에서 손이 가는 자리를 구한 뒤 거기서 80 mm 안으로 손가락 중심이 갈 수 있는 자리를 넓힘. 마디가 꺾이는 것으로 보므로 닿는 쪽으로 넉넉함. 전선은 CAD 에 없음. 문은 닫힘, 바닥은 막힘."""
import glob, json, os, sys, numpy as np, trimesh
from scipy import ndimage as nd
sys.dont_write_bytecode = True
from groups import G
H = float(sys.argv[1]) if len(sys.argv) > 1 else 3.; D = "../hp10/out/parts/"; LO = np.array([-66, -66, -3.]); N = np.ceil(np.array([732, 790, 920])/H).astype(int)
MOD = set(G["HP모듈"]+G["모듈덮개"]+["capillary_spool"])-{"harness_drive_cover", "harness_drive_sleeve", "plinth_cassette_seal"}   # 고압선 덮개는 모듈을 뗀 뒤 도로 닮
CAS = {"plinth_filter_cassette"}
pts = {}
for f in sorted(glob.glob(D+"*.stl")):
    n = os.path.basename(f)[:-4]; m = trimesh.load(f); t = m.triangles; p = []
    e = np.linalg.norm(t-np.roll(t, 1, 1), axis=2).max(1); k = np.maximum(1, np.ceil(e/(H*.6))).astype(int)
    for q in np.unique(k):
        a = t[k == q]; i, j = np.meshgrid(np.arange(q+1), np.arange(q+1)); s = (i+j) <= q; u = i[s]/q; v = j[s]/q
        for c in range(0, len(a), 200000//(len(u))+1):
            b = a[c:c+200000//(len(u))+1]; x = b[:, None, 0]+u[None, :, None]*(b[:, None, 1]-b[:, None, 0])+v[None, :, None]*(b[:, None, 2]-b[:, None, 0])
            y = np.floor((x.reshape(-1, 3)-LO)/H).astype(np.int64); y = y[((y >= 0) & (y < N)).all(1)]; p.append(np.unique(np.ravel_multi_index(y.T, N)))
    pts[n] = np.stack(np.unravel_index(np.unique(np.concatenate(p)), N), 1)
out = {}
def run(drop):
    S = np.zeros(N, bool); S[:, :, 0] = True
    for n, p in pts.items():
        if n not in drop: S[tuple(p.T)] = True
    d = nd.distance_transform_edt(~S)*H; h = d >= 25-H/2; lab, _ = nd.label(h); hand = lab == lab[2, 2, -3]
    free = d >= 6-H/2; fin = hand | (nd.distance_transform_edt(~hand)*H <= 25) & free; lab, _ = nd.label(fin); fin = lab == lab[2, 2, -3]
    a, b = nd.generate_binary_structure(3, 1), nd.generate_binary_structure(3, 2)
    for i in range(int(80/H)-int(25/H)+2): fin = nd.binary_dilation(fin, b if i % 2 else a) & free
    r = {}
    for _ in range(int(round(6/H))): fin = nd.binary_dilation(fin, a) & ~S   # 손가락 굵기. 판을 뚫고 건너편을 세지 않게 빈 칸으로만 넓힘
    near = nd.binary_dilation(fin, a)
    for n, p in pts.items():
        if n in drop: continue
        z = near[tuple(p.T)]
        if z.any(): r[n] = (int(z.sum()), ((p[z].min(0))*H+LO).round().tolist(), ((p[z].max(0))*H+LO).round().tolist())
    return r
FL = {"kick_flap"}
for c, x in (("아래 덮개 닫음", set()), ("아래 덮개 엶, 필터 2 낌", FL), ("아래 덮개 엶, 필터 2 뺌", FL | CAS)):
    a, b = run(x), run(x | MOD); new = {n: v for n, v in b.items() if n not in a and not n.startswith("FAST")}
    out[c] = dict(모듈_있을때=[n for n in sorted(a) if not n.startswith("FAST")], 모듈_뗀뒤_새로=new); print("##", c, len(a), "| 뗀 뒤 새로:", json.dumps(new, ensure_ascii=False))
    print("  있을 때 닿는 안쪽 부품:", [n for n in sorted(a) if any(k in n for k in ("drum", "belt", "idler", "motor", "fan", "ebox", "pcb", "harness", "drive", "pump", "pulley", "roller", "evap", "pipe", "compressor"))])
json.dump(out, open("out10/finger_module_out.json", "w"), ensure_ascii=False, indent=1)
