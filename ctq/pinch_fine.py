"""합격한 모양에서 가장 빡빡한 자리를 0.5 mm 격자로 전체 각도 다시 보기 (격자가 끼임을 놓칠 수도 있어서, QA 2026-12-27).
python pinch_fine.py <step 폴더> [동시 작업 수=2] [자리 수=4]   각도를 셋으로 나눠 (4도씩 겹침) 따로 돌림. 네 자리에 코어 4개로 약 40분. 한 자리에 메모리 약 3 GB"""
import sys, glob, os, tempfile
from multiprocessing import Pool
import cadquery as cq, trimesh, probe
from pinch_grid import DOOR, FIX
def job(a):
    sh, d, a0, a1 = a; probe.H, probe.HZ = .5, 1.0
    return a, [x for x in probe.run(M, door, (525., -22.), 530., a1, half=250, dias=d, reach=40, back=5.6, shift=sh, step=1.0, amin=a0) if x[2]]
if __name__ == "__main__":
    M, door = {}, []
    with tempfile.TemporaryDirectory() as t:
        for f in sorted(glob.glob(sys.argv[1] + "/*.step")):
            n = os.path.basename(f)[:-5]
            if not n.startswith(DOOR + FIX): continue
            cq.exporters.export(cq.importers.importStep(f), f"{t}/{n}.stl", tolerance=.03, angularTolerance=.06); M[n] = trimesh.load(f"{t}/{n}.stl", force="mesh")
            if n.startswith(DOOR): door.append(n)
    S = [(0, .8, -.9), (1.1, .8, -.9), (-1.1, .8, -.9), (0, 0, 0)][:int(sys.argv[3]) if len(sys.argv) > 3 else 4]
    D = (5.6, 8, 10, 12, 14, 16, 18, 20, 25); bad = 0
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as p:
        for a, R in p.imap(job, [(s, D, a0, a1) for s in S for a0, a1 in ((0, 38), (34, 72), (68, 105))]): bad += bool(R); print(a[0], f"{a[2]}~{a[3]}도", R or "0점", flush=True)
    print("판정:", "0.5 mm 에서도 모두 0점" if not bad else "눌림 있음")
