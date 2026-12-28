"""24인치 배기식 전기 건조기 CAD (CadQuery 2.x).

좌표: X = 폭 (왼쪽 0 -> 오른쪽 600), Y = 깊이 (앞 0 -> 뒤 600), Z = 높이 (바닥 0).
드럼 축은 Y 방향, 중심 (X=300, Z=460).
실행: python3 build_cad.py  ->  parts/*.step, parts/*.stl, dryer24_assembly.step/.glb, mass.json
"""
import math, os, json
import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(OUT, "parts"); os.makedirs(P, exist_ok=True)

W, D, H = 600.0, 600.0, 850.0
T_SHEET = 0.8                      # 캐비닛 강판
CX, CZ = 300.0, 460.0              # 드럼 축
DR_D, DR_L, DR_T = 540.0, 440.0, 0.6
DR_Y0 = 75.0                       # 드럼 앞 끝
DR_Y1 = DR_Y0 + DR_L               # 515
DOOR_D = 360.0                     # 투입구
BELT_Y = 330.0                     # 벨트가 드럼을 감는 위치
MX, MZ = 380.0, 100.0              # 모터 축 (X, Z)
MOTOR_Y0, MOTOR_L, MOTOR_D = 160.0, 150.0, 120.0
PUL_D = 15.0
BLOWER_D_IMP, BLOWER_Y0, BLOWER_W = 150.0, 70.0, 60.0

def yaxis_cyl(d, l, x, y0, z):
    """Y 방향 원기둥 (y0 에서 +Y 로 l)."""
    return cq.Workplane("XZ", origin=(x, y0, z)).circle(d / 2).extrude(-l)

def yaxis_tube(do, di, l, x, y0, z):
    return cq.Workplane("XZ", origin=(x, y0, z)).circle(do / 2).circle(di / 2).extrude(-l)

parts = {}

# ---------------- 캐비닛 ----------------
base = (cq.Workplane("XY").box(W, D, 1.2, centered=False).translate((0, 0, 20))
        .union(cq.Workplane("XY").box(W, 30, 20, centered=False).translate((0, 0, 0)).cut(
            cq.Workplane("XY").box(W - 2.4, 28, 20, centered=False).translate((1.2, 1.2, 0))))
        .union(cq.Workplane("XY").box(W, 30, 20, centered=False).translate((0, D - 30, 0)).cut(
            cq.Workplane("XY").box(W - 2.4, 28, 20, centered=False).translate((1.2, D - 29.2, 0)))))
parts["base_pan"] = base
side = cq.Workplane("XY").box(T_SHEET, D, H - T_SHEET - 21.2, centered=False)
parts["side_panel_L"] = side.translate((0, 0, 21.2))
parts["side_panel_R"] = side.translate((W - T_SHEET, 0, 21.2))
parts["top_panel"] = (cq.Workplane("XY").box(W, D, T_SHEET, centered=False).translate((0, 0, H - T_SHEET))
                      .union(cq.Workplane("XY").box(W - 2 * T_SHEET, 20, 19.2, centered=False).translate((T_SHEET, T_SHEET, H - 20))
                             .cut(cq.Workplane("XY").box(W - 4, 19, 19, centered=False).translate((2, 2, H - 21)))))
front = cq.Workplane("XY").box(W - 2 * T_SHEET, T_SHEET, H - 20 - 21.2, centered=False).translate((T_SHEET, 0, 21.2))
front = front.cut(yaxis_cyl(DOOR_D + 20, 10, CX, -1, CZ))
front = front.cut(cq.Workplane("XY").box(200, 10, 60, centered=False).translate((CX - 100, -1, 760)))  # 조작부 창
front = front.cut(cq.Workplane("XY").box(202, 10, 113, centered=False).translate((CX - 101, -1, 151)))  # 린트필터 서랍 구멍
parts["front_panel"] = front
rear = cq.Workplane("XY").box(W - 2 * T_SHEET, T_SHEET, H - T_SHEET - 21.2, centered=False).translate((T_SHEET, D - T_SHEET, 21.2))
EXX = MX + 160.0                                                        # 배기 덕트 중심 X
rear = rear.cut(yaxis_cyl(102, 10, EXX, D - 5, MZ))                   # 배기구 Ø100
for i in range(3):                                                      # 흡기 루버 (히터 박스 위)
    rear = rear.cut(cq.Workplane("XY").box(300, 10, 8, centered=False).translate((150, D - 5, 795 + i * 14)))
rear = rear.cut(yaxis_cyl(22, 10, 520, D - 5, 60))                   # 전원선 부싱
parts["rear_panel"] = rear

# ---------------- 앞 칸막이 (front bulkhead) ----------------
fb = cq.Workplane("XY").box(W - 60, 1.0, 595, centered=False).translate((30, 40, 160))
fb = fb.cut(yaxis_cyl(DOOR_D, 10, CX, 35, CZ))
fb = fb.union(yaxis_tube(DR_D - 8, DR_D - 14, 30, CX, 41, CZ))       # 드럼 앞 가장자리 받침 립
for i in range(4):                                                      # 배기 그릴 (문 아래, 립 안쪽)
    fb = fb.cut(cq.Workplane("XY").box(140, 10, 8, centered=False).translate((CX - 70, 35, 216 + i * 12)))
parts["front_bulkhead"] = fb
# 앞 드럼 롤러 2개 (드럼 앞 립을 아래에서 받침, ±40° 위치)
for k, s in (("L", -1), ("R", 1)):
    a = math.radians(40)
    rx = CX + s * (DR_D / 2 + 25) * math.sin(a)
    rz = CZ - (DR_D / 2 + 25) * math.cos(a)
    parts[f"drum_roller_{k}"] = (yaxis_cyl(50, 18, rx, 78, rz).cut(yaxis_cyl(8, 20, rx, 77, rz))
                                 .union(yaxis_cyl(8, 50, rx, 41, rz)))
# 린트필터 (앞판 문 아래 슬롯에 꽂는 망 프레임)
lf = cq.Workplane("XY").box(200, 33, 115, centered=False).translate((CX - 100, 5, 150))      # 앞판 뒤 서랍식 필터 (아래로 공기)
lf = lf.cut(cq.Workplane("XY").box(190, 27, 117, centered=False).translate((CX - 95, 8, 149)))
lf = lf.union(cq.Workplane("XY").box(200, 4, 113, centered=False).translate((CX - 100, 1, 151)))   # 서랍 앞판
lf = lf.union(cq.Workplane("XY").box(200, 33, 0.5, centered=False).translate((CX - 100, 5, 152)))   # 메시 (0.5 mm 표현)
parts["lint_filter"] = lf
ld = cq.Workplane("XY").box(240, 64, 127, centered=False).translate((200, 4, 23))
ld = ld.cut(cq.Workplane("XY").box(236, 60, 127, centered=False).translate((202, 6, 25)))       # 위가 열림 (필터 아래)
ld = ld.cut(yaxis_cyl(96, 5, MX, 66, MZ))                                                       # 뒤쪽 -> 송풍기 흡입구
parts["lint_duct"] = ld

# ---------------- 드럼 ----------------
drum = yaxis_tube(DR_D, DR_D - 2 * DR_T, DR_L, CX, DR_Y0, CZ)
rear_wall = yaxis_cyl(DR_D, 1.0, CX, DR_Y1 - 1.0, CZ)
# 뒤판 흡기 구멍: 반지름 150~240 링에 Ø6 구멍 (총 개구면적 확인은 mass.json)
holes = cq.Workplane("XZ", origin=(0, DR_Y1 + 1, 0))
n_hole = 0
pts = []
for ring_r in (160, 185, 210, 235):
    n = int(2 * math.pi * ring_r / 14)
    for i in range(n):
        th = 2 * math.pi * i / n
        pts.append((CX + ring_r * math.cos(th), CZ + ring_r * math.sin(th)))
n_hole = len(pts)
rear_wall = rear_wall.cut(holes.pushPoints([(x, z) for x, z in pts]).circle(3).extrude(-4))
drum = drum.union(rear_wall)
# 앞 립 (앞 칸막이 받침 립 위에 얹힘)
drum = drum.union(yaxis_tube(DR_D, DR_D - 30, 1.0, CX, DR_Y0, CZ))
# 리프터(배플) 3개, 높이 45, PP 사출 중공 (벽 1.5 mm), 드럼에 M5 볼트 3개씩
lifters = []
for i in range(3):
    th = math.radians(90 + 120 * i)
    lif = (cq.Workplane("XZ", origin=(0, DR_Y0 + 20, 0)).polyline([(-18, 0), (18, 0), (6, 45), (-6, 45)]).close()
           .extrude(-(DR_L - 40)))
    lif = lif.cut(cq.Workplane("XZ", origin=(0, DR_Y0 + 22, 0)).polyline([(-15.5, -1), (15.5, -1), (4.5, 43), (-4.5, 43)]).close()
                  .extrude(-(DR_L - 44)))
    # 드럼 안쪽 벽(반지름 r_in)에 붙이고 중심을 향하게 회전
    r_in = DR_D / 2 - DR_T
    lif = lif.translate((0, 0, -r_in)).rotate((0, 0, 0), (0, -1, 0), math.degrees(th) - 90).translate((CX, 0, CZ))
    lifters.append(lif)
lift = lifters[0]
for l in lifters[1:]:
    lift = lift.union(l)
parts["drum_lifters_PP"] = lift
# 뒤 중심 축 (트러니언)
drum = drum.union(yaxis_cyl(20, 41, CX, DR_Y1 - 1, CZ)).union(yaxis_cyl(60, 4, CX, DR_Y1 - 1, CZ))  # 축 + 보강 플랜지
parts["drum"] = drum

# ---------------- 뒤 칸막이 + 베어링 + 히터 덕트 ----------------
rb = cq.Workplane("XZ", origin=(30, 545, 160)).rect(W - 60, 620, centered=False).extrude(-1.2)
rb = rb.cut(yaxis_cyl(22, 10, CX, 540, CZ))                         # 축 관통 구멍
rb = rb.union(yaxis_tube(80, 47, 18, CX, 527, CZ))                  # 베어링 하우징 (6204-2RS 시트)
rb = rb.union(yaxis_tube(80, 30, 1.2, CX, 545, CZ))                 # 베어링 뒤 턱
# 공기 유입 창: 드럼 뒤판 구멍 링과 마주보는 위쪽 반원 섹터 (폭 90)
sector = (cq.Workplane("XZ", origin=(0, 547, 0)).moveTo(CX, CZ).circle(245).circle(150).extrude(-4)
          .intersect(cq.Workplane("XY").box(600, 10, 400, centered=False).translate((0, 543, CZ + 20))))
rb = rb.cut(sector)
# 펠트 실 링 (드럼 뒤 테두리와 맞닿음)
rb = rb.union(yaxis_tube(DR_D + 4, DR_D - 20, 8, CX, 517, CZ))
parts["bearing_6204"] = yaxis_tube(47, 20, 14, CX, 530, CZ)
parts["trunnion_eclip"] = yaxis_tube(28, 20.5, 1.2, CX, 548, CZ)
rb = rb.union(yaxis_tube(DR_D + 4, DR_D, 21, CX, 524, CZ))   # 실 링과 판을 잇는 프레스 플랜지
parts["rear_bulkhead"] = rb
# 흡기 플레넘 (뒤 칸막이와 뒤판 사이, 위쪽 반원 섹터 덮개)
plen = (cq.Workplane("XZ", origin=(0, 548, 0)).moveTo(CX, CZ).circle(255).circle(140).extrude(-40)
        .intersect(cq.Workplane("XY").box(600, 50, 420, centered=False).translate((0, 546, CZ + 10))))
plen = plen.cut(cq.Workplane("XZ", origin=(0, 549, 0)).moveTo(CX, CZ).circle(252).circle(143).extrude(-37)
                .intersect(cq.Workplane("XY").box(600, 50, 420, centered=False).translate((0, 546, CZ + 13))))
parts["inlet_plenum"] = plen
# 히터 박스: 플레넘 위에 가로로 (360 x 45 x 60), 뒤판 위쪽 루버로 들어온 공기가 코일을 지나 아래 플레넘으로
hb = cq.Workplane("XY").box(360, 45, 60, centered=False).translate((120, 550, 718))
hb = hb.cut(cq.Workplane("XY").box(356, 41, 62, centered=False).translate((122, 552, 717)))
parts["heater_box"] = hb
coil = None
for j in range(3):                       # 니크롬 코일 3가닥 직렬 (선경 1.0, 코일경 8, 길이 320)
    hel = cq.Wire.makeHelix(pitch=3.0, height=320, radius=4.0)
    prof = cq.Workplane("XZ", origin=(4.0, 0, 0)).circle(0.5)
    c = (prof.sweep(cq.Workplane().add(hel), isFrenet=True)
         .rotate((0, 0, 0), (0, 1, 0), 90).translate((140, 562 + j * 10, 733 + j * 14)))
    coil = c if coil is None else coil.union(c)
parts["heater_coil"] = coil
parts["heater_insulator"] = (cq.Workplane("XY").box(4, 41, 56, centered=False).translate((130, 552, 720))
                             .union(cq.Workplane("XY").box(4, 41, 56, centered=False).translate((466, 552, 720))))
parts["highlimit_thermostat"] = cq.Workplane("XY").cylinder(10, 9).translate((200, 572, 783))
parts["thermal_fuse"] = cq.Workplane("XY").box(25, 10, 8).translate((260, 572, 782))
parts["ntc_heater_outlet"] = yaxis_cyl(5, 22, CX, 553, 700)
parts["ntc_exhaust"] = cq.Workplane("XY").cylinder(25, 2.5).translate((MX + 150, 110, MZ + 45))   # 송풍기 출구 전환덕트 윗면에 꽂음

# ---------------- 모터 + 풀리 + 아이들러 + 벨트 ----------------
motor = yaxis_cyl(MOTOR_D, MOTOR_L, MX, MOTOR_Y0, MZ)
motor = motor.union(yaxis_cyl(8, 25, MX, MOTOR_Y0 - 25, MZ))                  # 앞 축 -> 송풍기
motor = motor.union(yaxis_cyl(8, 30, MX, MOTOR_Y0 + MOTOR_L, MZ))             # 뒤 축 -> 풀리
motor = motor.union(cq.Workplane("XY").box(130, 120, 8).translate((MX, MOTOR_Y0 + MOTOR_L / 2, MZ - 56)))  # 받침
parts["motor_quarterHP"] = motor
parts["motor_pulley_4PJ"] = yaxis_cyl(PUL_D, 14, MX, BELT_Y - 7, MZ)
parts["motor_mount"] = (cq.Workplane("XY").box(160, 140, 3, centered=False).translate((MX - 80, MOTOR_Y0 - 5, 21.2))
                        .union(cq.Workplane("XY").box(10, 140, MZ - 56 - 4 - 24.2, centered=False).translate((MX - 70, MOTOR_Y0 - 5, 24.2)))
                        .union(cq.Workplane("XY").box(10, 140, MZ - 56 - 4 - 24.2, centered=False).translate((MX + 60, MOTOR_Y0 - 5, 24.2))))
# 아이들러: 모터 풀리 왼쪽, 스프링 암
IX, IZ = MX - 90, 70.0
parts["idler_pulley"] = yaxis_cyl(50, 16, IX, BELT_Y - 8, IZ).cut(yaxis_cyl(10, 20, IX, BELT_Y - 10, IZ))
parts["idler_arm"] = (cq.Workplane("XY").box(12, 6, 60).rotate((0, 0, 0), (0, 1, 0), -25)
                      .translate((IX - 12, BELT_Y + 11, IZ + 25)))
# 벨트: 드럼 감김부 (폭 10, 두께 2.4) + 직선부 2개
belt = yaxis_tube(DR_D + 4.8, DR_D, 10, CX, BELT_Y - 5, CZ)
def strap(p, q, w=10, t=2.4):
    (x1, z1), (x2, z2) = p, q
    L = math.hypot(x2 - x1, z2 - z1)
    ang = math.degrees(math.atan2(z2 - z1, x2 - x1))
    return (cq.Workplane("XY").box(L, w, t).rotate((0, 0, 0), (0, 1, 0), -ang)
            .translate(((x1 + x2) / 2, BELT_Y, (z1 + z2) / 2)))
# 드럼 바닥 접점 -> 아이들러 -> 모터 풀리 -> 드럼 (단순 표현)
Rb = DR_D / 2 + 1.2
belt = belt.union(strap((CX - 60, CZ - math.sqrt(Rb**2 - 60**2)), (IX, IZ + 25)))
belt = belt.union(strap((IX + 20, IZ - 15), (MX - 7, MZ - 7)))
belt = belt.union(strap((MX + 7, MZ + 2), (CX + 120, CZ - math.sqrt(Rb**2 - 120**2))))
parts["drum_belt_4PJ2390"] = belt

# ---------------- 송풍기 ----------------
imp = yaxis_cyl(BLOWER_D_IMP, 4, MX, BLOWER_Y0 + 10, MZ)
for i in range(24):
    th = 2 * math.pi * i / 24
    bl = (cq.Workplane("XY").box(20, BLOWER_W - 8, 2)
          .rotate((0, 0, 0), (0, 1, 0), -math.degrees(th) - 30)
          .translate((MX + 64 * math.cos(th), BLOWER_Y0 + 14 + (BLOWER_W - 8) / 2, MZ + 64 * math.sin(th))))
    imp = imp.union(bl)
imp = imp.union(yaxis_tube(BLOWER_D_IMP, BLOWER_D_IMP - 30, 3, MX, BLOWER_Y0 + BLOWER_W + 2, MZ))
parts["blower_impeller_D150"] = imp.intersect(cq.Workplane("XY").box(600, 600, 300, centered=False).translate((0, 0, 21.3)))
# 스크롤 하우징 (나선형 근사: 반지름 100 -> 130)
pts = []
for k in range(0, 361, 10):
    th = math.radians(k)
    r = 84 + 18 * k / 360
    pts.append((MX + r * math.cos(th), MZ + r * math.sin(th)))
# 바닥 위로 자르기
scroll = (cq.Workplane("XZ", origin=(0, BLOWER_Y0, 0)).polyline(pts).close().extrude(-(BLOWER_W + 12)))
scroll = scroll.cut(cq.Workplane("XZ", origin=(0, BLOWER_Y0 + 2, 0)).polyline(
    [(MX + (x - MX) * 0.97, MZ + (z - MZ) * 0.97) for x, z in pts]).close().extrude(-(BLOWER_W + 8)))
scroll = scroll.cut(yaxis_cyl(96, 5, MX, BLOWER_Y0 - 1, MZ))           # 흡입구 (린트 덕트 쪽)
scroll = scroll.intersect(cq.Workplane("XY").box(600, 600, 300, centered=False).translate((0, 0, 21.3)))
parts["blower_scroll"] = scroll
# 스크롤 출구 -> 사각 전환 덕트 -> Ø100 배기 덕트 (모터 오른쪽으로 뒤판까지)
tr_o = cq.Workplane("XY").box(117, 80, 104, centered=False).translate((475, 70, MZ - 52))
tr_i = cq.Workplane("XY").box(113, 80, 100, centered=False).translate((477, 72, MZ - 50))
scroll = scroll.cut(tr_o)
scroll = scroll.cut(yaxis_cyl(14, 30, MX, BLOWER_Y0 + 50, MZ))                 # 모터 축 관통 구멍
parts["blower_scroll"] = scroll
trans = tr_o.cut(tr_i).cut(yaxis_cyl(97, 10, EXX, 145, MZ))
parts["blower_outlet_transition"] = trans
parts["exhaust_duct_D100"] = yaxis_tube(100, 97, D - 150 - 5, EXX, 150, MZ).union(yaxis_tube(106, 100, 10, EXX, 150, MZ))

# ---------------- 문, 조작부, 다리 ----------------
door = yaxis_cyl(DOOR_D + 60, 30, CX, -32, CZ).cut(yaxis_cyl(DOOR_D + 20, 26, CX, -28, CZ)).union(
    yaxis_cyl(DOOR_D + 20, 4, CX, -18, CZ))
parts["door"] = door
parts["door_hinge"] = cq.Workplane("XY").box(20, 30, 80).translate((CX - DOOR_D / 2 - 40, -15, CZ))
parts["door_switch"] = cq.Workplane("XY").box(20, 15, 25).translate((CX + DOOR_D / 2 + 25, 12, CZ))
parts["control_box"] = (cq.Workplane("XY").box(200, 90, 60, centered=False).translate((CX - 100, 2, 760))
                        .cut(cq.Workplane("XY").box(196, 86, 56, centered=False).translate((CX - 98, 4, 762))))
parts["controller_pcb"] = cq.Workplane("XY").box(180, 1.6, 50, centered=False).translate((CX - 90, 10, 765))
parts["knob"] = yaxis_cyl(40, 20, CX + 60, -18, 790)
parts["moisture_sensor_bars"] = (cq.Workplane("XY").box(8, 25, 6).translate((CX - 40, 58, 268))
                                 .union(cq.Workplane("XY").box(8, 25, 6).translate((CX + 40, 58, 268))))
for k, (x, y) in enumerate([(40, 40), (W - 40, 40), (40, D - 40), (W - 40, D - 40)]):
    parts[f"foot_{k+1}"] = cq.Workplane("XY").cylinder(15, 18).translate((x, y, -7.5)).union(
        cq.Workplane("XY").cylinder(20, 5).translate((x, y, 5)))

# ---------------- 내보내기 ----------------
COLORS = {"drum": (0.80, 0.82, 0.85), "door": (0.25, 0.30, 0.38), "heater": (0.85, 0.35, 0.15),
          "belt": (0.10, 0.10, 0.10), "motor": (0.30, 0.45, 0.70), "blower": (0.35, 0.65, 0.45),
          "panel": (0.93, 0.93, 0.92), "duct": (0.70, 0.70, 0.65), "default": (0.6, 0.6, 0.6)}
def color_of(n):
    for k, v in (("drum_belt", "belt"), ("drum", "drum"), ("door", "door"), ("heater", "heater"),
                 ("thermal", "heater"), ("highlimit", "heater"), ("motor", "motor"), ("blower", "blower"),
                 ("panel", "panel"), ("duct", "duct"), ("plenum", "duct"), ("base", "panel")):
        if k in n:
            return COLORS[v]
    return COLORS["default"]

STEEL, info = 7.85e-6, {}
DENS = {"drum_lifters_PP": 0.9e-6}
asm = cq.Assembly(name="dryer24")
for n, wp in parts.items():
    shp = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
    cq.exporters.export(wp, os.path.join(P, f"{n}.step"))
    cq.exporters.export(wp, os.path.join(P, f"{n}.stl"), tolerance=0.3, angularTolerance=0.3)
    nsol = len(shp.Solids())
    info[n] = dict(volume_cm3=round(shp.Volume() / 1000, 1), solids=nsol)
    asm.add(wp, name=n, color=cq.Color(*color_of(n)))
import time; t0 = time.time()
asm.save(os.path.join(OUT, "dryer24_assembly.step"))
print("assembly STEP", round(time.time() - t0), "s")
# GLB: 이미 만든 STL 을 색과 함께 묶음 (OCC glTF 내보내기보다 훨씬 빠름)
import trimesh
scene = trimesh.Scene()
for n in parts:
    m = trimesh.load(os.path.join(P, f"{n}.stl"))
    c = [int(255 * v) for v in color_of(n)] + [255]
    m.visual.face_colors = c
    m.apply_scale(0.001)
    scene.add_geometry(m, node_name=n, geom_name=n)
scene.export(os.path.join(OUT, "dryer24_assembly.glb"))
info["_drum_mass_kg_steel"] = round(info["drum"]["volume_cm3"] * 1000 * STEEL, 2)
info["_lifters_mass_kg_PP"] = round(info["drum_lifters_PP"]["volume_cm3"] * 1000 * 0.9e-6, 2)
info["_drum_rear_holes"] = n_hole
info["_drum_rear_open_area_cm2"] = round(n_hole * math.pi * 0.3 ** 2, 1)
json.dump(info, open(os.path.join(OUT, "mass.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in info.items() if k.startswith("_")}, indent=1))
print("multi-solid parts:", [k for k, v in info.items() if isinstance(v, dict) and v["solids"] != 1])
