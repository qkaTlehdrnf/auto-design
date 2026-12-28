"""24인치 건조기 상세 설계 (부품 하나하나, 체결 부품 포함).

실행: python3 build.py  ->  out/parts/*.step|stl, out/fasteners.json, out/parts.json, out/flats/*.dxf
조립 순서(STEPS)와 삽입 방향은 checks.py 가 쓴다.
"""
import math, os, json, sys
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from beltpath import loop

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# ---------------------------------------------------------------- 주요 치수
W, D, H = 600.0, 600.0, 850.0
T = 0.8
CX, CZ = 300.0, 460.0
R_DR = 270.0
DR_Y0, DR_Y1 = 75.0, 515.0
MX, MZ = 380.0, 100.0
BELT_Y0, BELT_Y1 = 325.0, 335.0
IDL = (348.0, 136.0)          # 아이들러 축
PIV = (360.0, 80.0)           # 아이들러 암 피벗
EXX = 520.0                   # 배기 덕트 중심 X
ROLL = [(CX - 295 * math.sin(math.radians(40)), CZ - 295 * math.cos(math.radians(40))),
        (CX + 295 * math.sin(math.radians(40)), CZ - 295 * math.cos(math.radians(40)))]

STEPS = []   # (번호, 제목, 방향, 이동거리, 작업대 조립 여부)
def step(no, title, direction, travel, bench=False, pre=None, allow=()):
    """direction 으로 travel 만큼 밀어 넣어 최종 위치에 온다. pre=(방향, 거리) 는 그 전에 거치는 구간.
    allow: 실제로는 변형되며 지나가는 접촉 (예: 스냅링을 벌려 끼움)."""
    STEPS.append(dict(no=no, title=title, dir=direction, travel=travel, bench=bench, pre=pre, allow=list(allow)))

base_holes = []   # 바닥판에 뚫을 구멍 (x, y, d)
def base_pilot(x, y, d=3.5):
    base_holes.append((x, y, d))

SECC, SPCC, STS = "SECC 아연도 강판", "SPCC 냉연 강판", "STS430 스테인리스"
LASER = "레이저 절단 + 절곡"

# =========================================================== 1. 바닥판, 다리
step(1, "바닥판에 웰드너트와 조절 다리", (0, 0, 1), 60)
FEET = [(40, 40), (560, 40), (40, 560), (560, 560)]
for i, (x, y) in enumerate(FEET):
    base_holes.append((x, y, 10.5))
    add(f"weld_nut_M10_{i+1}", cyl_axis(17, (x, y, 12), (x, y, 20)).cut(cyl_axis(10, (x, y, 11), (x, y, 21))),
        "강 (프로젝션 용접)", "표준품 M10 웰드너트", 1, kind="cots")
    add(f"leveling_foot_{i+1}", union(cyl_axis(40, (x, y, 0), (x, y, 8)), cyl_axis(10, (x, y, 8), (x, y, 21))),
        "강 + 고무 패드", "표준품 M10 조절발", 1, kind="cots")

# =========================================================== 2. 전기함
step(2, "전기함과 SSR·릴레이·전원 부품", (0, 0, -1), 200)
eb = Sheet(170, 120, 1.0, (55, 470, 21.2), (1, 0, 0), (0, 0, 1))
for e in ("u0", "u1", "v0", "v1"):
    eb.flange(e, 88.8)
EB_SCREWS = [(63, 476), (217, 476), (63, 584), (219, 520)]
for (x, y) in EB_SCREWS:
    eb.hole((x, y, 0), 4.5); base_pilot(x, y)
for (x, y) in [(65, 512), (175, 512)]:          # 방열판 나사
    eb.hole((x, y, 0), 4.5); base_pilot(x, y)
eb.fhole("v1", (140, 589.5, 70), 22)               # 전원선 그로밋
eb.fhole("v0", (110, 470.5, 90), 16); eb.fhole("v0", (170, 470.5, 90), 16)   # 배선 출구
eb.fhole("u0", (55.5, 530, 105), 3.5); eb.fhole("u1", (224.5, 530, 105), 3.5)  # 뚜껑 나사
add("ebox", eb.solid(), SECC + " 1.0", LASER, 2, flat=eb.flat())
hs = union(box(60, 180, 482, 542, 22.2, 26.2), box(75, 165, 482, 542, 26.2, 62))
for x in (65, 175):
    hs = hs.cut(cyl_axis(4.5, (x, 512, 20), (x, 512, 30)))
for x in (99, 149):
    hs = hs.cut(cyl_axis(3.5, (x, 511.5, 50), (x, 511.5, 63)))
add("heatsink_SSR", hs, "알루미늄 압출", "표준품 방열판 120x60", 2, kind="cots")
ssr = union(box(104, 144, 489, 534, 62, 92), box(93, 155, 502, 521, 62, 66))
for x in (99, 149):
    ssr = ssr.cut(cyl_axis(4.5, (x, 511.5, 60), (x, 511.5, 95)))
add("SSR_25A", ssr, "-", "표준품 25 A 제로크로스 SSR", 2, kind="cots")
for (x, y) in [(65, 512), (175, 512)]:
    fastener(f"scr_heatsink_{x}", "M4x8 나사 (바닥판 파일럿)", (x, y, 26.2), (0, 0, -1), 4, 6.5, 2,
             thread_into="base_pan", clamps=["heatsink_SSR", "ebox"])
for x in (99, 149):
    fastener(f"scr_ssr_{x}", "M4x10 나사", (x, 511.5, 66), (0, 0, -1), 4, 10, 2,
             thread_into="heatsink_SSR", clamps=["SSR_25A"])
relb = box(150, 220, 545, 585, 32, 33.6)
for (x, y) in [(154, 549), (216, 549), (154, 581), (216, 581)]:
    relb = relb.cut(cyl_axis(2.7, (x, y, 31), (x, y, 35)))
add("relay_board_K1K2", union(relb, box(158, 177, 550, 566, 33.6, 49), box(185, 204, 550, 566, 33.6, 49)),
    "FR4", "릴레이 보드 (K1 DPDT 16 A, K2 SPST 16 A)", 2, kind="cots")
for i, (x, y) in enumerate([(154, 549), (216, 549), (154, 581), (216, 581)]):
    add(f"standoff_relay_{i+1}", cyl_axis(6, (x, y, 22.2), (x, y, 32)).cut(cyl_axis(2.0, (x, y, 22), (x, y, 33))),
        "황동", "표준품 M2.5 스탠드오프 (바닥 리벳)", 2, kind="cots")
    fastener(f"scr_relay_{i+1}", "M2.5x6 나사", (x, y, 33.6), (0, 0, -1), 2.5, 6, 2,
             thread_into=f"standoff_relay_{i+1}", clamps=["relay_board_K1K2"])
add("psu_5V", box(60, 94, 550, 570, 22.2, 37), "-", "표준품 AC-DC 5 V 3 W 모듈 (양면 테이프+케이블 타이)", 2, kind="cots")
add("fuse_holder", cyl_axis(13, (70, 580, 40), (120, 580, 40)), "-", "표준품 패널 퓨즈홀더 15 A", 2, kind="cots",
    note="받침은 생략, 케이블 타이")
add("terminal_block", box(125, 145, 555, 585, 22.2, 42), "-", "표준품 3극 단자대 (나사 2개, 생략)", 2, kind="cots")
step(2.5, "전기함 뚜껑 (배선 후)", (0, 0, -1), 150)
lid = Sheet(172, 122, 1.0, (54, 469, 110), (1, 0, 0), (0, 0, 1))
lid.flange("u0", 10, -1).flange("u1", 10, -1).flange("v0", 10, -1).flange("v1", 10, -1)
for k in range(6):
    lid.rect((80 + k * 20, 490, 0), (88 + k * 20, 570, 0))
lid.fhole("u0", (54.5, 530, 105), 4.5).fhole("u1", (225.5, 530, 105), 4.5)
add("ebox_lid", lid.solid(), SECC + " 1.0", LASER, 2.5, flat=lid.flat())
fastener("scr_lid_L", "M4x6 나사", (54, 530, 105), (1, 0, 0), 4, 4, 2.5, thread_into="ebox", clamps=["ebox_lid"])
fastener("scr_lid_R", "M4x6 나사", (226, 530, 105), (-1, 0, 0), 4, 4, 2.5, thread_into="ebox", clamps=["ebox_lid"])
for (x, y) in EB_SCREWS:
    fastener(f"scr_ebox_{x}_{y}", "M4x8 나사 (바닥판 파일럿)", (x, y, 22.2), (0, 0, -1), 4, 6.5, 2,
             thread_into="base_pan", clamps=["ebox"])

# =========================================================== 3. 모터 받침, 모터
step(3, "모터 받침", (0, 0, -1), 200)
cr = Sheet(166, 100, 2.0, (430, 152, 21.2), (0, 1, 0), (0, 0, 1))   # v -> -X
cr.flange("u0", 90).flange("u1", 90)
for e in ("u0", "u1"):
    s_c = 430 - MX; d_c = MZ - 21.2
    cr.fcuts.append((e, "c", (s_c, d_c, 40.5)))
    cr.frect(e, s_c - 20.25, s_c + 20.25, d_c, 95)
CR_SCREWS = [(338, 170), (422, 170), (338, 300), (422, 300)]
for (x, y) in CR_SCREWS:
    cr.hole((x, y, 0), 5.5); base_pilot(x, y, 4.2)
add("motor_cradle", cr.solid(), SPCC + " 2.0", LASER + " + 분체도장", 3, flat=cr.flat())
for (x, y) in CR_SCREWS:
    fastener(f"scr_cradle_{x}_{y}", "M5x8 나사 (바닥판 파일럿)", (x, y, 23.2), (0, 0, -1), 5, 7.5, 3,
             thread_into="base_pan", clamps=["motor_cradle"])
step(4, "모터를 받침 위에 얹고 클립", (0, 0, -1), 200)
motor = union(ycyl(120, 160, 310, MX, MZ), ycyl(40, 150, 160, MX, MZ), ycyl(40, 310, 320, MX, MZ),
              ycyl(8, 110, 150, MX, MZ), ycyl(8, 320, 340, MX, MZ), box(360, 400, 220, 260, 158, 178))
add("motor_quarterHP", motor, "-", "표준품 1/4 HP 4극 220 V 콘덴서 운전형 양축 Ø8 (허브 Ø40 탄성 받침)", 4, kind="cots")
for nm, y0 in (("F", 154.5), ("R", 313.0)):
    clip = ytube(42.4, 40, y0, y0 + 2.5, MX, MZ).cut(box(300, 460, y0 - 1, y0 + 4, 0, MZ))
    add(f"motor_clip_{nm}", clip, "스프링강 0.8", "프레스 (받침 슬롯에 걸림)", 4)
step(5, "모터 풀리", (0, -1, 0), 120)
pul = ytube(15, 8, 323, 337, MX, MZ)
add("motor_pulley_4PJ", pul, "S45C", "표준품 4PJ 풀리 Ø15, 무두볼트 M4 고정", 5, kind="cots")

# =========================================================== 6. 아이들러
step(6, "아이들러 브래킷·암·풀리", (0, 0, -1), 200)
ib = Sheet(30, 68.8, 2.0, (375, 342, 21.2), (-1, 0, 0), (0, 1, 0))
ib.flange("v0", 24)
ib.hole((PIV[0], 342, PIV[1]), 8.5)
for x in (352, 368):
    ib.fhole("v0", (x, 356, 22.2), 4.5); base_pilot(x, 356)
add("idler_bracket", ib.solid(), SPCC + " 2.0", LASER, 6, flat=ib.flat())
for x in (352, 368):
    fastener(f"scr_idlerbr_{x}", "M4x8 나사 (바닥판 파일럿)", (x, 356, 23.2), (0, 0, -1), 4, 7, 6,
             thread_into="base_pan", clamps=["idler_bracket"])
arm2d = (cq.Workplane("XZ", origin=(0, 341.5, 0)).moveTo(*PIV).circle(9).extrude(3)
         .union(cq.Workplane("XZ", origin=(0, 341.5, 0)).moveTo(*IDL).circle(9).extrude(3)))
ang = math.atan2(IDL[1] - PIV[1], IDL[0] - PIV[0]); Lr = math.dist(PIV, IDL)
web = (cq.Workplane("XZ", origin=(0, 341.5, 0)).center((PIV[0] + IDL[0]) / 2, (PIV[1] + IDL[1]) / 2)
       .rect(Lr, 18).extrude(3).rotate(((PIV[0] + IDL[0]) / 2, 0, (PIV[1] + IDL[1]) / 2),
                                       ((PIV[0] + IDL[0]) / 2, 1, (PIV[1] + IDL[1]) / 2), -math.degrees(ang)))
arm = arm2d.union(web).val().cut(ycyl(8.2, 330, 350, *PIV)).cut(ycyl(10, 330, 350, *IDL))
add("idler_arm", arm, SPCC + " 3.0", "레이저 절단", 6, note="피벗 쪽에 토션 스프링 (표준품)")
add("idler_axle", ycyl(10, 320, 341.5, *IDL), "S45C", "선반 가공, 암에 압입", 6)
add("idler_pulley", ytube(50, 26, 322, 338, *IDL), "PA66", "표준품 Ø50 평 아이들러", 6, kind="cots")
add("idler_bearing_6000", ytube(26, 10, 326, 334, *IDL), "-", "표준품 6000ZZ", 6, kind="cots")
add("idler_eclip", ytube(18, 10, 320.6, 321.4, *IDL).cut(box(IDL[0] - 2, IDL[0] + 2, 320, 322, IDL[1] - 10, IDL[1])),
    "스프링강", "표준품 E링 10", 6, kind="cots")
fastener("bolt_idler_pivot", "M8x16 어깨볼트 + 나일록 너트 (뒤에서 끼움)", (PIV[0], 344, PIV[1]), (0, -1, 0), 8, 16, 6,
         clamps=["idler_bracket", "idler_arm"], head=(13, 6), nut=(6.5, 13, 5.5))

# =========================================================== 7. 송풍기
step(7, "송풍기 하우징 (앞에서 밀어 모터 앞축을 뒷판 구멍에)", (0, 1, 0), 60, pre=((0, 0, -1), 300))
def spiral(r0, grow, off, n=72):
    return [(MX + (r0 + off + grow * k / n) * math.cos(2 * math.pi * k / n),
             MZ + (r0 + off + grow * k / n) * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
def xz_prism(pts, y0, y1):
    return cq.Workplane("XZ", origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1 - y0)).val()
inner = spiral(84, 18, 0); outer = spiral(84, 18, 3)
BOSS = [20, 160, 200, 330]
def boss_xy(a):
    r = 84 + 18 * a / 360 + 3 + 4
    return (MX + r * math.cos(math.radians(a)), MZ + r * math.sin(math.radians(a)))
hous = xz_prism(outer, 72, 133)
tr_o = box(470, 575, 72, 150, 21.2, 160)
hous = hous.fuse(tr_o)
for a in BOSS:
    bx, bz = boss_xy(a)
    hous = hous.fuse(ycyl(10, 72, 90, bx, bz))
hous = hous.fuse(box(300, 330, 133, 150, 21.2, 24.2)).fuse(box(430, 460, 133, 150, 21.2, 24.2))
hous = hous.fuse(box(575, 590, 90, 120, 21.2, 24.2))
hous = hous.fuse(ytube(96, 92, 150, 170, EXX, MZ))
hous = hous.cut(xz_prism(inner, 74, 130)).cut(box(472, 573, 74, 148, 23.2, 158))
hous = hous.cut(xz_prism(inner, 71, 75))                      # 흡입 쪽은 덮개가 막음
hous = hous.cut(ycyl(92, 140, 175, EXX, MZ)).cut(ycyl(14, 125, 140, MX, MZ))
for a in BOSS:
    bx, bz = boss_xy(a)
    hous = hous.cut(ycyl(3.5, 71, 91, bx, bz))
HS_SCR = [(315, 141.5), (445, 141.5), (582.5, 105)]
for (x, y) in HS_SCR:
    hous = hous.cut(cyl_axis(4.5, (x, y, 20), (x, y, 26))); base_pilot(x, y)
hous = hous.cut(box(0, 600, 0, 600, -10, 21.2)).clean()
add("blower_housing", hous, "ASA", "3D 프린팅 (출력 범위 300 mm 이상) 또는 판금 용접", 7,
    note="바닥은 바닥판이 막음, 발포 개스킷 테이프")
for (x, y) in HS_SCR:
    fastener(f"scr_blowerh_{x}", "M4x8 나사 (바닥판 파일럿)", (x, y, 24.2), (0, 0, -1), 4, 6, 7,
             thread_into="base_pan", clamps=["blower_housing"])
step(8, "임펠러 (하우징 앞에 내려놓고 축에 밀어 끼움)", (0, 1, 0), 60, pre=((0, 0, -1), 300))
imp = union(ycyl(22, 108, 128, MX, MZ), ycyl(150, 124, 127, MX, MZ), ytube(150, 116, 75, 77, MX, MZ))
for i in range(24):
    th = 2 * math.pi * i / 24
    bl = (cq.Workplane("XY").box(20, 47, 2).val()
          .rotate(V(0, 0, 0), V(0, 1, 0), -math.degrees(th) - 30)
          .translate(V(MX + 65 * math.cos(th), 100.5, MZ + 65 * math.sin(th))))
    imp = imp.fuse(bl)
imp = imp.cut(ycyl(8, 100, 130, MX, MZ)).clean()
add("blower_impeller_D150", imp, "PA6-GF30", "사출 (또는 표준품 시로코 Ø150x60)", 8, note="무두볼트 M4 로 축 고정")
step(9, "스크롤 덮개", (0, 1, 0), 60, pre=((0, 0, -1), 300))
cov = xz_prism(outer, 70, 72)
for a in BOSS:
    bx, bz = boss_xy(a)
    cov = cov.fuse(ycyl(12, 70, 72, bx, bz))
cov = cov.cut(ycyl(96, 69, 73, MX, MZ))
for a in BOSS:
    bx, bz = boss_xy(a)
    cov = cov.cut(ycyl(4.5, 69, 73, bx, bz))
cov = cov.cut(box(0, 600, 0, 600, -10, 21.2)).clean()
add("blower_cover", cov, "ASA", "3D 프린팅", 9)
for a in BOSS:
    bx, bz = boss_xy(a)
    if bz - 2.6 < 21.2 + 0.5:
        continue
    fastener(f"scr_cover_{a}", "M4x12 나사 (열압입 인서트)", (bx, 70, bz), (0, 1, 0), 4, 12, 9,
             thread_into="blower_housing", clamps=["blower_cover"])

# =========================================================== 10. 린트 덕트
step(10, "흡입 개스킷과 린트 덕트 (위에서)", (0, 0, -1), 300)
add("inlet_gasket", ytube(120, 96, 64, 70, MX, MZ), "EPDM 발포", "타발", 10)
ld = Sheet(240, 60, 0.8, (200, 4, 21.2), (1, 0, 0), (0, 0, 1))
for e in ("u0", "u1", "v0", "v1"):
    ld.flange(e, 126.8)
ld.fhole("v1", (MX, 63.6, MZ), 96)
LD_SCR = [(210, 20), (430, 20)]
for (x, y) in LD_SCR:
    ld.hole((x, y, 0), 4.5); base_pilot(x, y)
add("lint_duct", ld.solid(), SECC + " 0.8", LASER + " + 모서리 스폿용접", 10, flat=ld.flat())
ldt = Sheet(240, 25, 0.8, (200, 39, 148), (1, 0, 0), (0, 0, 1))
add("lint_duct_top", ldt.solid(), SECC + " 0.8", "레이저 절단, 덕트에 스폿용접", 10, flat=ldt.flat())
for (x, y) in LD_SCR:
    fastener(f"scr_lintduct_{x}", "M4x6 나사 (바닥판 파일럿)", (x, y, 22.0), (0, 0, -1), 4, 4.5, 10,
             thread_into="base_pan", clamps=["lint_duct"])

# =========================================================== 11. 배기 덕트
step(11, "배기 덕트 (뒤에서 하우징 출구에 끼움)", (0, -1, 0), 200)
add("exhaust_duct_D100", ytube(100, 99, 152, 592, EXX, MZ), "알루미늄", "표준품 Ø100 반경질 덕트 440 mm", 11, kind="cots")
add("hose_clamp_1", ytube(104, 100, 155, 164, EXX, MZ), "STS", "표준품 호스 밴드 Ø100", 11, kind="cots")

# =========================================================== 12-13. 옆판
SIDE_BASE_Y = (100, 300, 500)
SIDE_Z = (150, 450, 750)
FRONT_Z = (120, 790)
BH_Z = (250, 470, 690)
def side_panel(left):
    if left:
        s = Sheet(598.4, 829.2, T, (0, 0.8, 20), (0, 1, 0), (1, 0, 0)); xs = 0.0; xf = 8.0
    else:
        s = Sheet(598.4, 829.2, T, (600, 599.2, 20), (0, -1, 0), (-1, 0, 0)); xs = 600.0; xf = 592.0
    s.flange("u0", 15.8, span=(32, 827.4)).flange("u1", 15.8, span=(32, 827.4)).flange("v1", 15.8)
    fe0 = "u0" if left else "u1"
    for (a, b) in ((31, 80), (120, 750), (790, 828)):      # 앞 플랜지는 탭 2개만 (앞 칸막이가 지나가도록)
        s.frect(fe0, a, b, -1, 17)
    u_a, u_b = (519.2, 549.2) if left else (599.2 - 550, 599.2 - 520)
    s.frect("v1", u_a, u_b, -1, 17)                        # 윗 플랜지 노치 (뒤 칸막이가 위에서 내려오도록)
    for y in SIDE_BASE_Y:
        s.hole((xs, y, 30), 4.5)
    for z in BH_Z:
        s.hole((xs, 535, z), 4.5); s.hole((xs, 51, z), 4.5)
    fe, re_ = ("u0", "u1") if left else ("u1", "u0")
    for z in SIDE_Z:
        s.fhole(re_, (xf, 598.8, z), 3.5)
    for z in FRONT_Z:
        s.fhole(fe, (xf, 1.2, z), 3.5)
    for y in (100, 500):
        s.fhole("v1", (xf, y, 848.8), 3.5)
    return s
step(12, "왼쪽 옆판", (1, 0, 0), 150)
sl = side_panel(True)
add("side_panel_L", sl.solid(), SECC + " 0.8", LASER + " + 분체도장", 12, flat=sl.flat())
step(13, "오른쪽 옆판", (-1, 0, 0), 150)
sr = side_panel(False)
add("side_panel_R", sr.solid(), SECC + " 0.8", LASER + " + 분체도장", 13, flat=sr.flat())
for y in SIDE_BASE_Y:
    fastener(f"scr_sideL_base_{y}", "ST4.2x9.5 태핑", (0, y, 30), (1, 0, 0), 4.2, 6, 12, thread_into="base_pan", clamps=["side_panel_L"])
    fastener(f"scr_sideR_base_{y}", "ST4.2x9.5 태핑", (600, y, 30), (-1, 0, 0), 4.2, 6, 13, thread_into="base_pan", clamps=["side_panel_R"])

# =========================================================== 14. 뒤 칸막이 묶음 (작업대 조립 후 위에서 내림)
step(14, "뒤 칸막이 묶음 (베어링·흡기 플레넘·히터)", (0, 0, -1), 900, bench=True)
rb = Sheet(598.4, 630, 1.2, (599.2, 545, 160), (-1, 0, 0), (0, 1, 0))
rb.flange("u0", 21.2, -1).flange("u1", 21.2, -1)
rb.hole((CX, 545, CZ), 30)
HB_BOLT = [(CX + 38 * math.cos(math.radians(a)), CZ + 38 * math.sin(math.radians(a))) for a in (90, 210, 330)]
for (x, z) in HB_BOLT:
    rb.hole((x, 545, z), 5.5)
sec = []
a0 = math.asin(20 / 245); a1 = math.asin(20 / 150)
for k in range(41):
    a = a0 + (math.pi - 2 * a0) * k / 40
    sec.append((CX + 245 * math.cos(a), 545, CZ + 245 * math.sin(a)))
for k in range(41):
    a = (math.pi - a1) - (math.pi - 2 * a1) * k / 40
    sec.append((CX + 150 * math.cos(a), 545, CZ + 150 * math.sin(a)))
rb.poly(sec)
PL_SCR = [(40, 520), (40, 680), (560, 520), (560, 680), (150, 475), (450, 475), (100, 721), (549, 721)]
for (x, z) in PL_SCR:
    rb.hole((x, 545, z), 3.5)
for z in BH_Z:
    rb.fhole("u1", (1.4, 535, z), 3.5); rb.fhole("u0", (598.6, 535, z), 3.5)
add("rear_bulkhead", rb.solid(), SECC + " 1.2", LASER, 14, flat=rb.flat())
add("rear_seal_ring", union(ytube(544, 516, 524, 525, CX, CZ), ytube(544, 540, 525, 545, CX, CZ)),
    SECC + " 1.0", "롤 성형 링 + 칸막이에 스폿용접", 14)
add("rear_felt_seal", ytube(544, 520, 515, 524, CX, CZ), "울 펠트 (내열 150 C)", "타발, 링에 접착", 14)
bh = union(ycyl(90, 546.2, 550.2, CX, CZ), ycyl(62, 550.2, 566, CX, CZ))
bh = bh.cut(ycyl(42, 545, 551, CX, CZ)).cut(ycyl(47, 551, 567, CX, CZ))
for (x, z) in HB_BOLT:
    bh = bh.cut(ycyl(5.5, 545, 552, x, z))
add("bearing_housing", bh, "AL6061-T6", "선반 가공 (Ø47 H7 보어)", 14)
add("bearing_6204", ytube(47, 20, 551, 565, CX, CZ), "-", "표준품 6204-2RS", 14, kind="cots")
for i, (x, z) in enumerate(HB_BOLT):
    fastener(f"bolt_bh_{i+1}", "M5x12 육각볼트 + 너트", (x, 545, z), (0, 1, 0), 5, 12, 14,
             clamps=["rear_bulkhead", "bearing_housing"], head=(8.5, 3.5), nut=(4, 8, 5.2))
pl_o = box(45, 555, 546.2, 590, 480, 716)
pl_i = box(45.6, 554.4, 545, 589.4, 480.6, 715.4)
plen = pl_o.cut(pl_i).cut(ycyl(281.2, 540, 600, CX, CZ)).fuse(ytube(281.2, 280, 546.2, 590, CX, CZ).intersect(pl_o))
plen = plen.fuse(box(37, 563, 546.2, 546.8, 472, 724).cut(box(45, 555, 546, 547, 480, 716)).cut(ycyl(281.2, 540, 600, CX, CZ)))
plen = plen.cut(box(124, 476, 552, 586, 714, 718))
plen = plen.cut(cyl_axis(12, (505, 568, 714), (505, 568, 718))).cut(cyl_axis(6, (535, 568, 714), (535, 568, 718)))
for (x, z) in PL_SCR:
    plen = plen.cut(ycyl(4.5, 545, 548, x, z))
HB_SCR = [(113, 553), (113, 587), (487, 553), (487, 587)]
for (x, y) in HB_SCR:
    plen = plen.cut(cyl_axis(3.5, (x, y, 714), (x, y, 718)))
TS_SCR = [(490, 568), (520, 568)]
for (x, y) in TS_SCR:
    plen = plen.cut(cyl_axis(2.5, (x, y, 714), (x, y, 718)))
plen = plen.cut(cyl_axis(2.5, (74, 568, 714), (74, 568, 718)))
add("inlet_plenum", plen.clean(), SECC + " 0.6", "절곡 + 스폿용접 상자", 14)
for i, (x, z) in enumerate(PL_SCR):
    fastener(f"scr_plenum_{i+1}", "ST4.2x9.5 태핑", (x, 546.8, z), (0, -1, 0), 4.2, 6, 14,
             thread_into="rear_bulkhead", clamps=["inlet_plenum"])
hb = box(120, 480, 550, 590, 716, 778).cut(box(120.6, 479.4, 550.6, 589.4, 715, 777.4))
for k in range(4):
    hb = hb.cut(box(140, 460, 556 + 8 * k, 560 + 8 * k, 777, 779))
hb = hb.fuse(box(106, 120, 550, 590, 716, 716.6)).fuse(box(480, 494, 550, 590, 716, 716.6))
hb = hb.cut(box(483, 495, 559, 577, 715, 717))   # KSD 자리 비움
for (x, y) in HB_SCR:
    hb = hb.cut(cyl_axis(4.5, (x, y, 715), (x, y, 718)))
for z in (742, 758):
    hb = hb.cut(cyl_axis(5, (118, 570, z), (123, 570, z)))
add("heater_box", hb.clean(), "알루미나이즈드 강판 0.6", "절곡 + 리벳", 14)
for (x, y) in HB_SCR:
    fastener(f"scr_heaterbox_{x}_{y}", "M4x6 나사", (x, y, 716.6), (0, 0, -1), 4, 4.5, 14,
             thread_into="inlet_plenum", clamps=["heater_box"])
COILS = [(562, 735), (570, 750), (578, 765)]
coil = None
for (y, z) in COILS:
    hel = cq.Wire.makeHelix(pitch=3.0, height=320, radius=4.0)
    prof = cq.Workplane("XZ", origin=(4.0, 0, 0)).circle(0.5)
    c = prof.sweep(cq.Workplane().add(hel), isFrenet=True).val().rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(140, y, z))
    coil = c if coil is None else coil.fuse(c)
add("heater_coil", coil, "니크롬 80/20 Ø1.0", "표준품 2.2 kW 220 V 코일 (22 Ω)", 14, kind="cots")
ins = None
for x0 in (130, 468):
    p = box(x0, x0 + 2, 551, 589, 717, 777)
    for (y, z) in COILS:
        p = p.cut(cyl_axis(9, (x0 - 1, y, z), (x0 + 3, y, z)))
    ins = p if ins is None else ins.fuse(p)
add("heater_insulator", ins, "운모판 2.0", "타발 (박스에 끼움)", 14)
add("heater_terminal", box(100, 120, 560, 580, 735, 765), "세라믹", "표준품 2극 단자 (리벳 고정)", 14, kind="cots")
ksd = union(cyl_axis(19, (505, 568, 717), (505, 568, 726)), cyl_axis(12, (505, 568, 713), (505, 568, 717)),
            box(485, 525, 562, 574, 716, 717))
for (x, y) in TS_SCR:
    ksd = ksd.cut(cyl_axis(3.4, (x, y, 715), (x, y, 718)))
add("highlimit_thermostat", ksd, "-", "표준품 KSD301 120 C NC 자동복귀 250 V 16 A", 14, kind="cots")
for (x, y) in TS_SCR:
    fastener(f"scr_ksd_{x}", "M3x6 나사", (x, y, 717), (0, 0, -1), 3, 4.5, 14,
             thread_into="inlet_plenum", clamps=["highlimit_thermostat"])
fclip = box(70, 92, 562, 574, 716, 717).cut(cyl_axis(3.4, (74, 568, 715), (74, 568, 718)))
add("thermal_fuse_clip", fclip, "SPCC 1.0", "타발", 14)
add("thermal_fuse_152C", cyl_axis(4, (78, 568, 719), (92, 568, 719)), "-", "표준품 온도퓨즈 152 C 15 A", 14, kind="cots")
fastener("scr_fuseclip", "M3x6 나사", (74, 568, 717), (0, 0, -1), 3, 4.5, 14, thread_into="inlet_plenum", clamps=["thermal_fuse_clip"])
add("ntc_heater_outlet", union(cyl_axis(5, (535, 568, 700), (535, 568, 716)), cyl_axis(10, (535, 568, 716), (535, 568, 722))),
    "-", "표준품 NTC 100k 유리봉 + 그랜드", 14, kind="cots")
for z in BH_Z:
    fastener(f"scr_rbh_L_{z}", "ST4.2x9.5 태핑", (0, 535, z), (1, 0, 0), 4.2, 6, 14, thread_into="rear_bulkhead", clamps=["side_panel_L"])
    fastener(f"scr_rbh_R_{z}", "ST4.2x9.5 태핑", (600, 535, z), (-1, 0, 0), 4.2, 6, 14, thread_into="rear_bulkhead", clamps=["side_panel_R"])

# =========================================================== 15. 드럼 묶음 (앞에서 밀어 넣음)
step(15, "드럼 묶음 (앞에서 밀어 축을 베어링에)", (0, 1, 0), 600, bench=True)
LIFT_A = [90, 210, 330]
LIFT_Y = [150, 295, 470]
shell = ytube(540, 538.8, DR_Y0, DR_Y1, CX, CZ)
def radial_pt(a, r, y):
    return (CX + r * math.cos(math.radians(a)), y, CZ + r * math.sin(math.radians(a)))
for a in LIFT_A:
    for y in LIFT_Y:
        p0 = radial_pt(a, 275, y); p1 = radial_pt(a, 265, y)
        shell = shell.cut(cyl_axis(5.0, p0, p1))
add("drum_shell", shell, STS + " 0.6", "롤 벤딩 + 심 용접", 15, note="전개 1,694 x 440")
add("drum_front_ring", union(ytube(538.8, 510, 75, 76, CX, CZ), ytube(538.8, 536.8, 76, 90, CX, CZ)),
    STS + " 1.0", "프레스 성형, 셸에 스폿용접", 15)
head = union(ycyl(538.8, 513.5, 514.5, CX, CZ), ytube(538.8, 536.8, 500, 513.5, CX, CZ))
HUB_B = [(CX + 35 * math.cos(math.radians(a)), CZ + 35 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
for (x, z) in HUB_B:
    head = head.cut(ycyl(6.5, 512, 516, x, z))
pts = []
for rr in (160, 185, 210, 235):
    n = int(2 * math.pi * rr / 14)
    pts += [(CX + rr * math.cos(2 * math.pi * i / n), CZ + rr * math.sin(2 * math.pi * i / n)) for i in range(n)]
holes = cq.Workplane("XZ", origin=(0, 512, 0)).pushPoints(pts).circle(3).extrude(-4).val()
head = head.cut(holes)
add("drum_rear_head", head, STS + " 1.0", "레이저 천공 + 프레스, 셸에 록심", 15, note=f"흡기 구멍 Ø6 x {len(pts)}")
hub = union(ycyl(100, 514.5, 520.5, CX, CZ), ycyl(24, 520.5, 551, CX, CZ), ycyl(20, 551, 572, CX, CZ))
hub = hub.cut(ytube(21, 19, 565.2, 566.4, CX, CZ))
for (x, z) in HUB_B:
    hub = hub.cut(ycyl(5.0, 514, 521, x, z))
add("drum_hub", hub, "S45C", "선반 가공 (축 Ø20 g6, 스냅링 홈)", 15)
for i, (x, z) in enumerate(HUB_B):
    fastener(f"bolt_hub_{i+1}", "M6x8 볼트 (허브 탭)", (x, 513.5, z), (0, 1, 0), 6, 7, 15,
             thread_into="drum_hub", clamps=["drum_rear_head"], head=(10, 4))
lif_all = None
for a in LIFT_A:
    r_in = R_DR - 0.6
    prof = (cq.Workplane("XZ", origin=(0, 95, 0)).polyline([(-18, 0), (18, 0), (6, 45), (-6, 45)]).close()
            .extrude(-400).val())
    hol = (cq.Workplane("XZ", origin=(0, 96.5, 0)).polyline([(-16.2, -1), (16.2, -1), (5.2, 43.2), (-5.2, 43.2)]).close()
           .extrude(-397).val())
    l = prof.cut(hol)
    for y in LIFT_Y:
        l = l.fuse(ycyl(10, y - 5, y + 5, 0, 10).cut(ycyl(1, 0, 1, 0, 0)) if False else
                   cyl_axis(10, (0, y, 0), (0, y, 20)).cut(cyl_axis(4.0, (0, y, -1), (0, y, 21))))
    l = l.translate(V(0, 0, -r_in)).rotate(V(0, 0, 0), V(0, -1, 0), a - 270).translate(V(CX, 0, CZ))
    l = l.rotate(V(CX, 0, CZ), V(CX, 1, CZ), 0)
    lif_all = l if lif_all is None else lif_all.fuse(l)
lif_all = lif_all.cut(ytube(700, 538.8, 0, 600, CX, CZ))
add("drum_lifters_x3", lif_all, "PP (또는 ASA 3D 프린팅)", "사출, 셸에 나사 3개씩", 15)
for a in LIFT_A:
    for y in LIFT_Y:
        p = radial_pt(a, R_DR, y); ax = (-math.cos(math.radians(a)), 0, -math.sin(math.radians(a)))
        fastener(f"scr_lifter_{a}_{y}", "ST4.8x16 트러스 태핑", p, ax, 4.8, 16, 15,
                 thread_into="drum_lifters_x3", clamps=["drum_shell"], head=(9.5, 2.7))

step(16, "축 뒤에 스냅링 (뒤판 없을 때 뒤에서, 플라이어로 벌려 끼움)", (0, -1, 0), 100, allow=[("circlip_DIN471_20", "drum_hub")])
add("circlip_DIN471_20", ytube(27, 19, 565.2, 566.4, CX, CZ).cut(box(CX - 3, CX + 3, 560, 570, CZ - 15, CZ)),
    "스프링강", "표준품 DIN 471 Ø20", 16, kind="cots")

# =========================================================== 17. 벨트
step(17, "벨트를 드럼·아이들러·모터 풀리에 걸기 (유연 부품, 경로 검사 제외)", (0, 0, 0), 0)
tb = 2.4
bpts, blen, bwraps = loop([((CX, CZ), R_DR + tb / 2 + 0.15), (IDL, -(25 + tb / 2 + 0.15)), ((MX, MZ), 7.5 + tb / 2 + 0.15)], n_arc=240)
from shapely.geometry import LinearRing, Polygon
ring = Polygon(bpts).exterior
band = ring.buffer(tb / 2, join_style=2)
ext = list(band.exterior.coords); ints = [list(i.coords) for i in band.interiors]
bw = cq.Workplane("XZ", origin=(0, BELT_Y0, 0)).polyline(ext).close().extrude(-(BELT_Y1 - BELT_Y0)).val()
for ii in ints:
    bw = bw.cut(cq.Workplane("XZ", origin=(0, BELT_Y0 - 1, 0)).polyline(ii).close().extrude(-(BELT_Y1 - BELT_Y0 + 2)).val())
add("drum_belt", bw, "EPDM 폴리V", f"표준품 4PJ {round(blen / 5) * 5} (피치 길이 {blen:.0f} mm)", 17, kind="cots")

# =========================================================== 18. 앞 칸막이 묶음
step(18, "앞 칸막이 묶음 (롤러·수분 센서·필터 하우징)", (0, 1, 0), 300, bench=True)
fb = Sheet(598.4, 595, 1.0, (0.8, 41, 160), (1, 0, 0), (0, -1, 0))
fb.flange("u0", 21, -1).flange("u1", 21, -1)
fb.hole((CX, 41, CZ), 360)
for k in range(4):
    fb.rect((230, 41, 216 + 10 * k), (370, 41, 222 + 10 * k))
for (x, z) in ROLL:
    fb.hole((x, 41, z), 8.5)
FH_SCR = [(190, 180), (190, 245), (410, 180), (410, 245)]
for (x, z) in FH_SCR:
    fb.hole((x, 41, z), 3.5)
MH_SCR = [(250, 268), (350, 268)]
for (x, z) in MH_SCR:
    fb.hole((x, 41, z), 4.5)
for z in BH_Z:
    fb.fhole("u0", (1.3, 51, z), 3.5); fb.fhole("u1", (598.7, 51, z), 3.5)
add("front_bulkhead", fb.solid(), SECC + " 1.0", LASER, 18, flat=fb.flat())
add("front_lip_ring", ytube(532, 526, 41, 71, CX, CZ), SECC + " 1.0", "롤 성형 + 스폿용접", 18)
add("front_felt_seal", ytube(536, 516, 71, 75, CX, CZ), "울 펠트", "타발, 링에 접착", 18)
for i, (x, z) in enumerate(ROLL):
    add(f"drum_roller_{i+1}", ytube(50, 22, 78, 96, x, z), "PA66", "표준품 건조기 드럼 롤러 Ø50", 18, kind="cots")
    add(f"roller_bearing_608_{i+1}", ytube(22, 8, 83.5, 90.5, x, z), "-", "표준품 608ZZ", 18, kind="cots")
    add(f"roller_spacer_{i+1}", ytube(12, 8.5, 41, 83.5, x, z), "S45C", "선반 가공", 18)
    add(f"roller_washer_{i+1}", ytube(16, 8.4, 90.5, 92, x, z), "강", "표준품 와셔 M8", 18, kind="cots")
    fastener(f"bolt_roller_{i+1}", "M8x60 육각구멍볼트 + 나일록", (x, 40, z), (0, 1, 0), 8, 60, 18,
             clamps=["front_bulkhead", f"roller_spacer_{i+1}", f"roller_bearing_608_{i+1}", f"roller_washer_{i+1}"],
             head=(13, 8), nut=(8, 13, 52))
mh = box(240, 360, 41, 49, 262, 274)
for (x, z) in MH_SCR:
    mh = mh.cut(ycyl(3.5, 40, 50, x, z))
for x in (260, 340):
    mh = mh.cut(ycyl(6, 44, 50, x, 268))
add("moisture_holder", mh, "PA66", "가공 또는 3D 프린팅 (절연)", 18)
add("moisture_bars", union(ycyl(6, 44, 71, 260, 268), ycyl(6, 44, 71, 340, 268)), "STS304 Ø6", "선반 가공 + 배선 단자", 18)
for (x, z) in MH_SCR:
    fastener(f"scr_moist_{x}", "M4x8 나사", (x, 40, z), (0, 1, 0), 4, 8, 18, thread_into="moisture_holder", clamps=["front_bulkhead"])
fh = union(box(195, 197, 3, 39, 148, 260), box(403, 405, 3, 39, 148, 260), box(195, 405, 3, 39, 258, 260),
           box(197, 203, 3, 39, 148, 150), box(397, 403, 3, 39, 148, 150),
           box(185, 197, 38, 40, 160, 260), box(403, 415, 38, 40, 160, 260))
for (x, z) in FH_SCR:
    fh = fh.cut(ycyl(4.5, 37, 41, x, z))
add("filter_housing", fh, "ASA", "3D 프린팅", 18)
for (x, z) in FH_SCR:
    fastener(f"scr_fhous_{x}_{z}", "ST4.2x9.5 태핑", (x, 38, z), (0, 1, 0), 4.2, 3.5, 18,
             thread_into="front_bulkhead", clamps=["filter_housing"])
for z in BH_Z:
    fastener(f"scr_fbh_L_{z}", "ST4.2x9.5 태핑", (0, 51, z), (1, 0, 0), 4.2, 6, 18, thread_into="front_bulkhead", clamps=["side_panel_L"])
    fastener(f"scr_fbh_R_{z}", "ST4.2x9.5 태핑", (600, 51, z), (-1, 0, 0), 4.2, 6, 18, thread_into="front_bulkhead", clamps=["side_panel_R"])

# =========================================================== 19. 뒤판 묶음
step(19, "뒤판 + 배기 칼라 + 전원 부싱", (0, -1, 0), 200, bench=True)
rp = Sheet(600, 829.2, T, (600, 599.2, 20), (-1, 0, 0), (0, 1, 0))
rp.hole((EXX, 600, MZ), 102).hole((CX, 600, CZ), 60).hole((140, 600, 70), 22)
for k in range(3):
    rp.rect((150, 600, 795 + 14 * k), (450, 600, 803 + 14 * k))
for k in range(4):
    rp.rect((40, 600, 120 + 12 * k), (200, 600, 126 + 12 * k))      # 전기함 환기
for z in SIDE_Z:
    rp.hole((8, 600, z), 4.5).hole((592, 600, z), 4.5)
for x in (60, 300):
    rp.hole((x, 600, 30), 4.5)
COL_SCR = [(EXX + 56 * math.cos(math.radians(a)), MZ + 56 * math.sin(math.radians(a))) for a in (90, 210, 330)]
for (x, z) in COL_SCR:
    rp.hole((x, 600, z), 4.5)
add("rear_panel", rp.solid(), SECC + " 0.8", LASER + " + 분체도장", 19, flat=rp.flat())
col = union(ycyl(120, 597.2, 599.2, EXX, MZ), ytube(96, 92, 572, 597.2, EXX, MZ), ytube(100.8, 96, 599.2, 620, EXX, MZ))
col = col.cut(ycyl(96, 596, 600, EXX, MZ)).fuse(ytube(96, 92, 596, 599.2, EXX, MZ))
for (x, z) in COL_SCR:
    col = col.cut(ycyl(3.5, 596, 600, x, z))
add("exhaust_collar", col.clean(), "ASA", "3D 프린팅", 19)
add("hose_clamp_2", ytube(104, 100, 580, 589, EXX, MZ), "STS", "표준품 호스 밴드 Ø100", 19, kind="cots",
    note="뒤판을 단 뒤 접근 구멍으로 조임 (밴드 나사는 위쪽)")
add("cord_bushing", union(ytube(28, 10, 600, 602, 140, 70), ytube(22, 10, 596, 600, 140, 70)), "PA", "표준품 케이블 부싱 Ø22", 19, kind="cots")
add("access_plug", union(ycyl(66, 600, 602, CX, CZ), ytube(60, 56, 596, 600, CX, CZ)), "고무", "표준품 Ø60 플러그", 19, kind="cots")
for i, (x, z) in enumerate(COL_SCR):
    fastener(f"scr_collar_{i+1}", "M4x6 나사", (x, 600, z), (0, -1, 0), 4, 5, 19, thread_into="exhaust_collar", clamps=["rear_panel"])
for z in SIDE_Z:
    fastener(f"scr_rp_L_{z}", "ST4.2x9.5 태핑", (8, 600, z), (0, -1, 0), 4.2, 6, 19, thread_into="side_panel_L", clamps=["rear_panel"])
    fastener(f"scr_rp_R_{z}", "ST4.2x9.5 태핑", (592, 600, z), (0, -1, 0), 4.2, 6, 19, thread_into="side_panel_R", clamps=["rear_panel"])
for x in (60, 300):
    fastener(f"scr_rp_base_{x}", "ST4.2x9.5 태핑", (x, 600, 30), (0, -1, 0), 4.2, 6, 19, thread_into="base_pan", clamps=["rear_panel"])

# =========================================================== 20. 앞판 묶음
step(20, "앞판 묶음 (경첩·도어 스위치·조작부)", (0, 1, 0), 200, bench=True)
fp = Sheet(600, 809, T, (0, 0.8, 20), (1, 0, 0), (0, -1, 0))
fp.hole((CX, 0, CZ), 380).rect((199, 0, 149), (401, 0, 258)).rect((202, 0, 764), (398, 0, 816))
SW = (486.0, 460.0)
fp.hole((SW[0], 0, SW[1]), 8)
HG_SCR = [(61, 410), (61, 510)]
for (x, z) in HG_SCR:
    fp.hole((x, 0, z), 4.5)
for x in (190, 410):
    fp.hole((x, 0, 790), 3.4)
SWB_SCR = [(516, 452), (516, 468)]
for (x, z) in SWB_SCR:
    fp.hole((x, 0, z), 3.4)
for z in FRONT_Z:
    fp.hole((8, 0, z), 4.5).hole((592, 0, z), 4.5)
for x in (100, 500):
    fp.hole((x, 0, 30), 4.5)
add("front_panel", fp.solid(), SECC + " 0.8", LASER + " + 분체도장", 20, flat=fp.flat())
hl = union(box(55, 88, -2, 0, 395, 525), cyl_axis(12, (75, -10, 400), (75, -10, 440)), cyl_axis(12, (75, -10, 480), (75, -10, 520)),
           box(69, 81, -10, -2, 400, 440), box(69, 81, -10, -2, 480, 520))
hl = hl.cut(cyl_axis(6, (75, -10, 390), (75, -10, 530)))
for (x, z) in HG_SCR:
    hl = hl.cut(ycyl(4.5, -3, 1, x, z))
add("hinge_frame_leaf", hl, "SPCC 2.0 니켈 도금", "레이저 + 컬링", 20)
for (x, z) in HG_SCR:
    fastener(f"bolt_hinge_{z}", "M4x10 나사 + 너트", (x, -2, z), (0, 1, 0), 4, 10, 20,
             clamps=["hinge_frame_leaf", "front_panel"], nut=(3.2, 7, 2.8))
swb = box(476, 526, 0.8, 1.8, 445, 475).cut(ycyl(8, 0, 3, *SW))
for (x, z) in SWB_SCR:
    swb = swb.cut(ycyl(2.5, 0, 3, x, z))
for (x, z) in [(480, 455), (492, 465)]:
    swb = swb.cut(ycyl(2.0, 0, 3, x, z))
add("door_switch_bracket", swb, "SPCC 1.0", "레이저 절단", 20)
sw = box(476, 496, 1.8, 11.8, 450, 470)
for (x, z) in [(480, 455), (492, 465)]:
    sw = sw.cut(ycyl(2.7, 1, 13, x, z))
add("door_switch", union(sw, ycyl(6, -3.8, 1.8, *SW)), "-", "표준품 마이크로스위치 16 A NO, 플런저형", 20, kind="cots")
for (x, z) in SWB_SCR:
    fastener(f"scr_swb_{z}", "M3x4 나사", (x, 0, z), (0, 1, 0), 3, 1.6, 20, thread_into="door_switch_bracket", clamps=["front_panel"],
             head=(5.5, 1.8))
for (x, z) in [(480, 455), (492, 465)]:
    fastener(f"scr_sw_{x}", "M2.5x12 나사", (x, 11.8, z), (0, -1, 0), 2.5, 10.5, 20, thread_into="door_switch_bracket", clamps=["door_switch"])
bez = box(185, 415, -3, 0, 752, 826).cut(ycyl(16, -4, 1, 330, 790)).cut(ycyl(5, -4, 1, 270, 790))
for x in (190, 410):
    bez = bez.cut(ycyl(3.4, -4, 1, x, 790))
fbox = box(202, 398, 0, 40, 764, 816).cut(box(204, 396, 0, 41, 766, 814))
PCB_SO = [(215, 772), (385, 772), (215, 808), (385, 808)]
for (x, z) in PCB_SO:
    fbox = fbox.fuse(ycyl(6, 0, 20, x, z).cut(ycyl(2.0, 5, 21, x, z)))
fbox = fbox.cut(ycyl(16, -1, 1, 330, 790)).cut(ycyl(5, -1, 1, 270, 790))
add("control_fascia", bez.fuse(fbox).clean(), "ABS", "3D 프린팅 (앞면 도장)", 20)
for x in (190, 410):
    fastener(f"scr_fascia_{x}", "M3x8 나사 + 너트", (x, -3, 790), (0, 1, 0), 3, 8, 20, clamps=["control_fascia", "front_panel"],
             nut=(2.4, 5.5, 3.8))
pcb = box(210, 390, 20, 21.6, 767, 813)
for (x, z) in PCB_SO:
    pcb = pcb.cut(ycyl(2.7, 19, 22, x, z))
add("controller_pcb", pcb, "FR4 1.6", "PCB 제작 (ESP32 모듈 실장)", 20)
add("esp32_module", box(300, 355, 21.6, 31.6, 775, 803), "-", "표준품 ESP32-DevKitC", 20, kind="cots")
add("buzzer", ycyl(12, 21.6, 31.1, 230, 790), "-", "표준품 부저", 20, kind="cots")
add("start_button", ycyl(15, -4, 20, 330, 790), "-", "표준품 택트 스위치 + 캡", 20, kind="cots")
add("status_led", ycyl(5, -1, 20, 270, 790), "-", "표준품 LED 5 mm", 20, kind="cots")
for i, (x, z) in enumerate(PCB_SO):
    fastener(f"scr_pcb_{i+1}", "M2.5x5 나사", (x, 21.6, z), (0, -1, 0), 2.5, 5, 20, thread_into="control_fascia", clamps=["controller_pcb"])
for z in FRONT_Z:
    fastener(f"scr_fp_L_{z}", "ST4.2x9.5 태핑", (8, 0, z), (0, 1, 0), 4.2, 6, 20, thread_into="side_panel_L", clamps=["front_panel"])
    fastener(f"scr_fp_R_{z}", "ST4.2x9.5 태핑", (592, 0, z), (0, 1, 0), 4.2, 6, 20, thread_into="side_panel_R", clamps=["front_panel"])
for x in (100, 500):
    fastener(f"scr_fp_base_{x}", "ST4.2x9.5 태핑", (x, 0, 30), (0, 1, 0), 4.2, 6, 20, thread_into="base_pan", clamps=["front_panel"])

# =========================================================== 21. 린트 서랍
step(21, "린트필터 서랍", (0, 1, 0), 150)
dr = union(box(200, 400, 0, 4, 152, 257).cut(box(270, 330, -1, 2, 236, 258)),
           box(200, 202, 4, 36, 150, 256), box(398, 400, 4, 36, 150, 256), box(200, 400, 4, 36, 254, 256),
           box(200, 400, 4, 36, 150, 152).cut(box(204, 396, 8, 32, 149, 153)))
add("lint_drawer", dr, "ASA", "3D 프린팅", 21)
add("lint_mesh", box(204, 396, 8, 32, 150.75, 151.25), "STS304 #60 망", "타발, 서랍에 인서트", 21)

# =========================================================== 22. 문
step(22, "문 묶음 (경첩 핀은 위에서)", (0, 1, 0), 150, bench=True)
DB = [(CX + 183 * math.cos(math.radians(a)), CZ + 183 * math.sin(math.radians(a))) for a in (60, 120, 240, 300)]
HA_SCR = [(110, 452), (110, 468)]
dout = union(ycyl(420, -30, -27, CX, CZ), ytube(420, 414, -27, -8, CX, CZ))
for (x, z) in DB:
    dout = dout.fuse(ycyl(7, -27, -8, x, z).cut(ycyl(2.5, -20, -7, x, z)))
for (x, z) in HA_SCR:
    dout = dout.fuse(ycyl(8, -27, -20, x, z)).cut(ycyl(3.5, -31, -21, x, z))
add("door_outer", dout.clean(), "ABS", "사출 또는 3D 프린팅", 22)
mag = (CX + 184 * math.cos(math.radians(-15)), CZ + 184 * math.sin(math.radians(-15)))
din = union(ytube(350, 346, -8, 36, CX, CZ), ycyl(350, 33, 36, CX, CZ), ytube(414, 346, -8, -5, CX, CZ))
for (x, z) in DB:
    din = din.cut(ycyl(3.4, -9, -4, x, z))
din = din.cut(ycyl(10, -7, -4, *mag))
add("door_inner_bowl", din.clean(), "PC (투명) 또는 ABS", "사출 또는 3D 프린팅", 22)
for i, (x, z) in enumerate(DB):
    fastener(f"scr_door_{i+1}", "M3x10 나사", (x, -5, z), (0, -1, 0), 3, 10, 22, thread_into="door_outer", clamps=["door_inner_bowl"])
add("door_gasket", ytube(410, 384, -4, 0, CX, CZ), "실리콘", "압출 링", 22)
add("door_magnet", ycyl(10, -7, -2, *mag), "네오디뮴", "표준품 Ø10x5", 22, kind="cots")
dl = union(cyl_axis(12, (75, -10, 440.2), (75, -10, 479.8)), box(69, 81, -34, -10, 445, 475), box(75, 130, -34, -30, 445, 475))
dl = dl.cut(cyl_axis(6, (75, -10, 430), (75, -10, 490)))
for (x, z) in HA_SCR:
    dl = dl.cut(ycyl(4.5, -35, -29, x, z))
add("hinge_door_leaf", dl, "SPCC 2.0 니켈 도금", "레이저 + 절곡 + 컬링", 22)
for (x, z) in HA_SCR:
    fastener(f"scr_hingeleaf_{z}", "M4x10 나사", (x, -34, z), (0, 1, 0), 4, 10, 22, thread_into="door_outer", clamps=["hinge_door_leaf"])
step(23, "경첩 핀", (0, 0, -1), 150)
add("hinge_pin", cyl_axis(6, (75, -10, 398), (75, -10, 522)), "STS304", "핀 가공 (아래 E링 홈)", 23)

# =========================================================== 24. 윗판
step(24, "윗판", (0, 0, -1), 100)
tp = Sheet(600, 600, T, (0, 0, 849.2), (1, 0, 0), (0, 0, 1))
tp.flange("v0", 20.8, -1)
for x in (8, 592):
    for y in (100, 500):
        tp.hole((x, y, 850), 4.5)
add("top_panel", tp.solid(), SECC + " 0.8", LASER + " + 분체도장", 24, flat=tp.flat())
for x in (8, 592):
    for y in (100, 500):
        fastener(f"scr_top_{x}_{y}", "ST4.2x9.5 태핑", (x, y, 850), (0, 0, -1), 4.2, 5, 24,
                 thread_into="side_panel_L" if x < 300 else "side_panel_R", clamps=["top_panel"])

# =========================================================== 바닥판 (구멍이 모두 모인 뒤)
bp = Sheet(598.4, 598.4, 1.2, (0.8, 0.8, 20), (1, 0, 0), (0, 0, 1))
for e in ("u0", "u1", "v0", "v1"):
    bp.flange(e, 20)
for y in SIDE_BASE_Y:
    bp.fhole("u0", (1.4, y, 30), 3.5); bp.fhole("u1", (598.6, y, 30), 3.5)
for x in (100, 500):
    bp.fhole("v0", (x, 1.4, 30), 3.5)
for x in (60, 300):
    bp.fhole("v1", (x, 598.6, 30), 3.5)
for (x, y, d) in base_holes:
    bp.hole((x, y, 20), d)
PARTS_BASE = bp
add("base_pan", bp.solid(), SECC + " 1.2", LASER, 1, flat=bp.flat())

STEPS.sort(key=lambda s: s["no"])
META = dict(belt_length=blen, belt_wraps=bwraps, drum_rear_holes=len(pts))

if __name__ == "__main__":
    import trimesh
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    info = {}
    for n, p in PARTS.items():
        sh = p["shape"]
        cq.exporters.export(cq.Workplane().add(sh), os.path.join(OUT, "parts", f"{n}.step"))
        cq.exporters.export(cq.Workplane().add(sh), os.path.join(OUT, "parts", f"{n}.stl"), tolerance=0.2, angularTolerance=0.3)
        bb = sh.BoundingBox()
        info[n] = dict(material=p["material"], process=p["process"], kind=p["kind"], step=p["step"], note=p["note"],
                       volume_cm3=round(sh.Volume() / 1000, 2), solids=len(sh.Solids()),
                       bbox=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)])
    fs = []
    for f in FASTENERS:
        cq.exporters.export(cq.Workplane().add(f["shape"]), os.path.join(OUT, "parts", f"FAST__{f['name']}.stl"), tolerance=0.2)
        fs.append(dict(name=f["name"], spec=f["spec"], step=f["step"], kind=f["kind"], thread_into=f["thread_into"], clamps=f["clamps"]))
    json.dump(info, open(os.path.join(OUT, "parts.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(fs, open(os.path.join(OUT, "fasteners.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(dict(steps=STEPS, **META), open(os.path.join(OUT, "steps.json"), "w"), indent=1, ensure_ascii=False)
    print(len(PARTS), "parts,", len(FASTENERS), "fasteners, belt", round(blen), [round(w) for w in bwraps])
    print("multi-solid:", [n for n, v in info.items() if v["solids"] != 1])
