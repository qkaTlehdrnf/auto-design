# 원가 7+8 묶음 QA 입력 (01-01 16:1x UTC): 드럼 뒤 원판 STS430 1.5 -> 1.2, 베어링 집 ADC12 + 덧판 둘 -> 딥드로잉 SPCC 2.0 한 장 (뒤 덕트가 옛 덧판 2.0 에 맞춰 있어 2.0) (bearing_cup_press)
import cadquery as cq, os, math, shutil
D = '/mnt/project-files/dryer24/hp10/out/parts/'
O = os.path.dirname(os.path.abspath(__file__)) + '/'
V = cq.Vector
CX, CZ = 300.0, 538.0
def ytube(od, idd, y0, y1, x=CX, z=CZ):
    s = cq.Solid.makeCylinder(od / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))
    return s.cut(cq.Solid.makeCylinder(idd / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))) if idd > 0 else s
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
L = lambda n: cq.importers.importStep(D + n + '.step').val()
head = L('drum_rear_head').cut(cq.Solid.makeCylinder(276.2, 0.3, V(CX, 563.5, CZ), V(0, 1, 0)))
# 잔 (뒤벽 뒷면 y586~588 판 바깥 Ø300 = 옛 뒤 덧판 자리, 점용접 12) + 베어링 통 (바깥 Ø51, 안 Ø47 사이징, y586~610) + 안으로 접은 턱 (안 Ø41, y592~594, 6204 바깥륜 받침)
cup = ytube(300, 51, 586.0, 588.0).fuse(ytube(51, 47, 586.0, 610.0)).fuse(ytube(51, 41, 592.0, 594.0))
# 17:1x QA 1차 불합격 (기울기 0.148°, 축 134 N/mm) -> 고칠 길 (가): 뒤판 잇는 통 bearing_cup_tie (SPCC 1.5 딥드로잉 모자: 통 바깥 Ø114 y588~646.2, 뒤 끝 판 안 Ø80 y644.7~646.2 (뒤판 앞면에 닿음, 나사는 뒤에서), M5 DIN 929 셋 = 옛 scr_bhr 자리 r49, 90+120k°), 앞 끝은 잔 판에 프로젝션 용접 6
tie = ytube(114, 111, 588.0, 646.2).fuse(ytube(114, 80, 644.7, 646.2))
for k in range(3):
    a_ = math.radians(90 + 120 * k)
    x_, z_ = CX + 49 * math.cos(a_), CZ + 49 * math.sin(a_)
    tie = tie.cut(cq.Solid.makeCylinder(2.75, 2.0, V(x_, 644.3, z_), V(0, 1, 0)))
    tie = tie.fuse(ytube(8.0, 5.0, 640.7, 644.7, x_, z_))
bh = L('rear_bulkhead'); rd = L('rear_duct')
for n, s in (('rear_panel_stiffener', L('rear_panel_stiffener')), ('rear_panel', L('rear_panel')), ('circlip', L('circlip_DIN471_20')), ('rear_duct', rd), ('rear_bulkhead', bh), ('drum_hub', L('drum_hub')), ('bearing_6204', L('bearing_6204'))):
    for cn, c in (('cup', cup), ('tie', tie)):
        d = c.distance(s); v = c.intersect(s).Volume() if d < 1e-3 else 0
        print(cn, '~', n, round(d, 2), 'mm3', round(v, 1))
print('head vol cm3', round(head.Volume() / 1000, 1), 'was', round(L('drum_rear_head').Volume() / 1000, 1), 'cup cm3', round(cup.Volume() / 1000, 1), 'solids', len(cup.Solids()))
print('tie cm3', round(tie.Volume() / 1000, 1), 'cup~tie', round(cup.distance(tie), 2))
for n, s in (('drum_rear_head_t12', head), ('bearing_cup_press', cup), ('bearing_cup_tie', tie)):
    cq.exporters.export(cq.Workplane().add(s), O + n + '.step')
for n in ('drum_shell', 'drum_spider', 'drum_hub', 'bearing_6204', 'rear_bulkhead', 'rear_duct', 'rear_felt_seal', 'rear_felt_foam', 'drum_lifters_x3', 'drum_front_ring', 'pipe_suction', 'pipe_discharge', 'rear_panel', 'rear_panel_stiffener'):
    if os.path.exists(D + n + '.step'): shutil.copy(D + n + '.step', O + 'ctx_' + n + '.step')
