"""2026-12-06 래치 재설계(v2)를 3D 감지기 모델에 넣고 뒷바퀴 시나리오를 다시 돌림. v1(이전) 과 비교.
v2: 트리거 각 0.043 rad (R1 이 꼬리 모서리를 넘는 각, latch/latch_sim.py), 레버 위치/핀 길이 변경.
래치 하중 영향: 1단 사점 오차 e1 = ±0.07 mm (공차 누적 3σ) x F1 38 N = ±2.7 N·mm -> 스프링 예압 18 ± 2.7 N·mm 로 확인."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mech3d import run
V = {'v1 이전': dict(latch='v1', trip_angle=0.025),
     'v2 새 래치': dict(latch='v2', trip_angle=0.043),
     'v2 하중이 풀림 쪽(-15%)': dict(latch='v2', trip_angle=0.043, sear_pre=0.0153),
     'v2 하중이 잠김 쪽(+15%)': dict(latch='v2', trip_angle=0.043, sear_pre=0.0207)}
cases = [('dry', 0, 200), ('wet', 0, 150), ('gravel', 0, 150), ('ice', 0, 150), ('wet', 60, 150), ('dry', 150, 150)]
out = dict(cases=[], false_trigger=[], trace=None)
for s, Tf, Tr in cases:
    row = dict(surface=s, Tfront=Tf, Trear=Tr)
    n = run(s, wheel_pos='rear', Tfront=Tf, Tmax=Tr, t_end=15, record_every=1000, abs_on=False)
    row['none'] = dict(dist=n['dist'], lock=n['max_lock'])
    for k, kw in V.items():
        a = run(s, wheel_pos='rear', Tfront=Tf, Tmax=Tr, t_end=15, record_every=1000, **kw)
        row[k] = dict(dist=a['dist'], trips=a['trips'], lock=a['max_lock'], delay_ms=a['delays_ms'][:3])
    out['cases'].append(row); print(row, flush=True)
for k, kw in V.items():
    for Tr in (40, 60):
        a = run('dry', wheel_pos='rear', Tmax=Tr, t_end=8, record_every=1000, **kw)
        out['false_trigger'].append(dict(variant=k, Trear=Tr, trips=a['trips']))
    a = run('dry', wheel_pos='rear', Tmax=200, stationary=True, t_end=2, record_every=1000, **kw)
    out['false_trigger'].append(dict(variant=k, stationary=True, trips=a['trips']))
print(out['false_trigger'], flush=True)
tr = run('wet', wheel_pos='rear', Tmax=150, t_end=6, record_every=20, latch='v2', trip_angle=0.043)
tn = run('wet', wheel_pos='rear', Tmax=150, t_end=6, record_every=20, abs_on=False)
out['trace'] = dict(v2=tr['rec'], none=tn['rec'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'latch_v2_check.json'), 'w'), ensure_ascii=False)
