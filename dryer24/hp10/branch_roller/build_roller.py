# 가지: 드럼 뒤를 베어링 대신 롤러 둘로 받치기 (생산기술 원가 A, 01-01 16:0x UTC). 본 조립체 (out/parts) 는 그대로 두고 읽기만.
# 돌리기: cd /tmp && python3 /mnt/project-files/dryer24/hp10/branch_roller/build_roller.py
import cadquery as cq, math, os, json, sys
from concurrent.futures import ProcessPoolExecutor
D = '/mnt/project-files/dryer24/hp10/out/parts/'
O = '/mnt/project-files/dryer24/hp10/branch_roller/parts/'
V = cq.Vector
CX, CZ = 300.0, 538.0
R_SHELL = 278.0
R_ROLL = 25.0
ANG = 52.5
REMOVE = ['drum_spider', 'drum_hub', 'bearing_6204', 'circlip_DIN471_20', 'bearing_cup_press', 'bearing_cup_tie', 'tie_weldnut_1', 'tie_weldnut_2', 'tie_weldnut_3']   # 3판: 본 조립체가 베어링 잔 2판 (39절) 이 된 뒤

def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def ytube(od, idd, y0, y1, x, z):
    s = cq.Solid.makeCylinder(od / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))
    if idd > 0:
        s = s.cut(cq.Solid.makeCylinder(idd / 2, y1 - y0, V(x, y0, z), V(0, 1, 0)))
    return s

def place(s, side):
    # 지역 좌표: 드럼 축 (0,0), 바로 아래 (-z) 가 롤러 쪽. side +1 = 오른쪽 (앞에서 봐서), -1 = 왼쪽
    return s.rotate(V(0, 0, 0), V(0, 1, 0), -side * ANG).translate(V(CX, 0, CZ))

RC = R_SHELL + R_ROLL
NEW = {}
PA_LOC = {}
# 2판 (17:4x UTC): 생산기술 판정 셋 (나사는 작업대에서 뒤로, 축 머리 앞 + 뒤 뺨 M6 용접 너트, 옆 살·넓은 발·옆판 선반), 인증 (접지 접점 가운데), 성능·전장 (바퀴 Ø50 단단한 수지, 구름 저항 0.006 이하)
for side, tag in ((1, 'R'), (-1, 'L')):
    parts = {}
    tyre = ytube(2 * R_ROLL, 22.0, 526.0, 544.0, 0, -RC).fuse(ytube(22.0, 8.0, 525.0, 545.0, 0, -RC))
    tyre = tyre.cut(cq.Solid.makeCylinder(R_ROLL + 1.0, 2.0, V(0, 526.0, -RC), V(0, 1, 0)).cut(cq.Solid.makeCone(R_ROLL - 2.0, R_ROLL, 2.0, V(0, 526.0, -RC), V(0, 1, 0))))
    parts['rear_roller_' + tag] = (tyre, 'PA66-GF30 바퀴 Ø50 (대전 방지 10^6~10^9 Ω) + 608ZZ 볼베어링 압입',
        'COTS 드럼 롤러 Ø50 폭 18, 앞 모서리 R2 (드럼 넣을 때 타고 넘음). 도면: 구름 저항 ≤0.006 (459 N 에서 하나 재기), 두 롤러 지름 차 ≤0.2, 10년 닳음·눌린 자국 ≤0.3, 좌우 높이 차 ≤0.5 (성능·생산기술)')
    parts['rear_roller_axle_' + tag] = (ytube(8.0, 0, 513.0, 549.0, 0, -RC).fuse(ytube(6.0, 0, 549.0, 555.0, 0, -RC)).fuse(ytube(13.0, 0, 513.0, 517.0, 0, -RC)),
        '어깨 볼트 M6 / 어깨 Ø8 h8 (ISO 7379)', '뒤 롤러 축: 머리는 앞 (y513~517, 드럼을 뺀 뒤 앞에서 Ø16 공구), 뒤 뺨 뒷면 M6 용접 너트 + 풀림 막는 수지 점')
    parts['rear_roller_spacer_f_' + tag] = (ytube(14.0, 8.4, 521.0, 525.0, 0, -RC), '강 스페이서', '표준품')
    parts['rear_roller_spacer_r_' + tag] = (ytube(14.0, 8.4, 545.0, 549.0, 0, -RC), '강 스페이서', '표준품')
    parts['rear_roller_axnut_' + tag] = (ytube(10.0, 6.0, 551.0, 555.0, 0, -RC), 'DIN 929 M6 용접 너트', '뒤 뺨 뒷면')
    rout = RC + R_ROLL + 3.0
    cheek_f = box(-30, 30, 519.0, 521.0, -(rout + 2.0), -(RC - 14.0))
    cheek_r = box(-30, 30, 549.0, 551.0, -(rout + 2.0), -(RC - 14.0))
    top = box(-30, 30, 519.0, 569.0, -(rout + 2.0), -rout)
    wall = box(-30, 30, 567.0, 569.0, -(rout + 2.0), -300.0)
    side_l = box(-30, -28, 519.0, 584.8, -(rout + 2.0), -300.0)
    side_r = box(28, 30, 519.0, 584.8, -(rout + 2.0), -300.0)
    leg = box(-30, 30, 567.0, 584.8, -302.0, -300.0)
    foot = box(-30, 30, 582.8, 584.8, -343.0, -282.0)
    brk = cheek_f.fuse(cheek_r).fuse(top).fuse(wall).fuse(side_l).fuse(side_r).fuse(leg).fuse(foot)
    PA_LOCAL = cheek_f.fuse(top).fuse(cheek_r).intersect(box(-28, 28, 500.0, 600.0, -400.0, -200.0)).fuse(top)
    # 3판 생산기술 4: 뒤 뺨 Ø6.4 (어깨 Ø8 이 걸려 축이 조여짐), 앞 뺨 Ø8.1
    brk = brk.cut(cq.Solid.makeCylinder(4.05, 2.0, V(0, 519.0, -RC), V(0, 1, 0))).cut(cq.Solid.makeCylinder(3.2, 2.0, V(0, 549.0, -RC), V(0, 1, 0)))
    SPOTS = [(-14.0, 292.0), (14.0, 292.0), (16.0, 312.0)] if tag == 'R' else [(-14.0, 292.0), (14.0, 292.0), (-16.0, 312.0)]
    for (u, r) in SPOTS:
        brk = brk.cut(cq.Solid.makeCylinder(2.75, 2.0, V(u, 582.8, -r), V(0, 1, 0)))
    parts['rear_roller_bracket_' + tag] = (brk, 'SPCC 2.0 (아연 니켈 도금)', '프로그레시브 프레스 ㄷ 굽힘, 옆 살을 앞 뺨부터 발까지, 발 반지름 282~343 (생산기술 2판 안)')
    dbl = box(-30, 30, 586.0, 587.6, -343.0, -283.0)
    for (u, r) in SPOTS:
        dbl = dbl.cut(cq.Solid.makeCylinder(2.75, 1.6, V(u, 586.0, -r), V(0, 1, 0)))
    parts['rear_wall_doubler_' + tag] = (dbl, 'SPCC 1.6', '레이저 + 뒤벽 뒷면에 점용접 6')
    for i, (u, r) in enumerate(SPOTS):
        parts['rear_roller_weldnut_%s_%d' % (tag, i + 1)] = (ytube(8.0, 5.0, 578.8, 582.8, u, -r).fuse(ytube(12.0, 5.0, 581.8, 582.8, u, -r)), 'DIN 929 M5 용접 너트', '받침 발 앞면 (생산기술 가)')
        parts['scr_rear_roller_%s_%d' % (tag, i + 1)] = (ytube(5.0, 0, 579.8, 587.6, u, -r).fuse(ytube(8.5, 0, 587.6, 591.1, u, -r)),
            'M5x8 8.8 플랜지 머리 + 톱니 (접지 길), 4.5 ±0.4 N·m', '뒤 (+y) 에서 덧판·뒤벽·발을 지나 발 앞 용접 너트로. 뒤벽을 본체에 넣기 전 작업대에서 조임 (받침은 수리 때 안 뗌, 롤러만 앞에서 바꿈)')
    tb = box(-8, 8, 566.0, 582.8, -(R_SHELL - 0.0), -(R_SHELL - 5.0)).fuse(box(-8, 8, 576.0, 582.8, -284.0, -(R_SHELL - 0.0)))
    parts['rear_thrust_pad_' + tag] = (tb, 'POM (윤활 등급)', '드럼 뒤 밀림 받이, 받침 발에 딸깍. 드럼이 뒤로 1.0 mm 밀리면 닿음 (성능 조건 ±1.5)')
    for k, (s, m, note) in parts.items():
        NEW[k] = (place(s, side), m, note)
    PA_LOC[tag] = PA_LOCAL
# 3판 생산기술 1: 발 판을 넓힘 (R x500~595 / L x6~100, z306~400, y582.8~584.8), 드럼 축 반지름 283 안 비움. 받침 한 장으로 못 접음 -> 두 조각 점용접 (설계 3판: A = 앞 뺨 + 바깥 판 + 뒤 뺨 (ㄷ 한 번 접기), B = 옆 살 둘 + 벽 + 다리 + 발 (벽에서 옆 살을 접음). 생산기술 안 (뒤 뺨을 B 로) 은 이 그림에서 뒤 뺨이 벽과 16 mm 떨어져 바깥 판·옆 살로만 이어져 B 가 두 덩이가 되므로 바꿈 -> 생산기술 판정)
for side, tag in ((1, 'R'), (-1, 'L')):
    k = 'rear_roller_bracket_' + tag
    x0, x1 = (500.0, 595.0) if side == 1 else (6.0, 100.0)
    bf = box(x0, x1, 582.8, 584.8, 306.0, 400.0).cut(cq.Solid.makeCylinder(283.0, 10.0, V(CX, 578.0, CZ), V(0, 1, 0)))
    for i in range(3):
        c = NEW['rear_roller_weldnut_%s_%d' % (tag, i + 1)][0].BoundingBox().center
        bf = bf.cut(cq.Solid.makeCylinder(2.75, 3.0, V(c.x, 582.0, c.z), V(0, 1, 0)))
    allb = NEW[k][0].fuse(bf)
    pa = place(PA_LOC[tag], side)
    pb = allb.cut(pa)
    pa = allb.intersect(pa)
    NEW[k] = (pb.clean(), NEW[k][1], '3판: 받침 B 조각 (옆 살 둘 + 벽 + 다리 + 넓힌 발 x%.0f~%.0f z306~400; 생산기술 3판 1·4). 셋째 용접 너트는 접기 전에' % (x0, x1))
    NEW['rear_roller_bracket_a_' + tag] = (pa.clean(), 'SPCC 2.0 (아연 니켈 도금)', '3판: 받침 A 조각 (앞 뺨 Ø8.1 + 바깥 판 + 뒤 뺨 Ø6.4, ㄷ 접기), B 조각 옆 살에 점용접 (뺨 테두리 넷·바깥 판 둘)')
# 옆판까지 선반 SPCC 2.0 (z352~354, y519~583) + 옆판 쪽 세운 살 (옆판 안면에 닿음) + 옆판 나사 둘 (바깥에서, 살 안쪽 용접 너트)
for side, tag in ((1, 'R'), (-1, 'L')):
    if side == 1:
        sh = box(562.0, 599.2, 519.0, 583.0, 345.0, 347.0).fuse(box(597.2, 599.2, 519.0, 583.0, 347.0, 376.0))
        xs0, xs1, xn0, xn1 = 599.2, 605.0, 593.2, 597.2
    else:
        sh = box(0.8, 38.0, 519.0, 583.0, 345.0, 347.0).fuse(box(0.8, 2.8, 519.0, 583.0, 347.0, 376.0))
        xs0, xs1, xn0, xn1 = -5.0, 0.8, 2.8, 6.8
    for yy in (530.0, 556.0):
        sh = sh.cut(cq.Solid.makeCylinder(2.75, 2.0, V(597.2 if side == 1 else 0.8, yy, 366.0), V(1, 0, 0)))
        nut = cq.Solid.makeCylinder(4.0, 4.0, V(xn0, yy, 366.0), V(1, 0, 0)).cut(cq.Solid.makeCylinder(2.5, 4.0, V(xn0, yy, 366.0), V(1, 0, 0)))
        NEW['rear_shelf_weldnut_%s_%d' % (tag, int(yy))] = (nut, 'DIN 929 M5 용접 너트', '선반 세운 살 안쪽')
        if side == 1:
            scr = cq.Solid.makeCylinder(2.5, 600.0 - xn0, V(xn0, yy, 366.0), V(1, 0, 0)).fuse(cq.Solid.makeCylinder(4.25, 3.0, V(600.0, yy, 366.0), V(1, 0, 0)))
        else:
            scr = cq.Solid.makeCylinder(2.5, xn1 + 0.1, V(-0.1, yy, 366.0), V(1, 0, 0)).fuse(cq.Solid.makeCylinder(4.25, 3.0, V(-3.1, yy, 366.0), V(1, 0, 0)))
        NEW['scr_rear_shelf_%s_%d' % (tag, int(yy))] = (scr, 'M5x8 낮은 둥근 머리 (옆판 나사와 같은 것) + 톱니', '옆판 바깥에서 선반 세운 살 용접 너트로')
    NEW['rear_roller_shelf_' + tag] = (sh, 'SPCC 2.0', '롤러 받침 ~ 옆판 선반 (생산기술 다: 밀림 0.11 mm, 약 100 MPa), 받침 바깥 판에 점용접 4, 옆판에 M5 바깥 나사 둘 (앞 롤러 받침과 같은 나사)')
# 드럼 접지 접점을 가운데로 (인증 246: 가장자리는 10년 약 2,700 km 문지름 -> 반지름 0, 법률 74: 금속·흑연만) + 뒤벽 가운데 ~ 뒤판 사이통 (없어진 scr_bhr 대신, 생산기술)
NEW['rb_center_spacer'] = (ytube(20.0, 5.5, 586.0, 646.2, CX, CZ), '강관 Ø20x1.5 (양끝 면 가공)', '뒤벽 가운데 ~ 뒤판 사이통: 뒤 덕트 가운데 구멍 (r60) 을 지남. 뒤판 뒤에서 M5x70 으로 뒤벽 앞 용접 너트까지')
NEW['rb_center_weldnut'] = (ytube(12.0, 5.0, 580.8, 584.8, CX, CZ), 'DIN 929 M5 용접 너트', '뒤벽 앞면 가운데')
NEW['scr_rb_center'] = (ytube(5.0, 0, 582.0, 647.0, CX, CZ).fuse(ytube(8.5, 0, 647.0, 650.5, CX, CZ)), 'M5x70 8.8 + 톱니', '뒤판 뒤에서, 사이통을 지나 뒤벽 가운데 용접 너트로')
NEW['drum_earth_contact'] = (ytube(14.0, 8.0, 568.5, 580.8, CX, CZ).fuse(ytube(8.0, 0, 565.0, 570.0, CX, CZ)), '황동 통 + 압축 스프링 + 은 흑연 단추 Ø8 (예압 2 N)', '드럼 접지 접점: 뒤 원판 가운데 (반지름 0, 문지르는 길 0) 를 단추가 누름. 통은 뒤벽 가운데 용접 너트에 나사로 (사이통 나사와 같은 축), 접지 = 단추 → 통 → 뒤벽 → 사이통 → 뒤판. 서비스: 드럼 뺀 뒤 앞에서 돌려 뺌')
# 뒤 원판 가운데 (스파이더가 있던 자리) 는 맨 STS: 접점 자리 Ø30 안 흡기 구멍 없음 (지금 구멍은 r150~225 라 그대로)

# 3판 생산기술 2·3: 선반 끝 날개 14 (받침 바깥 판 바깥면에 눕혀 점용접 4) + 세운 살 ~ 뒤벽 앞 테두리 이음 자리 (y570~580, 4판: z345~376 에 1 mm 눌러 낸 자리, 점용접 둘 사이 18 이상)
for side, tag in ((1, 'R'), (-1, 'L')):
    wing = place(box(16.0, 30.0, 525.0, 580.0, -(RC + R_ROLL + 5.0 + 2.0), -(RC + R_ROLL + 5.0)) if side == 1 else box(-30.0, -16.0, 525.0, 580.0, -(RC + R_ROLL + 5.0 + 2.0), -(RC + R_ROLL + 5.0)), side)
    pad = box(596.2, 597.2, 570.0, 580.0, 345.0, 376.0) if side == 1 else box(2.8, 3.8, 570.0, 580.0, 345.0, 376.0)
    k = 'rear_roller_shelf_' + tag
    NEW[k] = (NEW[k][0].fuse(wing).fuse(pad), NEW[k][1], NEW[k][2] + '; 3판: 끝 날개 14 를 받침 바깥 판에 눕혀 점용접 4 (살 모서리로만 닿던 것), 세운 살에 1 mm 눌러 낸 자리로 뒤벽 앞 테두리에 점용접 2 (y575, z366)')
_sof = [cq.importers.importStep(D + n + '.step').val().BoundingBox() for n in ('rb_standoff_1', 'rb_standoff_2', 'rb_standoff_3')]
for tag in ('L', 'R'):
    k = 'rear_roller_shelf_' + tag
    sh = NEW[k][0].cut(NEW['rear_roller_bracket_' + tag][0]).cut(NEW['rear_roller_bracket_a_' + tag][0]).cut(cq.importers.importStep(D + 'rear_bulkhead.step').val()).cut(cq.importers.importStep(D + ('side_panel_R' if tag == 'R' else 'side_panel_L') + '.step').val())
    sh = max(sh.Solids(), key=lambda q: q.Volume())
    NEW[k] = (sh, NEW[k][1], NEW[k][2])
    k = 'rear_wall_doubler_' + tag
    sh = NEW[k][0]
    for b in _sof:
        sh = sh.cut(box(b.xmin - 1.0, b.xmax + 1.0, b.ymin - 1.0, b.ymax + 1.0, b.zmin - 1.0, b.zmax + 1.0))
    NEW[k] = (sh, NEW[k][1], NEW[k][2])
# 맞춤: 받침 발은 뒤벽 비드 자리를 따냄, 왼 덧판은 뒤 칸막이 모서리 덧판을 피함, 뒤벽에 M5 구멍 Ø5.5
_bh0 = cq.importers.importStep(D + 'rear_bulkhead.step').val()
_rcd = cq.importers.importStep(D + 'rb_corner_doubler.step').val().BoundingBox()
for tag in ('L', 'R'):
    k = 'rear_roller_bracket_' + tag
    _c = NEW[k][0].cut(_bh0)
    print(k, 'solids', [round(q.Volume()) for q in _c.Solids()])
    NEW[k] = (max(_c.Solids(), key=lambda q: q.Volume()), NEW[k][1], NEW[k][2] + '; 발 뒤면에 뒤벽 비드 자리 따냄')
k = 'rear_wall_doubler_L'
NEW[k] = (NEW[k][0].cut(box(_rcd.xmin - 1.0, _rcd.xmax + 1.0, _rcd.ymin - 1.0, _rcd.ymax + 1.0, _rcd.zmin - 1.0, _rcd.zmax + 1.0)), NEW[k][1], NEW[k][2] + '; 뒤 칸막이 모서리 덧판 자리 따냄')
_HOLES = [NEW[n][0].BoundingBox().center for n in NEW if n.startswith('scr_rear_roller_') or n == 'scr_rb_center']
# 뒤벽 가운데 베어링 구멍 메움 (같은 금형에서 구멍 펀치만 뺌)
bh = cq.importers.importStep(D + 'rear_bulkhead.step').val()
hole_fill = cq.Solid.makeCylinder(70.0, 1.2, V(CX, 584.8, CZ), V(0, 1, 0)).cut(bh)
NEW_BH = bh.fuse(hole_fill)
for c in _HOLES:
    NEW_BH = NEW_BH.cut(cq.Solid.makeCylinder(2.75, 3.0, V(c.x, 583.5, c.z), V(0, 1, 0)))

SIDE = {}
for tag, nm in (('R', 'side_panel_R'), ('L', 'side_panel_L')):
    sp = cq.importers.importStep(D + nm + '.step').val()
    for yy in (530.0, 556.0):
        sp = sp.cut(cq.Solid.makeCylinder(2.75, 12.0, V(594.0 if tag == 'R' else -6.0, yy, 366.0), V(1, 0, 0)))
    SIDE[nm] = sp

# 4판 (01-01 23:3x UTC): 생산기술 rear_roller/v3 세 조각 STEP 으로 받침을 바꿈 (A = 앞 뺨 + 바깥 판 + 뒤 뺨 ㄷ + 뺨 옆 혀 10, C = 옆 살 둘 + 바닥 ㄷ, 발 = 평판; A·C 좌우 같은 부품). 설계가 그린 두 조각은 버림
_MV = '/mnt/project-files/dryer24/mfg/check/rear_roller/v3/out/'
for tag in ('L', 'R'):
    for k in ('rear_roller_bracket_' + tag, 'rear_roller_bracket_a_' + tag):
        NEW.pop(k, None)
    _A = cq.importers.importStep(_MV + 'rear_roller_bracket_a_%s.step' % tag).val()
    _C = cq.importers.importStep(_MV + 'rear_roller_bracket_c_%s.step' % tag).val()
    _F = cq.importers.importStep(_MV + 'rear_roller_bracket_foot_%s.step' % tag).val()
    _F = max(_F.cut(_bh0).Solids(), key=lambda q: q.Volume())
    NEW['rear_roller_bracket_a_' + tag] = (_A, 'SPCC 2.0 (묶은 뒤 아연 니켈 도금)', '생산기술 v3 A: 앞 뺨 Ø8.1 + 바깥 판 + 뒤 뺨 Ø6.4 (ㄷ), 뺨 옆 혀 10 에 점용접 8 로 C 에. 좌우 같은 부품')
    NEW['rear_roller_bracket_c_' + tag] = (_C, 'SPCC 2.0', '생산기술 v3 C: 옆 살 둘 + 바닥 (ㄷ), 바닥을 발 위에 눕혀 점용접 4, 셋째 너트 자리 Ø15 구멍. 좌우 같은 부품')
    NEW['rear_roller_bracket_' + tag] = (_F, 'SPCC 2.0', '생산기술 v3 발 (평판, 용접 너트 셋, 좌우 다름). 차례: 너트 -> C 를 발에 -> A 를 C 에 -> 선반, 도금은 묶은 뒤')
    k = 'rear_roller_shelf_' + tag
    _sh = NEW[k][0]
    for _d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 0, 0)):
        _sh = _sh.cut(_C.translate(V(*_d))).cut(_A.translate(V(*_d)))
    NEW[k] = (max(_sh.Solids(), key=lambda q: q.Volume()), NEW[k][1], NEW[k][2] + '; 4판: C 자리에서 1 mm 물림 (생산기술)')
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    for f in os.listdir(O):
        os.remove(O + f)
    meta = {}
    for k, (s, m, note) in NEW.items():
        cq.exporters.export(cq.Workplane().add(s), O + k + '.step')
        meta[k] = dict(material=m, note=note, volume_cm3=round(s.Volume() / 1000, 2), solids=len(s.Solids()))
    cq.exporters.export(cq.Workplane().add(NEW_BH), O + 'rear_bulkhead.step')
    for nm, sp in SIDE.items():
        cq.exporters.export(cq.Workplane().add(sp), O + nm + '.step')
    meta['rear_bulkhead'] = dict(material='SECC 1.2 (가운데 베어링 구멍 없앰)', volume_cm3=round(NEW_BH.Volume() / 1000, 2), solids=len(NEW_BH.Solids()), note='본 조립체 뒤벽 + 구멍 메움')
    for nm in SIDE: meta[nm] = dict(material='SECC 0.8 (본 조립체 + 선반 나사 구멍 둘)', note='', volume_cm3=0, solids=1)
    meta['_removed'] = REMOVE
    json.dump(meta, open(O + '../parts_branch.json', 'w'), ensure_ascii=False, indent=1)
    print('new', len(NEW), [(k, v['solids']) for k, v in meta.items() if k[0] != '_' and v['solids'] != 1])
