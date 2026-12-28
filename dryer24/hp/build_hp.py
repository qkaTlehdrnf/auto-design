"""24인치(600 mm) 히트펌프 건조기 조립 모델.

외형 600 x 640 x 850 (양산 24인치 히트펌프 건조기와 같은 깊이 급).
드럼 아래에 히트펌프 모듈(PP-T20 사출 하우징 안에 증발기, 응축기), 왼쪽 뒤에 송풍기(BLDC),
오른쪽 앞에 R290 로터리 압축기, 오른쪽 뒤에 드럼 모터와 보조 응축기, 왼쪽 위에 물통 서랍.
공기: 드럼 -> 도어 아래 린트필터 -> 플린스 필터 카세트 -> 증발기 -> 응축기 -> 송풍기 -> 뒤 덕트 -> 드럼 뒤판 구멍
실행: python3 build_hp.py -> out/parts/*.step|stl, out/parts.json, out/steps.json
"""
import math, os, json, sys
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from beltpath import loop

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
W, D, H = 600.0, 640.0, 850.0
T = 0.8
CX, CZ, R_DR = 300.0, 530.0, 270.0
DR_Y0, DR_Y1 = 95.0, 555.0
FAN_C = (470.0, 150.0)          # 송풍기 축 (y, z), 축은 X 방향
FAN_X = (92.0, 146.0)           # 임펠러 폭
MOT = (525.0, 125.0)            # 드럼 모터 축 (x, z), 축은 Y 방향
IDL = (478.0, 262.0)
BELT_Y = (365.0, 375.0)
CMP = (525.0, 115.0)            # 압축기 중심 (x, y)
SECC, STS = "SECC 아연도 강판", "STS430 스테인리스"
LASER = "레이저 절단 + 절곡"
PPT = "PP-T20 (탤크 20 %)"
MOLD = "사출 (수축률 1.0~1.3 % 반영 금형)"

STEPS = []
def step(no, title, direction, travel, bench=False, pre=None, allow=()):
    STEPS.append(dict(no=no, title=title, dir=direction, travel=travel, bench=bench, pre=pre, allow=list(allow)))

def xcyl(d, x0, x1, y, z):
    return cyl_axis(d, (x0, y, z), (x1, y, z))

def zcyl(d, z0, z1, x, y):
    return cyl_axis(d, (x, y, z0), (x, y, z1))

def pipe(pts, d):
    s = None
    for a, b in zip(pts[:-1], pts[1:]):
        c = cyl_axis(d, a, b)
        s = c if s is None else s.fuse(c)
    for p in pts[1:-1]:
        s = s.fuse(cq.Solid.makeSphere(d / 2, V(*p), angleDegrees1=-90, angleDegrees2=90))
    return s.clean()

def hollow_box(x0, x1, y0, y1, z0, z1, t, open_faces=()):
    o = box(x0, x1, y0, y1, z0, z1)
    i = [x0 + t, x1 - t, y0 + t, y1 - t, z0 + t, z1 - t]
    ext = {"x0": (0, -t - 1), "x1": (1, t + 1), "y0": (2, -t - 1), "y1": (3, t + 1), "z0": (4, -t - 1), "z1": (5, t + 1)}
    for f in open_faces:
        k, dv = ext[f]; i[k] += dv
    return o.cut(box(*i))

# =========================================================== 1. 바닥판, 다리
step(1, "바닥판과 조절 다리", (0, 0, 1), 60)
bp = Sheet(598.4, 638.4, 1.2, (0.8, 0.8, 20), (1, 0, 0), (0, 0, 1))
for e in ("u0", "u1", "v0", "v1"):
    bp.flange(e, 20)
FEET = [(40, 40), (560, 40), (40, 600), (560, 600)]
for (x, y) in FEET:
    bp.hole((x, y, 20), 10.5)
for (x, y) in [(CMP[0] - 40, CMP[1] - 35), (CMP[0] + 40, CMP[1] - 35), (CMP[0], CMP[1] + 45)]:
    bp.hole((x, y, 20), 8.5)          # 압축기 방진고무 볼트
add("base_pan", bp.solid(), SECC + " 1.2", LASER + " + 웰드너트", 1, flat=bp.flat())
for i, (x, y) in enumerate(FEET):
    add(f"leveling_foot_{i+1}", union(zcyl(40, 0, 8, x, y), zcyl(10, 8, 19.5, x, y)), "강 + 고무", "표준품 M10 조절발", 1, kind="cots")

# =========================================================== 2. 히트펌프 모듈 아래 하우징
step(2, "히트펌프 모듈 아래 하우징 (PP-T20 사출)", (0, 0, -1), 300)
ML = hollow_box(155, 445, 12, 545, 21.2, 245, 3, open_faces=("z1", "y0"))
ML = ML.cut(xcyl(120, 150, 160, FAN_C[0], FAN_C[1]))               # 송풍기 흡입구
ML = ML.cut(xcyl(12, 150, 160, 290, 32))                            # 응축수 배출구 (왼쪽 벽 아래)
for y in (147, 211, 217, 300):                                      # 열교환기 받침 리브
    ML = ML.fuse(box(158, 442, y, y + 2, 24.2, 66))
ML = ML.fuse(box(158, 442, 297, 299, 24.2, 245))                    # 응축기 뒤 칸막이 (위 열림)
ML = ML.cut(box(160, 440, 296, 300, 70, 244))                       # 칸막이 공기 창
add("hp_module_lower", ML.clean(), PPT, MOLD + ", 두께 3, 빼기구배 1.5°", 2,
    note="바닥은 증발기 쪽에서 왼쪽 배수구로 1° 경사 (모델은 평면)")
add("module_seal_gasket", hollow_box(155, 445, 12, 545, 245, 246.5, 3, open_faces=("z0", "z1", "y0")), "EPDM 스펀지", "타발 가스켓", 2)

# =========================================================== 3. 압축기
step(3, "압축기 (방진고무 위, 어큐뮬레이터 일체)", (0, 0, -1), 300)
cmp_ = union(zcyl(100, 45, 230, *CMP), cq.Solid.makeSphere(50, V(CMP[0], CMP[1], 230), angleDegrees1=0, angleDegrees2=90).scale(1.0),
             box(CMP[0] - 55, CMP[0] + 55, CMP[1] - 50, CMP[1] + 60, 33, 38))
cmp_ = cmp_.cut(box(0, 600, 0, 640, 248, 300))                       # 돔 높이 248
acc = union(zcyl(45, 90, 225, CMP[0], 190), pipe([(CMP[0], 190, 90), (CMP[0], 190, 70), (CMP[0], 160, 70)], 9.52))
add("compressor_R290", cmp_.fuse(acc).clean(), "-", "표준품 R290 로터리 9.5 cc, 220 V 50 Hz (어큐뮬레이터 부착)", 3, kind="cots",
    note="정격 입력 약 0.6~0.75 kW (토출 90 C, 응축 65 C 조건)")
for i, (x, y) in enumerate([(CMP[0] - 40, CMP[1] - 35), (CMP[0] + 40, CMP[1] - 35), (CMP[0], CMP[1] + 45)]):
    add(f"cmp_grommet_{i+1}", zcyl(22, 21.2, 33, x, y).cut(zcyl(8, 20, 34, x, y)), "NBR", "표준품 방진고무", 3, kind="cots")
add("cmp_terminal_cover", box(CMP[0] + 30, CMP[0] + 62, CMP[1] - 18, CMP[1] + 18, 150, 190).cut(zcyl(101, 140, 200, *CMP)),
    "PBT", "압축기 단자 커버 (표준품)", 3, kind="cots")

# =========================================================== 4. 증발기, 응축기
step(4, "증발기·응축기 (모듈에 위에서 내려 꽂음)", (0, 0, -1), 300)
def coil(y0, depth, stubs, fin):
    # 사출 하우징 수축 편차(±0.3 % x 290 mm = ±0.9 mm)를 흡수하도록 양쪽 2.5 mm 여유
    c = union(box(166, 434, y0, y0 + depth, 70, 220),                  # 핀 블록
              box(163, 166, y0, y0 + depth, 68, 222), box(434, 437, y0, y0 + depth, 68, 222),   # 끝판
              box(160.5, 163, y0 + 3, y0 + depth - 3, 72, 218), box(437, 439.5, y0 + 3, y0 + depth - 3, 72, 218))  # 헤어핀
    for y in stubs:
        c = c.fuse(zcyl(9.52, 215, 256, 432, y))
    return c
add("evaporator", coil(150, 58.6, (160, 198), 2.54), "Cu Ø7 + Al 친수 코팅 핀", "3열 7단, 핀 간격 2.54 mm (린트 대비 넓게)", 4)
add("condenser", coil(220, 76.8, (230, 287), 1.81), "Cu Ø7 + Al 핀", "4열 7단, 핀 간격 1.81 mm", 4)

# =========================================================== 5. 모듈 위 덮개
step(5, "모듈 위 덮개 (배관 꼭지가 덮개 구멍을 지나감)", (0, 0, -1), 300)
MU = box(155, 445, 12, 545, 246.5, 249.5)
MU = MU.cut(box(200, 400, 62, 90, 246, 250))                          # 린트 하우징에서 내려오는 입구
for y in (160, 198, 230, 287):
    MU = MU.cut(zcyl(14, 246, 250, 432, y))
MU = MU.fuse(hollow_box(197, 403, 59, 93, 249.5, 252, 3, open_faces=("z0", "z1")))   # 입구 테
add("hp_module_upper", MU.clean(), PPT, MOLD + ", 진동 용착 대신 클립 + 가스켓 (분해 수리 가능)", 5)

# =========================================================== 6. 냉매 배관 (현장 납땜)
step(10.5, "냉매 배관 납땜 (현장 경납, 경로 검사 제외)", (0, 0, 0), 0)
add("pipe_suction", pipe([(432, 160, 256), (432, 160, 264), (CMP[0], 160, 264), (CMP[0], 190, 264), (CMP[0], 190, 225)], 9.52),
    "Cu Ø9.52", "흡입관 (증발기 -> 어큐뮬레이터)", 10.5)
add("pipe_discharge", pipe([(CMP[0], 95, 248), (CMP[0], 95, 274), (424, 95, 274), (424, 287, 274), (432, 287, 274), (432, 287, 256)], 6.35),
    "Cu Ø6.35", "토출관 (압축기 -> 응축기 뒤쪽 입구, 대향류)", 10.5)
add("pipe_liquid", pipe([(432, 230, 256), (432, 230, 280), (470, 230, 280), (470, 230, 300), (470, 600, 300), (470, 600, 237)], 6.35),
    "Cu Ø6.35", "액관 (응축기 -> 보조 응축기)", 10.5)
add("pipe_aux_out", pipe([(568, 600, 237), (568, 600, 296), (568, 350, 296)], 6.35), "Cu Ø6.35", "보조 응축기 -> 드라이어", 10.5)
add("filter_drier", cyl_axis(19, (568, 350, 296), (568, 255, 296)), "-", "표준품 필터 드라이어 15 g (분자체 XH-9)", 10.5, kind="cots")
add("capillary_tube", pipe([(568, 255, 296), (568, 245, 296), (520, 245, 290), (455, 245, 288), (455, 198, 288), (432, 198, 288), (432, 198, 256)], 2.0),
    "Cu Ø2.0/1.2", "모세관 (길이와 내경은 충전 후 과열도 5 K 로 맞춤)", 10.5)

# =========================================================== 7. 드럼 모터
step(7, "드럼 모터와 받침", (0, 0, -1), 300)
mc = None
for y in (410, 488):
    s = box(MOT[0] - 40, MOT[0] + 40, y, y + 2, 21.2, MOT[1] - 30).cut(ycyl(110, y - 1, y + 3, *MOT))
    s = s.fuse(box(MOT[0] - 40, MOT[0] + 40, y - 15, y + 2, 21.2, 23.2))
    mc = s if mc is None else mc.fuse(s)
add("drum_motor_cradle", mc, "SPCC 2.0", LASER + " (2장, 바닥판에 리벳)", 7)
mot = union(ycyl(110, 395, 505, *MOT), ycyl(8, 360, 395, *MOT))
add("drum_motor", mot, "-", "표준품 유도 전동기 100 W 4극, 정역회전 (콘덴서 기동)", 7, kind="cots")
add("drum_motor_pulley", ycyl(15.2, 363, 377, *MOT).cut(ycyl(8, 362, 378, *MOT)), "Al", "4PJ 풀리 유효 Ø15, 축에 압입 (모터와 함께 반입)", 7, kind="cots")

# =========================================================== 8. 아이들러 브래킷
step(8, "아이들러 브래킷 (앞에서 모터 축에 끼워 밀어 넣음)", (0, 1, 0), 140)
ib = box(465, 560, 378, 381, 40, 290).cut(ycyl(24, 377, 382, *MOT))
ib = ib.fuse(box(465, 560, 381, 400, 40, 42))
ib = ib.fuse(ycyl(12, 362, 378, *IDL))
add("idler_bracket", ib.clean(), "SPCC 2.0", LASER + ", 축 스터드 용접", 8)
add("idler_pulley", ycyl(50, 364, 376, *IDL).cut(ycyl(12.5, 363, 377, *IDL)), "PA66 + 6001 베어링", "표준품 아이들러 Ø50", 8, kind="cots")

# =========================================================== 9. 송풍기
step(9, "송풍기 (작업대에서 하우징·임펠러·BLDC 모터 조립 후 위에서)", (0, 0, -1), 320, bench=True)
fh_o = union(xcyl(250, 85, 152, *FAN_C), box(85, 152, FAN_C[0], 600, FAN_C[1], 275))
fh_i = union(xcyl(244, 88, 149, *FAN_C), box(88, 149, FAN_C[0], 601, FAN_C[1] + 3, 272))
fh = fh_o.cut(fh_i).cut(xcyl(120, 148, 153, *FAN_C)).cut(xcyl(20, 84, 89, *FAN_C))
fh = fh.cut(box(80, 160, 0, 640, 0, 21.3))
add("fan_scroll_housing", fh.clean(), PPT, MOLD + " (2분할, 클립)", 9)
imp = xcyl(170, FAN_X[0], FAN_X[1], *FAN_C).cut(xcyl(140, FAN_X[0] + 3, FAN_X[1] + 1, *FAN_C)).fuse(xcyl(30, FAN_X[0], FAN_X[0] + 20, *FAN_C))
for k in range(36):
    a = 2 * math.pi * k / 36
    y = FAN_C[0] + 77.5 * math.cos(a); z = FAN_C[1] + 77.5 * math.sin(a)
    imp = imp.fuse(box(FAN_X[0], FAN_X[1] - 4, y - 0.6, y + 0.6, z - 7, z + 7).rotate(V(0, y, z), V(1, y, z), math.degrees(a) + 30))
imp = imp.cut(xcyl(144, FAN_X[0] + 3, FAN_X[1] + 1, *FAN_C)).fuse(xcyl(170, FAN_X[0], FAN_X[0] + 3, *FAN_C)).cut(xcyl(8, 80, 160, *FAN_C))
imp = imp.fuse(xcyl(170, FAN_X[1] - 3, FAN_X[1], *FAN_C).cut(xcyl(124, FAN_X[1] - 4, FAN_X[1] + 1, *FAN_C)))
add("fan_impeller_D170", imp.clean(), "PP-G20", "사출, 전곡형 36날 Ø170 x 54", 9)
add("fan_bldc_motor", union(xcyl(90, 42, 85, *FAN_C), xcyl(8, 85, FAN_X[0] + 20, *FAN_C)), "-", "표준품 BLDC 310 V 120 W 외장 드라이버", 9, kind="cots")
add("fan_inlet_gasket", xcyl(132, 152, 155, *FAN_C).cut(xcyl(120, 151, 156, *FAN_C)), "EPDM 스펀지", "타발 링", 9)

# =========================================================== 10. 보조 응축기 + 냉각팬
step(10, "보조 응축기와 냉각팬 (오른쪽 뒤 구석)", (0, 0, -1), 300)
aux = union(box(465, 580, 595, 630, 40, 230), zcyl(6.35, 230, 237, 470, 600), zcyl(6.35, 230, 237, 568, 600))
add("aux_condenser", aux, "Cu Ø7 + Al 핀", "2열 6단 (넘치는 열 300~400 W 를 실내로)", 10)
af = box(465, 585, 560, 585, 75, 195).cut(xcyl(116, 466, 584, 572, 135) if False else ycyl(116, 559, 586, 525, 135))
af = af.fuse(ycyl(40, 565, 580, 525, 135))
add("aux_fan_120", af, "-", "표준품 DC 12 V 120 mm 축류팬", 10, kind="cots")
add("aux_bracket", box(465, 589, 585, 595, 40, 42).fuse(box(465, 589, 545, 560, 40, 42)).fuse(box(586, 589, 545, 630, 40, 230)),
    "SPCC 1.0", LASER, 10)

# =========================================================== 11. 배수 펌프, 전기함
step(11, "응축수 섬프·펌프와 전기함", (0, 0, -1), 300)
add("condensate_sump", hollow_box(60, 150, 255, 335, 21.2, 80, 2.5, open_faces=("z1",)), "PP", "사출", 11)
add("condensate_pump", union(zcyl(40, 60, 110, 105, 295), zcyl(8, 110, 125, 105, 295)), "-", "표준품 응축수 펌프 15 W, 양정 1 m", 11, kind="cots")
add("ebox", hollow_box(28, 150, 40, 240, 21.2, 150, 1.0, open_faces=("z1",)), SECC + " 1.0", LASER, 11)
add("main_pcb", box(35, 143, 50, 230, 30, 31.6), "FR4", "제어 + 압축기 릴레이 + BLDC 드라이버", 11)
add("ebox_lid", box(28, 150, 40, 240, 150, 151), SECC + " 1.0", LASER, 11)

# =========================================================== 12-13. 옆판
def side_panel(left):
    if left:
        s = Sheet(638.4, 829.2, T, (0, 0.8, 20), (0, 1, 0), (1, 0, 0))
    else:
        s = Sheet(638.4, 829.2, T, (600, 639.2, 20), (0, -1, 0), (-1, 0, 0))
    s.flange("u0", 15.8, span=(32, 827.4)).flange("u1", 15.8, span=(32, 827.4)).flange("v1", 15.8)
    ua, ub = (550, 600) if left else (638.4 - 600, 638.4 - 550)
    s.frect("v1", ua, ub, -1, 17)                    # 뒤 칸막이가 위에서 내려오도록 윗 플랜지 노치
    s.frect("u0" if left else "u1", 221, 749, -1, 17)   # 앞 플랜지는 위아래 탭만 (앞 칸막이가 앞에서 들어오도록)
    return s
step(12, "왼쪽 옆판", (1, 0, 0), 150)
sl = side_panel(True); add("side_panel_L", sl.solid(), SECC + " 0.8", LASER + " + 분체도장", 12, flat=sl.flat())
step(13, "오른쪽 옆판", (-1, 0, 0), 150)
sr = side_panel(False); add("side_panel_R", sr.solid(), SECC + " 0.8", LASER + " + 분체도장", 13, flat=sr.flat())

# =========================================================== 14. 뒤 칸막이 묶음
step(14, "뒤 칸막이 묶음 (베어링 하우징·펠트, 위에서)", (0, 0, -1), 900, bench=True)
rb = Sheet(598.4, 593, 1.0, (0.8, 576, 255), (1, 0, 0), (0, -1, 0))
rb.rect((79.2, 0, 254), (161, 0, 292))                        # 송풍기 출구 노치
rb.rect((460, 0, 254), (599.2, 0, 318))                       # 보조 응축기·액관 노치
rb.hole((CX, 0, CZ), 42)
RB_HOLES = [(CX + 200 * math.cos(math.radians(a)), CZ + 200 * math.sin(math.radians(a))) for a in range(0, 360, 30)]
for (x, z) in RB_HOLES:
    rb.hole((x, 0, z), 56)
add("rear_bulkhead", rb.solid(), SECC + " 1.0", LASER, 14, flat=rb.flat())
add("bearing_housing", ycyl(80, 576, 600, CX, CZ).cut(ycyl(47, 578, 601, CX, CZ)).cut(ycyl(30, 575, 580, CX, CZ)).fuse(ytube(110, 80, 576, 579, CX, CZ)),
    "ADC12", "다이캐스트 + 베어링 자리 가공", 14)
add("bearing_6204", ytube(47, 20, 584, 598, CX, CZ), "-", "표준품 6204-2RS", 14, kind="cots")
add("rear_felt_seal", ytube(524, 494, 555.5, 575, CX, CZ), "내열 펠트", "띠 접착", 14)

# =========================================================== 15. 뒤 덕트
step(15, "뒤 덕트·환형 플레넘 (뒤에서)", (0, -1, 0), 120)
duct_o = union(box(80, 160, 600, 636, 145, 470), ytube(500, 120, 578, 636, CX, CZ))
duct_i = union(box(83, 157, 603, 633, 148, 470), ytube(494, 126, 575, 633, CX, CZ))
duct = duct_o.cut(duct_i).cut(box(84, 153, 599, 604, 150, 275))      # 송풍기 출구 연결
add("rear_duct", duct.clean(), "PP (내열 110 C 등급)", "블로우/사출 2분할, 뒤 칸막이에 가스켓", 15)

# =========================================================== 16. 드럼
step(16, "드럼 묶음 (앞에서 밀어 축을 베어링에)", (0, 1, 0), 620, bench=True)
add("drum_shell", ytube(540, 538.8, DR_Y0 + 1, DR_Y1, CX, CZ), STS + " 0.6", "롤 벤딩 + 심 용접 (엠보 패턴)", 16)
add("drum_front_ring", union(ytube(538.8, 510, DR_Y0, DR_Y0 + 1, CX, CZ), ytube(538.8, 536.8, DR_Y0 + 1, DR_Y0 + 15, CX, CZ)), STS + " 1.0", "프레스", 16)
head = union(ycyl(538.8, DR_Y1 - 1, DR_Y1, CX, CZ), ytube(538.8, 536.8, DR_Y1 - 14, DR_Y1 - 1, CX, CZ))
pts = []
for rr in (165, 190, 215, 238):
    n = int(2 * math.pi * rr / 14)
    pts += [(CX + rr * math.cos(2 * math.pi * i / n), CZ + rr * math.sin(2 * math.pi * i / n)) for i in range(n)]
head = head.cut(cq.Workplane("XZ", origin=(0, DR_Y1 + 1, 0)).pushPoints(pts).circle(3).extrude(3).val())
add("drum_rear_head", head, STS + " 1.0", "천공 + 프레스", 16, note=f"흡기 구멍 Ø6 x {len(pts)}")
add("drum_hub", union(ycyl(100, DR_Y1, DR_Y1 + 6, CX, CZ), ycyl(24, DR_Y1 + 6, 584, CX, CZ), ycyl(20, 584, 606, CX, CZ)).cut(ytube(21, 19, 601, 602.2, CX, CZ)),
    "S45C", "선반 (축 Ø20 g6, 스냅링 홈)", 16)
lif = None
for a in (90, 210, 330):
    prof = cq.Workplane("XZ", origin=(0, DR_Y0 + 20, 0)).polyline([(-18, 0), (18, 0), (6, 45), (-6, 45)]).close().extrude(-(DR_Y1 - DR_Y0 - 40)).val()
    l = prof.translate(V(0, 0, -(R_DR - 0.6))).rotate(V(0, 0, 0), V(0, -1, 0), a - 270).translate(V(CX, 0, CZ))
    lif = l if lif is None else lif.fuse(l)
lif = lif.cut(ytube(700, 538.8, 0, 640, CX, CZ))
add("drum_lifters_x3", lif, "PP", "사출 (속 빈 리프터)", 16)

step(17, "축 뒤에 스냅링 (뒤 덕트 가운데 구멍으로, 플라이어)", (0, -1, 0), 80, allow=[("circlip_DIN471_20", "drum_hub")])
add("circlip_DIN471_20", ytube(27, 19, 601, 602.2, CX, CZ).cut(box(CX - 3, CX + 3, 595, 610, CZ - 15, CZ)), "스프링강", "표준품 DIN 471 Ø20", 17, kind="cots")

step(18, "벨트 걸기 (유연 부품, 경로 검사 제외)", (0, 0, 0), 0)
tb = 2.4
bpts, blen, bwraps = loop([((CX, CZ), R_DR + tb / 2 + 0.15), (IDL, -(25 + tb / 2 + 0.15)), (MOT, 7.5 + tb / 2 + 0.15)], n_arc=240)
from shapely.geometry import Polygon
band = Polygon(bpts).exterior.buffer(tb / 2, join_style=2)
bw = cq.Workplane("XZ", origin=(0, BELT_Y[0], 0)).polyline(list(band.exterior.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0])).val()
for ii in band.interiors:
    bw = bw.cut(cq.Workplane("XZ", origin=(0, BELT_Y[0] - 1, 0)).polyline(list(ii.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0] + 2)).val())
add("drum_belt", bw, "EPDM 폴리V", f"표준품 4PJ {round(blen / 5) * 5}", 18, kind="cots")

# =========================================================== 19. 앞 칸막이 묶음
step(19, "앞 칸막이 묶음 (롤러·린트 하우징·물통 하우징·수분 전극)", (0, 1, 0), 300, bench=True)
TANK_X0, TANK_X1, TANK_Z1 = 22.0, 145.0, 826.0
def zb(x, c=12.0):
    dx = x - CX
    return (CZ + math.sqrt(R_DR ** 2 - dx * dx) + c) if abs(dx) < R_DR else -1e9
from shapely.geometry import Point, box as sbox
TANK = sbox(TANK_X0, 660, TANK_X1, TANK_Z1).difference(Point(CX, CZ).buffer(R_DR + 16, 512))
def tp(buf):
    g = TANK.buffer(buf, join_style=2) if buf else TANK
    return [tuple(c) for c in g.exterior.coords][:-1]
tpoly = tp(0)
def prism(poly, y0, y1):
    return cq.Workplane("XZ", origin=(0, y0, 0)).polyline(poly).close().extrude(-(y1 - y0)).val()
fbk = Sheet(598.4, 505, 1.0, (0.8, 61, 255), (1, 0, 0), (0, -1, 0))
fbk.hole((CX, 0, CZ), 380).rect((205, 0, 254), (395, 0, 372))
fbk.poly([(x, 0, z) for (x, z) in tp(6)])
add("front_bulkhead", fbk.solid(), SECC + " 1.0", LASER, 19, flat=fbk.flat())
add("front_lip_ring", union(ytube(380, 376, 40, 60, CX, CZ), ytube(392, 380, 59, 60, CX, CZ)), STS + " 0.8", "딥드로잉", 19)
add("front_felt_seal", ytube(530, 500, 61, 94.5, CX, CZ).cut(box(200, 400, 60, 96, 250, 380)), "내열 펠트", "띠 접착", 19)
ROLL = [(CX - 290 * math.sin(math.radians(40)), CZ - 290 * math.cos(math.radians(40))),
        (CX + 290 * math.sin(math.radians(40)), CZ - 290 * math.cos(math.radians(40)))]
for i, (x, z) in enumerate(ROLL):
    add(f"drum_roller_{i+1}", ytube(40, 12, 98, 108, x, z), "PA66 + 608ZZ", "표준품 드럼 롤러", 19, kind="cots")
    add(f"roller_axle_{i+1}", union(ycyl(8, 61, 112, x, z), ycyl(16, 62, 96, x, z)), "S45C", "선반 (볼트 축)", 19)
lh = hollow_box(205, 395, 61.5, 91, 252, 352, 2.5, open_faces=("z0", "z1"))   # 드럼 앞면과 축방향 4 mm (공차 누적 + 드럼 흔들림)
lh = lh.cut(box(212, 388, 87, 92, 258, 345))                         # 드럼 쪽 공기 창
add("lint_housing", lh.clean(), "PP", "사출", 19)
add("moisture_bars", union(box(240, 280, 88.6, 90.6, 300, 306), box(320, 360, 88.6, 90.6, 300, 306)), "STS304", "프레스 (전극 2개)", 19)

th = prism(tp(4), 62, 484).cut(prism(tp(1), 60, 482))
add("tank_housing", th.clean(), "PP", "사출 (물통 레일 + 넘침 배수)", 19)

# =========================================================== 20. 앞판 묶음
step(20, "앞판 묶음 (경첩·조작부)", (0, 1, 0), 200, bench=True)
fp = Sheet(600, 809, T, (0, 0.8, 20), (1, 0, 0), (0, -1, 0))
fp.hole((CX, 0, CZ), 380).rect((159, 0, 43), (441, 0, 244)).rect((230, 0, 772), (580, 0, 822))
fp.rect((TANK_X0 - 2, 0, 657), (TANK_X1 + 2, 0, 830))
add("front_panel", fp.solid(), SECC + " 0.8", LASER + " + 분체도장", 20, flat=fp.flat())
add("control_fascia", union(box(226, 584, -12, 0, 766, 826).cut(box(230, 580, -9, 1, 770, 822)), box(226, 584, -12, -9, 766, 826)),
    "ABS", "사출 + 인쇄", 20)
add("controller_pcb", box(240, 570, -8, -6.4, 774, 818), "FR4", "표시부 + ESP32", 20)
add("hinge_frame_leaf", union(box(55, 88, -2, 0, 470, 590), cyl_axis(12, (75, -10, 475), (75, -10, 515)), cyl_axis(12, (75, -10, 545), (75, -10, 585))).cut(cyl_axis(6, (75, -10, 460), (75, -10, 600))),
    "SPCC 2.0 니켈", "레이저 + 절곡 + 컬링", 20)

step(21, "린트필터 (도어 입구 아래 슬롯에 위에서)", (0, 0, -1), 140)
lf = hollow_box(212, 388, 64.5, 88, 262, 338, 2, open_faces=("z1",)).fuse(box(280, 320, 64.5, 88, 336, 350).cut(box(282, 318, 66.5, 86, 335, 347)))
add("lint_filter", lf, "PP + STS304 #80 망", "사출 인서트", 21)

step(22, "물통 서랍 (앞에서)", (0, 1, 0), 430)
tank = prism(tpoly, 50, 470).cut(prism(tp(-2), 52, 468))
tank = tank.fuse(box(TANK_X0, TANK_X1, 4, 50, 660, 826).cut(box(TANK_X0 + 20, TANK_X1 - 20, 3, 30, 790, 815)))
add("water_tank", tank.clean(), "PP 투명", "블로우 성형 + 앞 손잡이 사출 (5.0 L, 만수 플로트 4.5 L)", 22, note="체적은 vol_L 참고")

step(23, "플린스 필터 카세트 (앞 아래 덮개 겸)", (0, 1, 0), 150)
cas = union(box(161, 439, 1, 5, 44, 243), hollow_box(162, 438, 5, 140, 45, 242, 2, open_faces=("z1", "y1", "y0")))
cas = cas.fuse(box(164, 436, 124, 140, 47, 240))
add("plinth_filter_cassette", cas.clean(), "PP + PU 스펀지 20 ppi", "사출 + 스펀지 (물세척)", 23)

step(24, "문 묶음", (0, 1, 0), 150, bench=True)
add("door_outer", union(ycyl(420, -30, -27, CX, CZ), ytube(420, 414, -27, -8, CX, CZ)), "ABS", "사출", 24)
add("door_inner_bowl", union(ytube(350, 346, -8, 36, CX, CZ), ycyl(350, 33, 36, CX, CZ), ytube(414, 346, -8, -5, CX, CZ)), "PC 투명", "사출", 24)
add("door_gasket", ytube(410, 384, -4, 0, CX, CZ), "실리콘", "압출 링", 24)
add("hinge_door_leaf", union(cyl_axis(12, (75, -10, 515.2), (75, -10, 544.8)), box(69, 81, -34, -10, 520, 540), box(75, 130, -34, -30, 520, 540)).cut(cyl_axis(6, (75, -10, 500), (75, -10, 560))),
    "SPCC 2.0 니켈", "레이저 + 절곡 + 컬링", 24)
step(25, "경첩 핀", (0, 0, -1), 150)
add("hinge_pin", cyl_axis(6, (75, -10, 468), (75, -10, 592)), "STS304", "핀", 25)

step(26, "뒤판", (0, -1, 0), 100)
rp = Sheet(600, 809, T, (0, 640, 20), (1, 0, 0), (0, -1, 0))
for i in range(8):
    rp.rect((470, 0, 60 + 18 * i), (580, 0, 70 + 18 * i))            # 보조 응축기 배기 그릴
rp.hole((CX, 0, CZ), 60)                                              # 스냅링 점검 구멍 (마개)
add("rear_panel", rp.solid(), SECC + " 0.8", LASER + " + 분체도장", 26, flat=rp.flat())

step(27, "윗판", (0, 0, -1), 100)
tp = Sheet(600, 640, T, (0, 0, 849.2), (1, 0, 0), (0, 0, 1))
tp.flange("v0", 20.8, -1)
add("top_panel", tp.solid(), SECC + " 0.8", LASER + " + 분체도장", 27, flat=tp.flat())

STEPS.sort(key=lambda s: s["no"])
TANK_VOL_L = TANK.buffer(-2).area * 416 / 1e6
META = dict(belt_length=blen, belt_wraps=bwraps, tank_gross_L=round(TANK_VOL_L, 2), drum_rear_holes=len(pts))

if __name__ == "__main__":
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
    json.dump(info, open(os.path.join(OUT, "parts.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(dict(steps=STEPS, **META), open(os.path.join(OUT, "steps.json"), "w"), indent=1, ensure_ascii=False)
    print(len(PARTS), "parts, belt", round(blen), [round(w) for w in bwraps], "tank gross L", round(TANK_VOL_L, 2))
    print("multi-solid:", [n for n, v in info.items() if v["solids"] != 1])
