"""QA 손끼임 판정 (2026-12-27): 문을 앞뒤·좌우로 틀고 아래로 처뜨린 9자리에서 두 방향 모두 0점이어야 합격.
python pinch_grid.py <step_d2 폴더> [앞뒤 mm=0.8] [좌우 mm=1.1] [처짐 mm=0.9] [동시 작업 수=3]
시작 각도는 1도마다, 비교는 4도 뒤 자세와 한다. 1도 뒤와 비교하면 손가락이 매번 비킨 것으로 보아 끼임을 놓친다 (v15 에서 확인).
산포만큼은 0.55 0.75, 판정 한도는 그 1.5배인 0.8 1.1. 연질 밀봉재(door_seal_soft)는 눌려 비킨다고 보고 뺀다."""
import sys, glob, os, tempfile
from multiprocessing import Pool
import cadquery as cq, trimesh, probe
DOOR = ("door_ring", "door_trim", "door_lens", "door_bowl", "door_gasket", "door_magnet", "hinge_door", "hinge_pin", "hinge_barrel", "pin_plug", "latch_hook")
FIX = ("body", "finger_guard", "guard_cap", "hinge_fixed", "hinge_washer", "hinge_bush", "hinge_tap", "blank_cover", "latch_plug", "sensor_plug", "kick_flap", "control_skin", "band_control")
def job(a):
    K = dict(reach=40, back=5.6, shift=a, step=1.0); ax = ((525., -22.), 530.)
    R = [x for x in probe.run(M, door, *ax, 105, half=250, dias=(5.6, 8, 10, 12, 14, 16, 18, 20, 25), **K) if x[2]]; out = []
    for w, d, k, an, at in R:      # 0.75 mm 격자에서 나온 곳은 0.5 mm 로 그 각도만 다시 본다. 남을 때만 불합격 (v15 의 12 mm 는 격자 탓이었음)
        h = probe.H, probe.HZ; probe.H, probe.HZ = .5, 1.0
        F = [x for x in probe.run(M, door, *ax, min(max(an) + 5, 105), half=126 if abs(at[2] - 530) < 80 else 250, dias=(d,), amin=max(min(an) - 5, 0), **K) if x[0] == w]
        probe.H, probe.HZ = h; out.append((w, d, k, F[0][2], an, at))
    return a, out
if __name__ == "__main__":
    src = sys.argv[1]; fy, fx, sag = [float(v) for v in (sys.argv[2:5] + ["0.8", "1.1", "0.9"][len(sys.argv[2:5]):])]; np_ = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    M, door = {}, []
    with tempfile.TemporaryDirectory() as t:
        for f in sorted(glob.glob(src + "/*.step")):
            n = os.path.basename(f)[:-5]
            if not n.startswith(DOOR + FIX): print("안 넣은 부품:", n); continue
            cq.exporters.export(cq.importers.importStep(f), f"{t}/{n}.stl", tolerance=.03, angularTolerance=.06); M[n] = trimesh.load(f"{t}/{n}.stl", force="mesh")
            if n.startswith(DOOR): door.append(n)
    bad = 0; print("문 쪽:", ", ".join(door)); print(f"앞뒤 ±{fy}, 좌우 ±{fx}, 처짐 {sag}")
    with Pool(np_) as p:
        for sh, R in p.imap(job, [(x, y, -sag) for y in (-fy, 0, fy) for x in (-fx, 0, fx)] + [(0, 0, 0)]):
            n = sum(r[3] for r in R); bad += n > 0
            print(f"좌우 {sh[0]:+g} 앞뒤 {sh[1]:+g}" + ("" if sh[2] or not sag else " (처짐 없음)") + f": {n}점", "; ".join(f"{w} Ø{d} {k}점 → 0.5 mm 격자 {f}점 {min(a):.0f}~{max(a):.0f}도 {[round(v) for v in at]}" for w, d, k, f, a, at in R), flush=True)
    print("판정:", "합격 (9자리와 도면 자리 모두 0점)" if not bad else f"불합격 (10자리 가운데 {bad}자리에서 눌림)")
