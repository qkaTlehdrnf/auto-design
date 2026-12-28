"""새 래치에서 트리거 핀 아래 틈을 0.3 -> 0.2 mm 로 줄이면 자갈/빙판 잠김 시간이 돌아오는지 확인."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mech3d import run
out = []
for s in ('gravel', 'ice', 'wet'):
    for gap in (0.3, 0.2):
        a = run(s, wheel_pos='rear', Tmax=150, t_end=15, record_every=1000, latch='v2', trip_angle=0.043, pin_gap=gap)
        out.append(dict(surface=s, pin_gap=gap, dist=a['dist'], lock=a['max_lock'], trips=a['trips'])); print(out[-1], flush=True)
for gap in (0.2,):
    for Tr in (40, 60):
        a = run('dry', wheel_pos='rear', Tmax=Tr, t_end=8, record_every=1000, latch='v2', trip_angle=0.043, pin_gap=gap)
        out.append(dict(false_check=True, Trear=Tr, pin_gap=gap, trips=a['trips'])); print(out[-1], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'latch_v2_gap.json'), 'w'))
