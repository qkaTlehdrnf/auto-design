import cadquery as cq, json, sys, os, math
sys.path.insert(0, '.')
from lib import ycyl, box
D = sys.argv[1]; CZ = float(sys.argv[2]); R = float(sys.argv[3]); Y1 = float(sys.argv[4]); DZ = float(sys.argv[5])
P = json.load(open(f'{D}/out/parts.json'))
# 물이 찰 수 있는 최대 공간: 드럼 안 + 앞 칸막이~드럼 입 사이 (펠트 안) + 문 면 (가스켓 y0) 까지의 문 구멍
env = ycyl(2 * R, 95, Y1, 300, CZ).fuse(ycyl(2 * R - 10, 59, 96, 300, CZ)).fuse(ycyl(392, -4, 61, 300, DZ))
HULL = 1
cut = ['drum_lifters_x3', 'door_inner_bowl', 'door_outer', 'door_glass', 'lint_housing', 'lint_filter', 'lint_felt_bridge', 'lint_bridge_spring', 'front_felt_seal', 'front_felt_foam',
       'front_lip_ring', 'front_bulkhead', 'front_panel', 'door_gasket', 'drum_front_ring', 'drum_rear_head', 'drum_shell', 'moisture_bars', 'lint_hall_sensor', 'tank_housing']
env = env.cut(ycyl(350, -8, 36, 300, DZ))  # 닫힌 문 볼 안쪽 (물 못 들어감, 10 CFR 430 D2 3.1)
vol0 = env.Volume() / 1e6; out = {'envelope_L': round(vol0, 2)}
for n in cut:
    f = f'{D}/out/parts/{n}.step'
    if not os.path.exists(f): continue
    s = cq.importers.importStep(f).val()
    i = env.intersect(s); v = i.Volume() / 1e6
    if v > 0.001: out[n] = round(-v, 3); env = env.cut(s)
out['wet_L'] = round(env.Volume() / 1e6, 2)
drum_only = ycyl(2 * R - 1.2, 96, Y1 - 1.5, 300, CZ).Volume() / 1e6
out['drum_geom_L'] = round(drum_only, 2)
print(json.dumps(out, ensure_ascii=False))
