"""hp2 형상 기준값과 체결 위치표. build2.py 가 부품을 만들기 전에 import 한다."""
import math
from core import *

# ------------------------------------------------------------- 공통 위치
FEET = [(40, 40), (560, 40), (40, 600), (560, 600)]
# 압축기 방진고무 3점 (몸통 Ø100 바깥, 반지름 68)
GROM = [(CMP[0] + 68 * math.cos(math.radians(a)), CMP[1] + 68 * math.sin(math.radians(a))) for a in (135, 30, 250)]   # 어큐뮬레이터(+y) 위를 피함
CMP_DOUBLER = (450, 597, 33, 200)
# 드럼 롤러 (앞쪽, 아래 ±40°, 반지름 290)
ROLL = [(CX - 290 * math.sin(math.radians(40)), CZ - 290 * math.cos(math.radians(40))),
        (CX + 290 * math.sin(math.radians(40)), CZ - 290 * math.cos(math.radians(40)))]
def roll_rt(i, r, t):
    """롤러 i 의 (반지름 r, 접선 t) -> (x, z). 반지름 방향은 드럼 중심에서 바깥."""
    s = -1 if i == 0 else 1
    er = (s * math.sin(math.radians(40)), -math.cos(math.radians(40)))
    et = (-er[1], er[0])
    return (CX + er[0] * r + et[0] * t, CZ + er[1] * r + et[1] * t)
FB_Y = 59.8                     # 앞 칸막이 앞면 (판 59.8~61, 1.2 mm)
RBR_Y = (61.0, 63.0, 112.0, 114.0)   # 롤러 브래킷 앞벽, 뒷벽
# 송풍기 (Y축, 외장 로터 BLDC 내장)
FX, FZ = 225.0, 148.0           # 송풍기 축 (x, z)
FY = (546.0, 549.0, 553.5, 632.0, 636.0)   # 앞판 바깥, 앞판 안, 임펠러 앞, 임펠러 뒤, 뒷벽 바깥
R_T, K_SP = 93.0, math.log(123.0 / 93.0) / (1.5 * math.pi)   # 혀 반지름, 로그 나선 계수
def r_sp(th):
    return R_T * math.exp(K_SP * th)
FAN_OUT = (FX + R_T, FX + r_sp(2 * math.pi))   # 목 (x)
DIFF_TOP = (318.0, 440.0, 250.0)               # 출구 확산부 윗단 x0, x1, z
RISER = (300.0, 445.0, 578.0, 636.0)           # 뒤 덕트 세움관 바깥 x0,x1,y0,y1
# 히트펌프 모듈
MOD = dict(x0=150.0, x1=455.0, y0=12.0, y1=545.0, z0=21.2, z1=245.0, t=3.0, floor=36.0)
EVAP = dict(y0=150.0, rows=3, ntube=8, depth=58.6, pitch_z=18.75, fin=2.54)
COND = dict(y0=220.0, rows=4, ntube=7, depth=76.8, pitch_z=150.0 / 7, fin=1.81, Do=5.0, Di=4.6)   # Ø5 관: 냉매량 -20 g (sim2 충전량 스윕)
COIL_X = (169.7, 435.3)          # 직관 끝 x
TS_X = ((172.7, 173.9), (431.1, 432.3))   # 관판 x
FIN_X = (174.5, 430.5)
COIL_Z = (70.0, 220.0)
STUB_X = 443.0
SUMP = (100.0, 150.0, 300.0, 380.0)       # 모듈 왼쪽 벽 밖 일체형 섬프 x0,x1,y0,y1
PCB_SO = [(32, 52), (124, 52), (32, 165), (124, 165), (32, 280), (124, 280)]   # 12-26: 245 mm 기판, 가운데 2개 더 (처짐)
EBOX = (20.0, 136.0, 40.0, 290.0, 21.2, 151.0)   # 12-26 전장: 뒤로 50 mm 늘림 (y240~290 비어 있음, 그 뒤 밀봉 모듈), 주 기판 108 x 242
LINT = (150.0, 450.0)                     # 린트 하우징 x
HINGE_SIDE = "R"                         # 12-25 디자인 부서: 경첩 오른쪽 (왼쪽 위 물통 서랍이 열린 문에 걸림), 걸쇠 왼쪽
def MX(x): return 600.0 - x if HINGE_SIDE == "R" else x   # 왼쪽 경첩 기준으로 그린 x 를 거울
def MXR(x0, x1): return (min(MX(x0), MX(x1)), max(MX(x0), MX(x1)))
HINGE_Z = (440.0, 620.0)                  # 425/615 -> 문 중심 530 대칭 (디자인 부서 D1)
HX, HY = MX(75.0), -12.0                      # 경첩 축 x, y
AUX = dict(fx0=478.0, fx1=568.0, fy0=600.0, fy1=628.0, z0=50.0, z1=220.0)
AUX_TS = ((474.0, 475.0), (571.0, 572.0))
DRV_Y = (382.0, 385.0)                    # 드럼 모터·아이들러 받침판 y
PIV = (545.0, 215.0)                      # 아이들러 암 피벗 (x, z)
TANK_X0, TANK_X1, TANK_Z1 = 22.0, 145.0, 826.0
DRUM_HOLE_R, DRUM_HOLE_P = (150, 165, 180, 195, 210, 225), 10.0   # 서버 피로: r120 열(스파이더 테두리 옆) 72.7 MPa 불합격 -> r150 부터

# ============================================================= 체결 위치표
# ---------------- M1 외장·구조
module("M1")
for y in (100, 320, 540):
    joint(f"scr_sL_base_{y}", "ST4.2x9.5 태핑", (0, y, 30), (1, 0, 0), 4.2, 6, 12, thread_into="base_pan", clamps=["side_panel_L"])
    joint(f"scr_sR_base_{y}", "ST4.2x9.5 태핑", (600, y, 30), (-1, 0, 0), 4.2, 6, 13, thread_into="base_pan", clamps=["side_panel_R"])
for z in (380, 600, 820):
    joint(f"scr_rbh_L_{z}", "ST4.2x9.5 태핑", (0, 566, z), (1, 0, 0), 4.2, 6, 14, thread_into="rear_bulkhead", clamps=["side_panel_L"])
    joint(f"scr_rbh_R_{z}", "ST4.2x9.5 태핑", (600, 566, z), (-1, 0, 0), 4.2, 6, 14, thread_into="rear_bulkhead", clamps=["side_panel_R"])
for z in (300, 450, 600, 740):
    joint(f"scr_fbh_L_{z}", "ST4.2x9.5 태핑", (0, 51, z), (1, 0, 0), 4.2, 6, 19, thread_into="front_bulkhead", clamps=["side_panel_L"])
    joint(f"scr_fbh_R_{z}", "ST4.2x9.5 태핑", (600, 51, z), (-1, 0, 0), 4.2, 6, 19, thread_into="front_bulkhead", clamps=["side_panel_R"])
for y in (100, 320, 540):
    joint(f"scr_top_L_{y}", "ST4.2x9.5 태핑", (8, y, 850), (0, 0, -1), 4.2, 5, 29, thread_into="side_panel_L", clamps=["top_panel"])
    joint(f"scr_top_R_{y}", "ST4.2x9.5 태핑", (592, y, 850), (0, 0, -1), 4.2, 5, 29, thread_into="side_panel_R", clamps=["top_panel"])
for z in (150, 800):
    joint(f"scr_fp_L_{z}", "ST4.2x9.5 태핑", (8, 0, z), (0, 1, 0), 4.2, 5, 22, thread_into="side_panel_L", clamps=["front_panel"])
    joint(f"scr_fp_R_{z}", "ST4.2x9.5 태핑", (592, 0, z), (0, 1, 0), 4.2, 5, 22, thread_into="side_panel_R", clamps=["front_panel"])
for x in (60, 540):
    joint(f"scr_fp_base_{x}", "ST4.2x9.5 태핑", (x, 0, 30), (0, 1, 0), 4.2, 5, 22, thread_into="base_pan", clamps=["front_panel"])
for z in (150, 750):   # 12-25 QA·생산기술: 뒤판 나사 16 -> 12 (옆 가운데 z450 2개, 바닥 x150·x450 뺌. QA: 10·8 개는 칸막이 모드 11~20 Hz 로 불가)
    joint(f"scr_rp_L_{z}", "ST4.2x9.5 태핑", (8, 640, z), (0, -1, 0), 4.2, 5, 28, thread_into="side_panel_L", clamps=["rear_panel"])
    joint(f"scr_rp_R_{z}", "ST4.2x9.5 태핑", (592, 640, z), (0, -1, 0), 4.2, 5, 28, thread_into="side_panel_R", clamps=["rear_panel"])
for x in ():
    joint(f"scr_rp_base_{x}", "ST4.2x9.5 태핑", (x, 640, 30), (0, -1, 0), 4.2, 5, 28, thread_into="base_pan", clamps=["rear_panel"])
for x in (247, 353):   # 뒤판 보강 채널 아래 끝을 바닥판에 (채널 플랜지 + 뒤판 + 바닥판 뒤 플랜지)
    joint(f"scr_rp_base_{x}", "ST4.2x9.5 태핑 (끝이 송풍기 하우징 앞 0.4 mm)", (x, 641.6, 30), (0, -1, 0), 4.2, 4.8, 28, thread_into="base_pan", clamps=["rear_panel_stiffener", "rear_panel"])

# ---------------- M2 드럼·구동
module("M2")
for i, (x, z) in enumerate(ROLL):
    joint(f"bolt_roller_{i+1}", "M8x63 육각볼트 + 나일록 너트 (양쪽 지지 축), 토크 18±2 N·m, 스페이서 양 벽 밀착 확인", (x, FB_Y, z), (0, 1, 0), 8, 63, 19,
          clamps=["front_bulkhead", f"roller_spacer_f_{i+1}", f"roller_spacer_r_{i+1}", f"roller_bracket_{i+1}"],
          head=(13, 5.3), nut=(6.5, 13, RBR_Y[3] - FB_Y))
    sg = 1 if i == 0 else -1
    for (rr_, t) in ((316, -17), (316, 17), (342, -30 * sg), (300, 36 * sg)):
        px, pz = roll_rt(i, rr_, t)
        joint(f"scr_rbr_{i+1}_{'a' if t < 0 else 'b'}{'' if rr_ == 316 else '2'}", "M5x8 나사 (브래킷 버링 탭)", (px, FB_Y, pz), (0, 1, 0), 5, 8, 19,
              thread_into=f"roller_bracket_{i+1}", clamps=["front_bulkhead"])
for i in range(2):
    for z in (285, 318):
        xs, ax_ = (0.0, (1, 0, 0)) if i == 0 else (600.0, (-1, 0, 0))
        joint(f"scr_rbr_gus_{i+1}_{z}", "ST4.2x9.5 태핑 (옆판 -> 브래킷 탭)", (xs, 80, z), ax_, 4.2, 5, 19,
              thread_into=f"roller_bracket_{i+1}", clamps=["side_panel_L" if i == 0 else "side_panel_R"])
for k in range(4):
    a = math.radians(45 + 90 * k)
    x, z = CX + 47.5 * math.cos(a), CZ + 47.5 * math.sin(a)
    # 하우징 뒤가 뒤판까지 이어지는 통이 되어 뒤에서 공구가 못 들어감 -> 앞(드럼 쪽)에서 머리, 하우징 주조 보스에 탭 M6
    joint(f"bolt_bh_{k+1}", "M6x14 볼트 (하우징 주조 보스 탭)", (x, 572.8, z), (0, 1, 0), 6, 14, 14,
          thread_into="bearing_housing", clamps=["bearing_doubler", "rear_bulkhead"], head=(10, 4))
for k in range(3):
    a = math.radians(90 + 120 * k)
    joint(f"scr_bhr_{k+1}", "ST4.2x25 태핑 (뒤판 보강 채널 + 뒤판 -> 하우징 통 보스)", (CX + 49 * math.cos(a), 652.0, CZ + 49 * math.sin(a)), (0, -1, 0),
          4.2, 22, 28, thread_into="bearing_housing", clamps=["rear_panel_stiffener", "rear_panel"])
for x in (480, 570):
    joint(f"scr_drv_{x}", "M5x8 나사 (바닥판 웰드너트)", (x, 396, 24.2), (0, 0, -1), 5, 7, 1.3, thread_into="base_pan", clamps=["drive_bracket"])
for x in (500, 550):
    joint(f"scr_cradle_{x}", "M5x8 나사 (바닥판 웰드너트)", (x, 498, 23.2), (0, 0, -1), 5, 6, 1.3, thread_into="base_pan", clamps=["drum_motor_cradle"])
for k in range(4):
    a = math.radians(45 + 90 * k)
    x, z = MOT[0] + 30 * math.cos(a), MOT[1] + 30 * math.sin(a)
    joint(f"scr_mot_{k+1}", "M5x8 나사 (모터 앞 브래킷 탭, 종류 통일 10 -> 8)", (x, DRV_Y[0], z), (0, 1, 0), 5, 8, 1.4,
          thread_into="drum_motor", clamps=["drive_bracket"])
joint("bolt_idler_pivot", "M8 어깨볼트 (뒤에서) + E링 (벨트 면 앞쪽 공간이 없어서)", (PIV[0], DRV_Y[1], PIV[1]), (0, -1, 0), 8, 10, 7,
      clamps=["drive_bracket", "idler_arm"], head=(13, 5.3), nut=(1.2, 14, DRV_Y[1] - 377.0))
LIFT_A, LIFT_Y = (90, 210, 330), (200, 470)
for a in LIFT_A:
    for y in LIFT_Y:
        # 리프터 가운데선 (드럼 아래 기준 각 a)
        ang = math.radians(a)
        nx, nz = math.cos(ang), math.sin(ang)
        joint(f"scr_lift_{a}_{y}", "ST4.8x13 트러스 태핑 (드럼 밖에서)", (CX + 270 * nx, y, CZ + 270 * nz), (-nx, 0, -nz),
              4.8, 13, 16, thread_into="drum_lifters_x3", clamps=["drum_shell"], head=(9.5, 3.0))

# ---------------- M3 히트펌프
module("M3")
# 12-22 밀봉 히트펌프 모듈 (공급사가 용접·충전·누설 시험까지 끝내 납품): 압축기·모듈 하우징·보조 응축기를 받침판 hp_pallet 하나에.
# 압축기 볼트는 받침판 클린치 너트로 (바닥판 관통 없음), 받침판은 바닥판 웰드너트에 위에서 M5 4개.
for i, (x, y) in enumerate(GROM):
    joint(f"bolt_cmp_{i+1}", "M8x25 플랜지 볼트 (받침판 클린치 너트, 방진고무 슬리브)", (x, y, 42.5), (0, 0, -1), 8, 21, 3,
          thread_into="hp_pallet", clamps=[f"cmp_sleeve_{i+1}", f"cmp_grommet_{i+1}", "compressor_R290"], head=(13, 5.3))
for (x, y) in [(141, 25), (141, 270), (464, 500)]:   # 와셔 자리 (여유 구멍) 때문에 벽에서 떨어뜨림
    joint(f"scr_mod_{x}_{y}", "M4x6 나사 (바닥판 웰드너트)", (x, y, 24.2), (0, 0, -1), 4, 6, 2, thread_into="base_pan", clamps=["hp_module_lower"])
for (x, y) in [(464, 60), (464, 250)]:                # 받침판 위 귀 (모듈 하우징을 받침판에 묶음, 공급사 조립)
    joint(f"scr_mod_{x}_{y}", "M4x6 나사 (받침판 클린치 너트)", (x, y, 26.2), (0, 0, -1), 4, 6, 2, thread_into="hp_pallet", clamps=["hp_module_lower", "base_pan"])
PAL_SCR = [(590, 46), (572, 178), (462, 44), (490, 184)]   # 12-25 생산기술: (590,178) 은 x585 토출관이 공구를 막아 (572,178)   # 12-25 생산기술·서비스: 520,186 은 압축기가 공구를 막아 490,184 로, 592 -> 590 (표준 소켓 Ø12 가 바닥판 테두리에 안 닿게)
for (x, y) in PAL_SCR:
    joint(f"scr_pal_{x}_{y}", "M5x8 나사 (바닥판 웰드너트)", (x, y, 23.2), (0, 0, -1), 5, 7, 1.7, thread_into="base_pan", clamps=["hp_pallet", "base_doubler_cmp"])
for y in (599,):   # 뒤쪽은 보조 응축기 관에 공구가 막혀 보조 응축기 브래킷 발이 덮어 누름
    joint(f"scr_palaux_{y}", "M4x6 나사 (바닥판 웰드너트). 12-25: 587.5,599 는 보조 응축기·pipe_aux_out 이 공구를 막아 보조 응축기 받침 발 (579, 630) 으로. 받침판 뒤 발 (y586~612) 은 보조 응축기 브래킷 발 (y595~614) 이 덮고 (448, 615) 나사로 눌러 잡음. 관리: 토크 기록 + 카메라로 발 덮임 확인", (448.0, 615.0, 22.7), (0, 0, -1), 4, 6, 1.8, thread_into="base_pan", clamps=["aux_bracket"])   # (579,630) 은 머리가 보조 응축기 밑에 묻혀 브래킷 왼쪽 발 (x440~456) 로
MOD_BOSS = [(158, 120), (158, 330), (158, 430), (158, 535), (447, 120), (447, 330), (447, 430), (447, 535), (220, 537), (320, 537), (420, 537)]   # 8 -> 11 (서버 휨: 덮개 가스켓 테두리 0.99 mm)
for (x, y) in MOD_BOSS:
    joint(f"scr_lid_{x}_{y}", "PT 4x12 (플라스틱용 태핑)", (x, y, 249.5), (0, 0, -1), 4, 12, 5,
          thread_into="hp_module_lower", clamps=["hp_module_upper"], pilot=3.3)
AUX_SCR = [(500, 594.5), (550, 594.5)]
for (x, y) in AUX_SCR:
    joint(f"scr_auxb_{x}", "M4x6 나사 (바닥판 웰드너트)", (x, y, 22.7), (0, 0, -1), 4, 5, 1.8, thread_into="base_pan", clamps=["aux_bracket"])
for (x, y) in [(470.5, 615), (575.5, 615)]:
    pass
AUX_FAN_SCR = [(472.5, 82.5), (577.5, 82.5), (472.5, 187.5), (577.5, 187.5)]
for (x, z) in AUX_FAN_SCR:
    joint(f"scr_auxfan_{x}_{z}", "M4x30 나사", (x, 563, z), (0, 1, 0), 4, 30, 1.8, thread_into="aux_fan_shroud", clamps=["aux_fan_120"])
for k, x in enumerate((AUX_TS[0][0] - 5, AUX_TS[1][1] + 5)):
    joint(f"scr_auxts_{k}", "M4x6 나사", (x, 632, 26.2), (0, 0, -1), 4, 5, 1.8, thread_into="aux_bracket", clamps=["aux_condenser"])

# ---------------- M4 송풍·공기 경로
module("M4")
FAN_FEET = [(170, 591), (225, 591), (290, 591)]
for (x, y) in FAN_FEET:
    joint(f"scr_fan_{x}", "PT 4x10 (바닥 아래에서, 지그 구멍)", (x, y, 20.0), (0, 0, 1), 4, 9, 8, thread_into="fan_housing_rear", clamps=["base_pan"], pilot=3.3)
def fan_boss(a):
    r = r_sp(math.radians(a)) + 3 + 5
    return (FX + r * math.cos(math.radians(a)), FZ + r * math.sin(math.radians(a)))
FAN_BOSS = [fan_boss(a) for a in (100, 160, 210)]      # 모듈 뒷벽에 가리는 아래·오른쪽 2곳은 스냅 훅
for a, (x, z) in enumerate(FAN_BOSS):
    joint(f"scr_fanc_{a}", "PT 4x12", (x, FY[0], z), (0, 1, 0), 4, 12, 8, thread_into="fan_housing_rear", clamps=["fan_housing_front"], pilot=3.3)
for k in range(3):
    a = math.radians(90 + 120 * k)
    joint(f"scr_fanmot_{k}", "M4x6 나사", (FX + 32 * math.cos(a), FY[4], FZ + 32 * math.sin(a)), (0, -1, 0), 4, 5.5, 8,
          thread_into="fan_motor_extrotor", clamps=["fan_housing_rear"])
for k in range(6):
    a = math.radians((0, 60, 120, 180, 240, 330)[k])
    joint(f"scr_duct_{k}", "ST4.2x9.5 태핑", (CX + 266 * math.cos(a), 578, CZ + 266 * math.sin(a)), (0, -1, 0), 4.2, 6, 15,
          thread_into="rear_bulkhead", clamps=["rear_duct"])
for x in (LINT[0] + 12, LINT[1] - 12):
    for z in (300, 345):
        pass
LINT_SCR = [(141, 345), (459, 345)]
for (x, z) in LINT_SCR:
    joint(f"scr_lint_{x}", "M4x8 나사", (x, FB_Y, z), (0, 1, 0), 4, 8, 19, thread_into="lint_housing", clamps=["front_bulkhead"])

# ---------------- M5 물 관리
module("M5")
TH_SCR = [(12, 700), (107, 723)]
for (x, z) in TH_SCR:
    joint(f"scr_tankh_{x}", "M4x8 나사", (x, FB_Y, z), (0, 1, 0), 4, 8, 19, thread_into="tank_housing", clamps=["front_bulkhead"])
for (x, y) in [(106, 326), (144, 354)]:
    joint(f"scr_pump_{x}", "PT 3x8", (x, y, 84.0), (0, 0, -1), 3, 8, 11, thread_into="hp_module_lower", clamps=["condensate_pump"], pilot=2.5)

# ---------------- M6 도어·조작부
module("M6")
for h, zc in enumerate(HINGE_Z):
    for (x, dz) in [(58, -20), (92, -20), (58, 20), (92, 20)]:
        joint(f"bolt_hinge_{h+1}_{x}_{dz}", "M5x8 나사 (보강판 클린치 너트)", (MX(x), -2.5, zc + dz), (0, 1, 0), 5, 8, 22,
              thread_into=f"hinge_reinf_{h+1}", clamps=[f"hinge_frame_leaf_{h+1}", "front_panel"])
    for x in (130, 150):
        joint(f"scr_dleaf_{h+1}_{x}", "M4x6 나사 (종류 통일 7 -> 6)", (MX(x), -21.5, zc), (0, -1, 0), 4, 6, 26, thread_into="door_outer",
              clamps=[f"hinge_door_leaf_{h+1}"])
for k in range(8):
    a = math.radians(45 * k)
    x, z = CX + 183 * math.cos(a), CZ + 183 * math.sin(a)
    joint(f"scr_door_{k}", "M3.5x10 나사", (x, -5, z), (0, -1, 0), 3.5, 10, 26, thread_into="door_outer", clamps=["door_inner_bowl"], sub=1)
for x in (300, 500):
    joint(f"scr_fascia_{x}", "M3x8 나사", (x, 0.8, 772), (0, -1, 0), 3, 8, 22, thread_into="control_fascia", clamps=["front_panel"])
for (x, z) in [(250, 780), (560, 780), (250, 812), (560, 812)]:
    joint(f"scr_pcb_{x}_{z}", "M2.5x5 나사", (x, -6.4, z), (0, -1, 0), 2.5, 4, 22, thread_into="control_fascia", clamps=["controller_pcb"])
for z in (510, 550):
    joint(f"scr_catch_{z}", "M3x6 나사", (MX(535), 0, z), (0, 1, 0), 3, 6, 22, thread_into="door_catch", clamps=["front_panel"])

# ---------------- M7 전장
module("M7")
for (x, y) in [(26, 46), (130, 46), (26, 284), (130, 284)]:
    joint(f"scr_ebox_{x}_{y}", "M4x6 나사 (바닥판 웰드너트)", (x, y, 22.2), (0, 0, -1), 4, 5, 11.5, thread_into="base_pan", clamps=["ebox"])
for y in (60, 276):
    joint(f"scr_eboxlid_{y}", "M4x6 나사", (19, y, 140), (1, 0, 0), 4, 5, 11.6, thread_into="ebox", clamps=["ebox_lid"])
for (x, y) in PCB_SO:
    joint(f"scr_mainpcb_{x}_{y}", "M3x6 나사 (스탠드오프)", (x, y, 32.8), (0, 0, -1), 3, 6, 11.5, thread_into="pcb_standoffs", clamps=["main_pcb"])

# 뒤 칸막이 아래 모서리 다리 (서버: 아래 모서리가 옆 나사 6개로만 잡혀 흔들림 모드 7.1/12.2 Hz). 오른쪽은 보조 팬·하네스·배관이 차지해 왼쪽만
joint("scr_rbleg_1", "ST4.2x9.5 태핑 (칸막이 버링 구멍)", (13, 577.5, 275), (0, -1, 0), 4.2, 6, 14, thread_into="rear_bulkhead", clamps=["rear_bulkhead_leg"], module_="M1")
joint("scr_rbleg_2", "ST4.2x9.5 태핑 (칸막이 버링 구멍)", (13, 577.5, 292), (0, -1, 0), 4.2, 6, 14, thread_into="rear_bulkhead", clamps=["rear_bulkhead_leg"], module_="M1")
joint("scr_rbleg_3", "ST4.2x9.5 태핑 (바닥판 버링 구멍)", (13, 588, 22.7), (0, 0, -1), 4.2, 6, 14, thread_into="base_pan", clamps=["rear_bulkhead_leg"], module_="M1")

# 뒤 칸막이 아래쪽 -> 뒤판 스탠드오프 3개 (서버 8차: 앞뒤 흔들림 12.2 Hz, 유효 질량 80 %)
RB_STANDOFF = [(40, 300), (140, 270), (560, 345)]   # 12-23: 위 모서리 2개는 QA 해석에서 효과 없음 (61.0 Hz) -> 되돌림. 인버터 1종 결정으로 57~64 Hz 회전수 금지 대역으로 해결
for k, (x, z) in enumerate(RB_STANDOFF):
    joint(f"scr_rbso_{k+1}", "M4x70 나사 (칸막이 웰드너트)", (x, 640.0, z), (0, -1, 0), 4, 66, 28, thread_into="rear_bulkhead",
          clamps=["rear_panel", f"rb_standoff_{k+1}"], head=(7, 2.8), module_="M1")

# 뒤판 보강 채널 위 끝 -> 윗판 뒤 플랜지 (서버 rev11: 위 끝을 묶어야 16.4 -> 28.7 Hz)
for x in (247, 353):
    joint(f"scr_stf_top_{x}", "ST4.2x9.5 태핑 (윗판 뒤 플랜지 버링)", (x, 641.6, 840), (0, -1, 0), 4.2, 4.8, 29, thread_into="top_panel",
          clamps=["rear_panel_stiffener"], module_="M1")

joint("scr_pclip_1", "M3x6 나사 (모듈 받침판 기둥 버링 탭, 공급사 장착)", (585.0 - 9, 300.0, 291.2), (0, 0, -1), 3, 6, 10, thread_into="hp_pallet", clamps=["dis_pclip_1"])
joint("scr_pclip_2", "M3x6 나사 (드럼 모터 받침판 탭 버링 탭)", (585.0 - 9, 480.0, 291.2), (0, 0, -1), 3, 6, 10.5, thread_into="drive_bracket", clamps=["dis_pclip_2"])
