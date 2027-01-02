# 12-28 D2 앞면 통합 (디자인 design/step_d2_hp10, README 의 "지울 부품" + "설계가 고칠 것" 1~7).
# build2.py 끝 (내보내기 전, realize_fasteners 전) 에서 exec 로 부름: build2 이름공간 그대로 씀.
# 좌표는 hp10 과 같음 (문 중심 x300 z530, 경첩 오른쪽 축 (525, -22)).
from core import JOINTS as _J
_D2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "step_d2_hp10")
def _d2(n): return cq.importers.importStep(os.path.join(_D2, n + ".step")).val()

# ---- 1. 옛 앞면 부품 지움 (front_panel·top_panel 은 같은 이름으로 다시 넣음)
_RM = ("door_outer", "door_inner_bowl", "door_gasket", "door_magnet", "hinge_", "spare_side_plugs", "control_fascia", "knob",
       "button_cap_", "display_lens", "controller_pcb", "front_panel", "top_panel")
_gone = [n for n in list(PARTS) if n.startswith(_RM)]
for _n in _gone:
    PARTS.pop(_n)
_gone_hard = set(_gone) - {"front_panel", "top_panel"}
_J[:] = [j for j in _J if j["thread_into"] not in _gone_hard and not any(c in _gone_hard for c in j["clamps"])
         and not j["name"].startswith(("scr_fp_L_", "scr_fp_R_"))]          # 옛 앞판 옆 나사 (옆판 앞 플랜지가 y2.1 로 물러남) -> 아래 M4 z100 + 걸이로

# ---- 2. 옆판·바닥판 앞 세로 모서리 (README 1): 앞판 R8 (곧은 부분 y13 까지) 자리 비움. 옆판은 y13.3 앞 살을 0.8 안으로 물려 y9.3 까지,
#         바깥 R7.2 로 말아 앞 플랜지 (y2.1~2.9, 안쪽 x8~15.8) 로. 앞판 걸이 탭 z713·770, M4 z100.
def _TEETH(left):
    _r = [z0 + 20.0 * k for z0 in (432.0, 568.0) for k in range(3)]
    return [1060.0 - t - 9.0 for t in _r] if left else _r
def _corner(left):
    mx = (lambda x: x) if left else (lambda x: 600.0 - x)
    def bx(x0, x1, y0, y1, z0, z1):
        a, b = sorted((mx(x0), mx(x1))); return box(a, b, y0, y1, z0, z1)
    arc = Point(8.0, 10.3).buffer(7.2, 128).difference(Point(8.0, 10.3).buffer(6.4, 128)).intersection(sbox(0.0, 3.1, 8.0, 10.3))   # 12-28 18:3x 생산기술: 앞 턱 y2.1 -> 2.6 (보강판 발 1.6 이 앞판과 턱 사이에 들어감)
    if not left:
        from shapely.affinity import scale as _sc
        arc = _sc(arc, xfact=-1, yfact=1, origin=(300, 0))
    ring = cq.Workplane("XY").polyline(list(arc.exterior.coords)[:-1]).close().extrude(847.4 - 52.0).val().translate(V(0, 0, 52.0))
    add_ = union(bx(0.8, 1.6, 10.3, 14.1, 40.5, 849.2), bx(0.0, 1.6, 13.3, 14.1, 40.5, 849.2), ring, bx(8.0, 15.8, 3.1, 3.9, 52.0, 847.4))
    # 12-28 17:4x 생산기술 (mfg/check/d2_1228 2절): 옛 걸이 탭 z713·770 지움 (앞뒤로 안 물림, 문 무게에 문 끝 약 5 mm 처짐)
    #   -> 앞 플랜지 안쪽 가장자리에 홈 (높이 18, 혀보다 10 위): 앞판을 10 mm 높게 대고 경첩판 혀를 홈으로 넣은 뒤 내림
    add_ = add_.cut(bx(14.9, 16.3, 2.9, 4.1, 775.0, 846.0))   # 20:4x 서비스: z846 까지   # 19:2x 서비스: 조작 받침 끝 (x584.5) 이 앞판을 앞으로 뺄 때 턱에 0.3 걸림 -> 그 높이만 턱 안 가장자리 0.9 줄임 (x585.1, 받침과 0.6)
    # 19:3x 상자안: 포크 뒤 혀를 빗살 (9 mm, 간격 20) 로 -> 턱 홈 11 mm 를 빗살 바로 위에. 앞판을 10 mm 높게 대고 넣어 내리면 빗살이 성한 턱 뒤에 앉음
    #   오른쪽 빗살 T = z432·452·472·568·588·608 (+9). 왼쪽은 180° 돌린 자리 1060 - T - 9 (상자·혀 조각 모두 같은 빗살이라 문 방향을 바꿔도 맞음)
    add_ = add_.fuse(box(8.0, 14.5, 5.1, 7.6, 638.3, 639.5) if left else box(585.5, 592.0, 5.1, 7.6, 627.3, 628.5))   # 12-31 생산기술·서비스: 앞판 멈춤 턱 (가장 위 홈의 버리는 살을 덧판에서 뒤로 접음, 모서리 날 없앰 R0.2 이상 = 인증 83절). 앞판을 10.3 mm 올리면 맨 위 빗살이 닿아 멈춤 (9~11 mm 에서만 앞으로 빠지므로)
    add_ = add_.fuse(bx(8.0, 15.8, 3.9, 5.1, 425.0, 635.0))   # 21:1x 생산기술 (fea5.py): 앞 턱 뒤 덧판 1.2 z425~635, 점용접 간격 25 이하 (문 방향을 바꿔도 되게 좌우 모두)
    for _t in _TEETH(left):
        add_ = add_.cut(bx(7.5, 18.5, 2.9, 5.2, _t + 9.0, _t + 20.0))   # 홈은 덧판까지 함께
    add_ = add_.fuse(bx(8.0, 18.0, 3.1, 3.9, 90.0, 110.0)).cut(ycyl(3.4, 1.0, 5.0, mx(12.0), 100.0))   # M4 자리 (플랜지 아래쪽 혀, 앞판 M4 구멍)
    return add_, bx(-1.0, 16.5, -1.0, 13.3, 0.0, 900.0)
for _side, _left in (("side_panel_L", True), ("side_panel_R", False)):
    _add, _cut = _corner(_left)
    PARTS[_side]["shape"] = PARTS[_side]["shape"].cut(_cut).fuse(_add).clean()
    PARTS[_side]["note"] += " | 12-28 D2: 앞 모서리 y13.3 앞을 0.8 안으로 물려 바깥 R7.2 로 말고 앞 플랜지를 y2.1 로, 경첩판 혀 홈 z457.5~475.5·605.5~623.5 (12-28 생산기술), M4 z100"
PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].cut(box(-1, 8.8, -1, 13.3, 0, 60)).cut(box(591.2, 601, -1, 13.3, 0, 60)).clean()
# 12-28 인증 56절: 바닥판 앞 턱을 x45~69.5 에서 z60 까지 올리고 (모듈 아래 하우징 x70 을 피함) 접지 자리는 앞판 눌림 뒤로 2.5 물린 턱 (y3.3~4.5)
PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].cut(box(45.0, 72.5, 0.7, 3.8, 37.2, 41.0)).fuse(union(box(45.0, 69.5, 0.8, 5.0, 36.0, 37.2), box(45.0, 69.5, 3.8, 5.0, 36.0, 60.0))).cut(ycyl(3.4, 0.0, 6.0, 60, 50)).clean()   # 인증 59절: 눌림 Ø22 아래 끝 (z38.2) 과 겹치던 앞 턱 z37.2~40 을 물림, 꺾음을 z36 으로   # 접지 턱 (앞판 눌림 바닥 y3.0~3.8 바로 뒤)
# 원본 라벨 턱 (19:2x 서비스: 방 센서 주머니 x504 와 겹쳐 x503.5 까지): x445~503.5 를 z165 까지, 라벨 면을 앞판 뒤 (y0.8) 에서 0.8 물림 (턱 y1.6~2.8, 라벨 y1.4~1.6, 모듈 아래 하우징 y3 과 0.2) -> 앞판을 10 mm 올리고 내릴 때 창 가장자리가 라벨을 안 긁음
PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].fuse(union(box(445.0, 503.5, 0.8, 2.8, 39.0, 40.2), box(445.0, 503.5, 1.6, 2.8, 39.0, 165.0))).clean()
for j in _J:
    if j["name"] == "earth_fp_base_60":
        j["p"] = (60.0, 3.0, 50.0); j["head"] = (7.0, 2.0); j["spec"] = "M4x8 T20 낮은 머리 + 별 와셔 (12-28 인증 56절: 앞판 접지, z50 눌림 Ø16 깊이 3.0 안, 머리 1.5 + 별 와셔 0.5, 머리 앞면 y+0.5, kick_flap 뒤)"
for _x, _side in ((12.0, "side_panel_L"), (588.0, "side_panel_R")):
    joint(f"scr_fp_{'L' if _x < 300 else 'R'}_100", "M4x8 T20 (12-28 D2: 앞판 아래 양쪽, kick_flap 뒤" + (", 톱니 와셔 접지)" if _x < 300 else ")"),
          (_x, 0.0, 100.0), (0, 1, 0), 4, 8, 22, thread_into=_side, clamps=["front_panel"], pilot=3.4)

# ---- 3. 걸쇠·스위치 5.1 뒤 (README 2), 문 홀 센서 새 자리 (README 3)
PARTS["door_catch"]["shape"] = PARTS["door_catch"]["shape"].translate(V(0, 5.1, 0))
PARTS["door_catch"]["note"] += " | 12-28 D2: 5.1 뒤 (y5.9 부터), 앞판 오목 자리 (y5~5.8) 뒤. 옛 M3 나사 2개는 blank_cover 뒤라 스냅 2개로 (앞판 사각 구멍, 방향 바꿀 때 앞판을 뗌)"
_J[:] = [j for j in _J if not j["name"].startswith("scr_catch_")]
PARTS["door_switch"]["shape"] = PARTS["door_switch"]["shape"].translate(V(0, 5.1, 0))
PARTS["door_hall"]["shape"] = ycyl(15.0, 1.3, 13.3, 97.5, 596.0)
PARTS["door_hall"]["note"] += " | 12-28 D2: 문 자석 (97.5, z596) 뒤, 앞판 Ø16 구멍 안, 앞 끝 y1.3 (blank_cover 뒤 주머니)"

# ---- 4. 조작부 배선 (README 4): 새 기판 (x236~578, y4.5~6.1) 뒤, 받침 ui_carrier_fr (y11.1 까지) 를 피해 y16.5 에서 기판 뒤 커넥터로
PARTS["harness_ui"]["shape"] = pipe([(36, 36, 128), (36, 26, 128), (36, 26, 108), (14, 26, 108), (14, 26, 684), (156, 26, 684), (156, 26, 838), (250, 26, 838), (250, 26, 812), (250, 16.5, 812)], 10)
PARTS["harness_ui"]["note"] += " | 12-28 D2: 끝을 새 기판 뒤 (y16.5) 로, 커넥터는 ui_carrier_fr 창으로"
# ---- 5. 서비스 마개 머리를 앞판과 같은 면 (README 5): 1.2 뒤로
# 12-28 17:4x 생산기술 (mfg/check/d2_1228 fix.py) + 디자인·서비스 동의: 앞판 강판을 마개 둘레에서 1.5 mm 뒤로 누르고 마개 머리 1.6 -> 1.0
#   누름 바깥 x43.5~98.5 z78.5~110.5, 경사 3, 바닥 x46.5~95.5; 머리 x48.5~93.5 z83.5~106.5 앞면 y+0.5 (kick_flap 뒤 y-0.5 와 1.0); 나사 자리만 Ø12.4 앞으로 y-0.8
#   일자 공구 홈 폭 8 은 머리 아래 뒤쪽 가장자리, 밑 틈 2.0; 나사 M4x5 (M4x6 은 시리얼 관 y6 에 닿음), 머리 색 다르게 + 보수 부품 예비 1
#   12-28 18시 설계: 나사 자리를 앞으로 (y-0.8) 두껍게 하면 kick_flap 뒤 (y-0.5, 오목 없음) 와 겹침 -> 서비스 말대로 "마개 오목을 깊게":
#   강판 누름 바닥 (y1.5~2.3) 에서 나사 자리만 Ø14 컵으로 1.3 더 누름 (바닥 y2.8~3.6), 마개 나사 자리 Ø12.4 y0.5~2.75 가 컵 안에, 머리 자리 y2.0
#   -> 낮은 머리 1.5 앞면 y0.5, kick_flap 과 1.0. 나사 M4x4 (끝 y6.0), serial_sleeve 를 y6.5 부터로 물려 0.5
PARTS["service_cap"]["shape"] = union(box(48.5, 93.5, 0.5, 1.5, 83.5, 106.5), ycyl(19.6, 1.5, 4.5, 60, 95), ycyl(11.6, 1.5, 4.5, 86, 95), ycyl(12.4, 0.5, 2.75, 73, 95)).cut(ycyl(8.4, -2.0, 2.0, 73, 95)).cut(ycyl(4.5, -2.0, 3.0, 73, 95)).cut(box(67.0, 75.0, 1.0, 1.5, 83.0, 84.5))
PARTS["service_cap"]["note"] = PARTS["service_cap"].get("note", "") + " | 12-28 머리 1.0 (앞판 1.5 누름 안), 나사 자리만 Ø12.4 y-0.8, 공구 홈 8 (아래 뒤 가장자리), 나사가 빠지는 방식 (디자인 동의)"
for j in _J:
    if j["name"] == "scr_service_cap":
        j["p"] = (73.0, 2.0, 95.0); j["head"] = (7.8, 1.5); j["L"] = 4; j["spec"] = "M4x4 T20 낮은 머리 1.5 (12-28: 머리 색 다른 나사 (M4x6 섞이면 시리얼 관에 닿음), 보수 부품 예비 1)"
def _press(d, x0, x1, z0, z1, y0, g):
    return cq.Workplane("XZ", origin=(0, y0, 0)).center((x0 + x1) / 2, (z0 + z1) / 2).rect(x1 - x0, z1 - z0).workplane(offset=-d).rect(x1 - x0 - 2 * g, z1 - z0 - 2 * g).loft().val()
# ---- 6. 화재 부저: 새 기판 뒤 (받침 뒤 y11.1~15.9, x400 z797; 자리·소리는 전장이 정함)
PARTS["fire_buzzer"]["shape"] = ycyl(12, 6.1, 10.9, 400, 797)   # 12-28 전장: 기판 뒷면에 바로 납땜 (y6.1~10.9), 받침 ui_carrier_fr 에 Ø16 구멍, 24 V, 앞 1 m 65 dBA 목표
PARTS["fire_buzzer"]["note"] += " | 12-28 D2: 새 기판 뒤 (받침 창 뒤), 자리 임시"

# ---- 7. D2 새 부품 (README 새 부품 + 7: door_seal_soft, finger_guard)
for _y, _x in ((523.0, 76.0), (523.0, -76.0), (528.0, 45.0), (528.0, -45.0)):   # 경첩 고정 팔 M5 4개 (앞에서, 막이까지 함께 조임) -> 뒤 탭 판
    if _y == 528.0:   # 19:2x 인증 62절·디자인: 안쪽 둘은 막이 구멍 Ø9.6 을 지나 머리가 고정 팔 (맨 금속, 도면 글) 에 바로 앉음 = 경첩 접지 길 (머리 -> 나사산 -> 보강판 -> 클린칭 -> 앞판 -> 바닥판). 먼저 조임
        joint(f"scr_hinge_{int(_y)}_{int(530 + _x)}", "M5x14 T25 + 풀림 방지 (12-28: 경첩 접지 나사, 막이 Ø9.6 구멍 안, 고정 팔 맨 금속에 앉음, 안쪽 둘 먼저 조임; 끝 y14)", (_y, 0.0, 530.0 + _x), (0, 1, 0), 5, 14.0, 22,
              thread_into="hinge_tap_1", clamps=["hinge_fixed", "front_panel"], pilot=4.2)
        continue
    joint(f"scr_hinge_{int(_y)}_{int(530 + _x)}", "M5x14 T25 (12-28 D2: 막이 finger_guard 의 Ø9.8 자리 (y-3.2) 에서 막이·고정 팔·앞판 오목 자리를 함께 조여 뒤 보강판으로; 막이는 이 바깥 둘이 잡음)", (_y, -3.2, 530.0 + _x), (0, 1, 0), 5, 14.0, 22,
          thread_into="hinge_tap_1", clamps=["finger_guard", "hinge_fixed", "front_panel"], pilot=4.2)
_fp = _d2("front_panel")
_fp = _fp.fuse(box(147.5, 147.8, 0.0, 0.8, 693.5, 842.0))
_fp = _fp.fuse(box(158.2, 159.0, 0.8, 10.8, 49.0, 238.0)).fuse(box(441.0, 441.8, 0.8, 10.8, 49.0, 238.0)).fuse(box(165.0, 435.0, 0.8, 10.8, 42.2, 43.0)).fuse(box(165.0, 435.0, 0.8, 10.8, 244.0, 244.8))   # 12-28 인증·생산기술 (갈고리 버림): 필터 구멍 네 변 안으로 10 mm 턱, 버는 안쪽, 끝 눌러 다듬음, 모서리 넷 R6 이상 틈. 큰 휨 해석 (생산기술): 50 N 당김에 벽 끝 2~4 mm, 놓으면 0, 항복 없음                       # 서랍 구멍 오른쪽 가장자리 147.8 -> 147.5 (고무 턱 기준, 디자인 12-28)
for _z in (785.0, 820.0):                                                         # 고무 턱 자리 눌림 점 Ø1.5 깊이 0.3 (뒤 솟음 0.3)
    _fp = _fp.cut(ycyl(1.5, -0.1, 0.3, 151.8, _z)).fuse(ycyl(1.5, 0.8, 1.1, 151.8, _z))
_fp = _fp.fuse(box(48.0, 95.0, 0.0, 0.8, 83.0, 107.0))   # 옛 마개 구멍을 메우고 눌러 다시 뚫음 (생산기술: 누른 뒤 뚫음)
_fp = _fp.fuse(_press(1.5, 43.5, 98.5, 78.5, 110.5, 0.8, 3.0)).cut(_press(1.5, 43.5, 98.5, 78.5, 110.5, 0.0, 3.0))
_fp = _fp.fuse(ycyl(15.6, 2.3, 3.6, 73, 95)).cut(ycyl(14.0, 1.4, 2.8, 73, 95))   # 나사 자리 컵 (1.3 더 누름)
_fp = _fp.fuse(ycyl(5.6, 3.6, 5.3, 73, 95))   # 탭 버링
# 12-28 인증 56절·디자인: 앞판 접지 나사 x60 z30 -> z50 (kick_flap 아래 끝 z34 뒤), 앞판을 Ø16 깊이 2.5 로 눌러 낮은 머리 M4 를 숨김 (머리 앞면 y+1.0, 한도 y+0.4 보다 뒤)
_fp = _fp.fuse(ycyl(5.0, 0.0, 0.8, 60, 30))   # 옛 접지 구멍 메움
_fp = _fp.fuse(ycyl(23.6, 0.8, 3.8, 60, 50)).cut(ycyl(22.0, -0.1, 3.0, 60, 50)).cut(ycyl(4.6, -1.0, 4.5, 60, 50))   # 18:3x 생산기술·인증 59절: Ø16 은 늘어남 36 % 로 갈라질 수 있어 Ø22 (약 11 %), 구멍은 헐겁게   # 12-28 인증 57절 정정: 깊이 3.0 (별 와셔 0.5 몫, 머리 앞면 y+0.5, 디자인 받음)
# 12-28 인증 57절·디자인: 원본 정격 라벨 (46 x 106, 바닥판에 붙임) 을 보는 창 50 x 110 (x450~500, z50~160), kick_flap 뒤
_fp = _fp.cut(box(450.0, 500.0, -1.0, 2.0, 50.0, 160.0))
for _d, _x in ((20.0, 60), (12.0, 86), (3.4, 73)):
    _fp = _fp.cut(ycyl(_d, -9.0, 9.0, _x, 95))
add("front_panel", _fp.clean(), SECC + " 0.8", "펀칭·전단·굽힘 + 분체도장 (12-28 D2 평평한 앞판: 앞면 y0, 좌우 R8 뒤 곧은 부분 y13, 위 끝 뒤로 10 mm, 경첩 오목 자리 깊이 5 (금형 R2·5°), 걸이 구멍 x12·588 z713·770, M4 x12·588 z100)", 22)
_D2P = [  # (이름, 재료, 공정, 단계, 종류)
    ("blank_cover", "ABS 흰색", MOLD, 22, "custom"), ("hinge_fixed", "형강 (550 MPa 급)", "절단·가공 + 도금", 22, "custom"),
    ("hinge_tap_1", "SPCC 3.0 + 탭 M5", PROG, 22, "custom"), ("hinge_tap_2", "SPCC 3.0 + 탭 M5 (왼쪽 경첩용 예비)", PROG, 22, "custom"),
    ("finger_guard", "PA66", MOLD, 22, "custom"), ("door_seal_soft", "실리콘 스펀지", "압출 + 접착 테이프", 22, "cots"),
    ("latch_plug", "PA66 흰색", MOLD, 22, "custom"), ("sensor_plug", "PA66 흰색", MOLD, 22, "custom"),
    ("flap_magnet_1", "페라이트 고무 자석", "-", 22, "cots"), ("flap_magnet_2", "페라이트 고무 자석", "-", 22, "cots"),
    ("kick_flap", "ABS 흰색", MOLD + " (실내 NTC 슬롯 4개 x530 z69~87)", 22, "custom"),
    ("control_skin", "PC 검은 유리풍 (뒤 인쇄)", MOLD, 22, "custom"), ("skin_tape", "아크릴 폼 테이프", "-", 22, "cots"),
    ("band_control_homelip", "PC 검은 유리풍 (뒤 인쇄, 왼쪽 끝 뒷면 파냄 살 1.6)", MOLD, 22, "custom"),
    ("home_lip", "SEBS 또는 후경화 실리콘 검정 1.2 + 아크릴 테이프 0.1 (앞 강판 쪽)", "따낸 띠", 22, "custom"),
    ("ui_carrier_fr", "PC V-0", MOLD, 22, "custom"), ("controller_pcb", "FR4 1.6", "표시부 (LCD·버튼·다이얼 엔코더, RL78 과 UART)", 22, "custom"),
    ("key_mat", "실리콘 키 매트", MOLD, 22, "custom"), ("knob_seat", "ABS", MOLD, 22, "custom"),
    ("knob", "ABS + 비전도 금속풍 도장 (QA R18)", MOLD, 22, "custom"),
    ("button_power", "PC", MOLD, 22, "custom"), ("button_start", "PC + 비전도 금속풍 도장", MOLD, 22, "custom"),
    ("button_opt_1", "PC", MOLD, 22, "custom"), ("button_opt_2", "PC", MOLD, 22, "custom"), ("button_opt_3", "PC", MOLD, 22, "custom"),
]
for _n, _mat, _pr, _st, _k in _D2P:
    add(_n, _d2({"hinge_fixed": "hinge_fixed_pins", "finger_guard": "finger_guard_ground", "blank_cover": "blank_cover_snap"}.get(_n, _n)), _mat, _pr, _st, kind=_k, nohole=_n not in ("hinge_fixed", "hinge_tap_1"), note="12-28 D2 (design/step_d2_hp10)")
# kick_flap 뒤 오목은 디자인이 거절 (12-28) -> 앞판 1.5 누름으로 대신, 덮개 살 2.5 유지   # 12-28 설계: 서비스 마개 머리 (y-1.6~0) 자리, 덮개 뒤 오목 1.2 (그 자리 살 1.3) -> 디자인 확인
PARTS["ui_carrier_fr"]["shape"] = PARTS["ui_carrier_fr"]["shape"].cut(ycyl(16, 3.0, 13.0, 400, 797))
_e = PARTS["ui_carrier_fr"]["shape"].intersect(box(581.5, 583.0, -10.0, 30.0, 700.0, 900.0))   # 12-28 인증 56절: 오른쪽 끝 x583 -> 584.5 (정전기 길)
PARTS["ui_carrier_fr"]["shape"] = PARTS["ui_carrier_fr"]["shape"].fuse(_e.translate(V(1.5, 0, 0))).clean()   # 12-28 전장: 부저 구멍 Ø16
# 12-28 18:3x 생산기술 (mfg/check/d2_1228 1~2절, fea3.py) + 디자인·서비스·인증: 떨어진 경첩판 네 조각 대신 강판 1.6 (355 급) 보강판 한 장 (좌우 같은 부품, 180° 돌림)
#   앞판 뒤 둘레에 붙여 닫힌 상자: 문 무게 처짐 약 0.4 (+ 경첩 0.23), 15 kg 뒤 0.01, 22.5 kg 뒤 0.31 (기준 0.9·0.2·0.9). 접착이 완전하다는 가정, 떼는 힘 안 봄
#   접착이 떨어져도: 경첩 M5 4개가 보강판에 탭 (나사 길 그대로), 혀 둘이 옆판 턱 뒤에 걸림 -> 문이 안 떨어짐
#   접착 둘레 중 x543~592 (겉에서 늘 보이는 면) 는 접착 두께 0.3 mm 이상 (도면 글, 비침 막음)
#   접지 (인증 60절): 클린칭 하나씩 경첩 오목 바닥 (경첩 쪽 (518, 468), 반대쪽 (82, 592); 튀어나온 쪽은 반드시 뒤로), 맨 금속, 접착 자리 밖. 경첩 금속~접지 0.1 Ω 이하
#   경첩 자리잡이 (서비스 안): hinge_fixed 뒤 돌기 둘 + 보강판·앞판 둥근 구멍 Ø4.2 (517, 448)·세로 긴 구멍 4.2 x 8 (517, 612), 반대쪽 (83, 612)·(83, 448). 돌기 Ø4.0 높이 2.2 는 디자인 hinge_fixed_pins.step
def _stiff():
    t = 1.6
    p = union(box(543.0, 568.0, 6.4, 8.0, 432.0, 628.0).cut(box(542.0, 562.0, 6.0, 9.0, 498.0, 562.0)),   # 뒤판 (가운데 z498~562 는 x562 까지 비움: 걸쇠·스위치)
              box(566.4, 568.0, 0.8, 8.0, 432.0, 628.0),                                               # 바깥 벽
              box(568.0, 592.0, 0.8, 0.8 + t, 432.0, 628.0),                                           # 발 (앞판과 옆판 턱 사이, 앞판 R8 감기 x592 앞에서 멈춤)
              box(543.0, 568.0, 0.8, 8.0, 432.0, 432.0 + t), box(543.0, 568.0, 0.8, 8.0, 628.0 - t, 628.0),   # 위아래 벽
              box(541.4, 543.0, 5.8, 8.0, 432.0, 498.0), box(541.4, 543.0, 5.8, 8.0, 562.0, 628.0),         # 안 벽 (경첩 오목 바닥으로)
              box(506.0, 543.0, 5.8, 5.8 + t, 432.0, 498.0), box(506.0, 543.0, 5.8, 5.8 + t, 562.0, 628.0))  # 오목 바닥 판 (경첩 M5 탭)
    for z0 in (432.0, 588.0):   # 혀 높이 40, 옆판 턱 (y2.6~3.4) 바로 뒤
        p = p.fuse(box(566.4, 592.0, 3.6, 3.6 + t, z0, z0 + 40.0))
    for x, z in ((523.0, 454.0), (523.0, 606.0), (528.0, 485.0), (528.0, 575.0)):
        p = p.cut(ycyl(4.2, 5.0, 9.0, x, z))
    p = p.cut(ycyl(4.2, 5.0, 9.0, 517.0, 448.0)).cut(box(514.9, 519.1, 5.0, 9.0, 608.0, 616.0)).cut(ycyl(4.2, 5.0, 9.0, 517.0, 608.0)).cut(ycyl(4.2, 5.0, 9.0, 517.0, 616.0))   # 19:0x 디자인: 경첩판 가장자리 x512.5 에서 2 mm 안으로
    p = p.cut(ycyl(18.0, 0.0, 9.0, 502.5, 464.0))   # 문 홀 / sensor_plug 자리 홈 (180° 돌리면 반대쪽 문 홀 (97.5, 596))
    return p.clean()
# 19:3x 부서 합의 (디자인·인증 64절·서비스·구매, 생산기술 hinge_box.step / boxcad.py): 접착 보강판 (_stiff, 기록 d2front_bond_1928.py) 대신 나사로 다는 닫힌 상자
#   hinge_tap_1 = 상자 (겉판 1.2, 355 급, x506~583 y5.9~16.6 z432~628, 가운데 z498~562 는 x562 까지 비움, 안에 3 mm 탭 판 둘 점용접 판마다 2점 이상), 경첩 M5 4개로만 닮 (앞판과 안 붙임)
#   포크 둘 (z432~492, 568~628): 앞 입술 y1.0~2.2 + 뒤 빗살 y3.6~4.8 이 옆판 턱 (y2.6~3.4) 을 앞뒤로 묾. 생산기술 해석은 뒤 혀 60 이 다 물린 가정 -> 빗살 27/60 로 다시 볼 것
#   hinge_tap_2 = 반대쪽 혀 조각 (1.2, 포크 둘 + M5 둘, 용접 너트), 앞판 왼 끝 들뜸 (50 N 에 26 mm) 막음. 상자·조각 모두 떼어 180° 돌려 옮김 (좌우 공통, 앞판 양쪽에 같은 나사 자리)
#   접지 (인증 64절): 경첩 팔 -> 안쪽 두 나사 -> 3 mm 탭 판 -> 점용접 -> 상자 -> 나사 둘레 Ø14 맨 금속 (앞판 뒤 오목 바닥, 좌우 모두 가림, 도금 5 µm 이상) -> 앞판 -> 바닥판. 클린칭 없음. 풀림 방지 = 톱니 머리 또는 스프링 와셔 (액체 고정제 금지)
#   남은 것: 경첩 M5 를 다 풀면 상자가 빗살 뒤에서 미끄러져 내려감 -> 상자에 앞판을 잠깐 무는 걸림 하나 (서비스), 문 0.4 올림은 앞판 구멍 (방법 생산기술 대기)
def _fork(z0, z1):
    f = union(box(582.0, 583.0, 1.5, 7.7, z0, z1), box(582.0, 592.0, 1.5, 2.7, z0, z1))   # 19:4x 생산기술: 0.5 뒤로 (앞판 흰 면 뒤와 0.7 + 부직포 테이프 0.3 안팎)
    for _k in range(3):
        f = f.fuse(box(582.0, 592.0, 5.3, 7.7, z0 + 20.0 * _k, z0 + 20.0 * _k + 9.0))   # 21:1x 생산기술: 빗살 2.4 (1.2 를 접어 겹침), 덧판 뒤 0.2
    return f
def _hbox():
    T = 1.2
    o = box(506.0, 583.0, 5.9, 16.6, 432.0, 628.0).cut(box(490.0, 562.0, 0.0, 40.0, 498.0, 562.0))
    i = box(506.0 + T, 583.0 - T, 5.9 + T, 16.6 - T, 432.0 + T, 628.0 - T).cut(box(490.0, 562.0 + T, 0.0, 40.0, 498.0 - T, 562.0 + T))
    b = o.cut(i).fuse(box(506.0 + T, 541.0, 5.9 + T, 5.9 + T + 3.0, 432.0 + T, 498.0 - T), box(506.0 + T, 541.0, 5.9 + T, 5.9 + T + 3.0, 562.0 + T, 628.0 - T))
    for x, z in ((523.0, 606.0), (523.0, 454.0), (528.0, 575.0), (528.0, 485.0)):
        b = b.cut(ycyl(4.2, 0.0, 40.0, x, z))
    b = b.fuse(_fork(432.0, 492.0)).fuse(_fork(568.0, 628.0))
    b = b.cut(ycyl(18.0, 0.0, 20.0, 502.5, 464.0))   # sensor_plug 자리 (돌리면 문 홀)
    b = b.cut(ycyl(5.2, 0.0, 20.0, 517.0, 448.0)).cut(ycyl(5.2, 0.0, 20.0, 517.14, 612.0))   # 경첩 자리잡이 핀 Ø4 받는 넉넉한 구멍 (Ø5.0 이상)
    # 19:4x 생산기술 정정: 걸이 둘 (앞 끝 y4.2, 막이 귀 y3.0~4.0). z617 홈 (612~622) 에서는 걸이가 홈 바닥에 얹힘 = 상자 무게를 받음, z443 홈 (438~448) 에서는 홈 위쪽. 180° 돌리면 둘이 자리를 바꿔 다시 위쪽 것이 얹힘
    b = b.fuse(box(507.0, 511.0, 4.2, 5.9, 612.0, 615.0)).fuse(box(507.0, 511.0, 4.2, 5.9, 445.0, 448.0))   # 19:5x 합의: 걸이 앞 끝 y4.2 (막이 귀 y3.0~4.0)
    return b.clean()
def _tongue():   # 반대쪽 혀 조각 (오른쪽 자리로 만들고 돌림): 판 1.2 + 포크 둘, M5 둘 (523, 454)·(523, 606) 용접 너트
    p = box(515.0, 583.0, 5.9, 7.1, 432.0, 628.0).cut(box(500.0, 562.0, 0.0, 20.0, 470.0, 590.0))
    p = p.fuse(box(582.0, 583.0, 5.9, 7.2, 432.0, 628.0).cut(box(581.0, 584.0, 0.0, 20.0, 492.0, 568.0)))
    p = p.fuse(_fork(432.0, 492.0)).fuse(_fork(568.0, 628.0))
    for z in (454.0, 606.0):
        p = p.fuse(ycyl(8.0, 7.1, 10.1, 523.0, z)).cut(ycyl(4.2, 0.0, 20.0, 523.0, z))   # 용접 너트 M5
    p = p.cut(ycyl(18.0, 0.0, 20.0, 502.5, 464.0))
    return p.clean()
PARTS["hinge_tap_1"]["shape"] = _hbox()
_sc = cq.importers.importStep(os.path.join(os.path.dirname(_D2), "..", "mfg", "check", "d2_1228", "side_clip.step")).val()   # 19:4x 생산기술 혀 조각 (x8~86, M5x8 둥근 납작 머리 둘)
_keep = None
for _t in _TEETH(True):   # 옆판 턱 뒤 (x7.5~16.5) 는 빗살만 남김
    _q = box(7.5, 16.5, 3.9, 7.5, _t, _t + 9.0); _keep = _q if _keep is None else _keep.fuse(_q)
_sc = _sc.cut(box(7.5, 16.5, 3.9, 7.8, 400.0, 660.0))
for _t in _TEETH(True):   # 21:1x: 빗살 2.4 를 덧판 뒤 y5.3~7.7 로
    _sc = _sc.fuse(box(7.5, 18.0, 5.3, 7.7, _t, _t + 9.0))
PARTS["hinge_tap_2"]["shape"] = _sc.clean()   # (옛 _tongue() 는 안 씀)
PARTS["hinge_tap_1"]["note"] = "12-28 19:3x 경첩 상자 SECC 1.2 355 급 + 안 탭 판 3 mm 둘 (점용접), 경첩 M5 4개로만 닮, 포크 둘 (앞 입술 + 뒤 빗살 3) 이 옆판 턱을 묾. 문 방향 바꿀 때 떼어 180° 돌려 반대쪽에. 나사 둘레 Ø14 맨 금속 (접지)"
PARTS["hinge_tap_2"]["note"] = "12-28 19:3x 반대쪽 혀 조각 SECC 1.2 + 용접 너트 M5 둘, 포크 둘. 앞판 왼 끝 들뜸 막음. 문 방향 바꿀 때 상자와 자리 바꿈 (180° 돌린 같은 부품)"
for _x, _z in ((77.0, 454.0), (77.0, 606.0)):
    joint(f"scr_tng_{int(_x)}_{int(_z)}", "M5x8 T25 낮은 머리 + 톱니 머리 (12-28 19:3x: 반대쪽 혀 조각, blank_cover 뒤 y5 오목 안)", (_x, 5.0, _z), (0, 1, 0), 5, 8.0, 22,
          thread_into="hinge_tap_2", clamps=["front_panel"], pilot=4.2)
    _J[-1]["head"] = (9.5, 1.5); _J[-1]["spec"] = "M5x8 T25 둥근 납작 머리 + 톱니 머리 (12-28 19:4x: 반대쪽 혀 조각 side_clip, blank_cover 뒤 y5 오목 안)"
    PARTS["blank_cover"]["shape"] = PARTS["blank_cover"]["shape"].cut(ycyl(10.5, 1.8, 5.1, _x, _z))   # 나사 머리 자리 Ø10.5 깊이 3.2 (디자인 다음 판에 들어올 자리, 그 전까지 설계가 팜)
for _x in (12.0, 588.0):   # 옛 앞판 걸이 구멍 (x12·588, z713·770) 메움
    for _z in (713.0, 770.0):
        PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].fuse(box(_x - 2.0, _x + 2.0, 0.0, 0.8, _z - 7.5, _z + 7.5))
for _x, _z in ((517.0, 448.0), (82.86, 612.0)):   # 경첩 자리잡이 둥근 구멍 (양쪽; 왼쪽은 위가 둥근 구멍이라 0.14 바깥)
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(ycyl(4.2, -1.0, 7.0, _x, _z))
for _x in (509.0, 91.0):   # 상자 걸이 홈 네 곳 4.4 x 10 (빈 쪽 둘은 blank_cover 다리 자리, 경첩 쪽 둘은 막이 귀가 가림)
    for _z in (443.0, 617.0):
        PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(_x - 2.2, _x + 2.2, 4.0, 6.5, _z - 5.0, _z + 5.0))
# 앞판 도면 글 (생산기술 19:5x): 홈 네 곳과 자리잡이 구멍은 오목을 누른 뒤 한 번에 뚫음, 서로 ±0.1 (자리잡이 구멍 둘 사이 ±0.05)
# 앞판 뒷면 도장 가림 (인증 64절·생산기술): 안쪽·바깥 경첩 나사를 함께 덮는 14 x 46 긴 자리 네 곳 + 앞면 나사 둘레 Ø14 (도면 글, CAD 모양 없음)
for _x, _z in ((517.14, 612.0), (83.0, 448.0)):   # 세로 긴 구멍 (19:4x 생산기술: 위 구멍을 0.14 바깥 = 문 끝 약 +0.4 올림, 좌우 모두 위 구멍이 바깥, 두 구멍 한 번에 ±0.05)
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(_x - 2.1, _x + 2.1, -1.0, 7.0, _z - 4.0, _z + 4.0)).cut(ycyl(4.2, -1.0, 7.0, _x, _z - 4.0)).cut(ycyl(4.2, -1.0, 7.0, _x, _z + 4.0))
# 12-28 인증 57절·디자인: 사본 라벨 (상표·모델명·일련번호·QR·제조국) = 앞판 문 둘레 띠 위쪽 활 모양, 문 중심 (300, 530), r209~232, 위 가운데 ±45°
_arc = [(300.0 + r * math.sin(math.radians(t)), 530.0 + r * math.cos(math.radians(t))) for r, ts in ((232.0, range(-45, 46, 3)), (209.0, range(45, -46, -3))) for t in ts]
add("label_copy", xz_prism(_arc, -0.2, 0.0), "PET 라벨 0.2 (UL 969)", "사본 라벨 (상표·모델명·일련번호·QR·제조국), 문을 열면 보이고 닫으면 안 보임. 시장별 2장 (design/labels_rating/copy_arc*.pdf)", 22, nohole=True)
PARTS["latch_plug"]["shape"] = PARTS["latch_plug"]["shape"].translate(V(0, 0.1, 0))   # hinge_fixed 와 면 겹침 0.0 -> 0.1 틈
step(24.5, "서랍 앞 띠 (물통 앞판에 붙음)", (0, 1, 0), 100)
add("band_drawer", _d2("band_drawer_back05"), "PC 검은 유리풍 (뒤 인쇄) + 오른쪽 옆면 주황 줄", MOLD + " (12-28 디자인: 0.5 mm 뒤 판)", 24.5, nohole=True)
_D2D = [("door_ring", "PC/ABS + 비전도 금속풍 도장", MOLD), ("door_trim", "PC/ABS 흰색", MOLD), ("door_lens", "강화유리 3.2 (평면, 사용자 결정 12-27)", "강화"),
        ("glass_foam", "실리콘 스펀지 3.0", "-"), ("glass_pads", "실리콘 스펀지 3.2 x6", "-"), ("glass_tape", "완충 띠", "-"),
        ("door_bowl", "PC 투명 (UL 2158 봉쇄 판정은 QA)", MOLD), ("door_gasket", "실리콘", "압출 벌브 링"), ("door_magnet", "NdFeB Ø10x5 인서트", "-"),
        ("latch_hook", "PA66 GF", MOLD), ("hinge_door", "강판 3.0 420급 (끝을 말아 눈)", PROG), ("hinge_barrel_1", "PA66 흰색", MOLD), ("hinge_barrel_2", "PA66 흰색", MOLD),
        ("hinge_bush_1", "소결 부시 Ø12x1.5 턱", "-"), ("hinge_bush_2", "소결 부시 Ø12x1.5 턱", "-"), ("pin_plug_1", "PA66", MOLD), ("pin_plug_2", "PA66", MOLD)]
for _n, _mat, _pr in _D2D:
    add(_n, _d2(_n), _mat, _pr, 26, kind="cots" if _pr == "-" else "custom", nohole=True, note="12-28 D2 (design/step_d2_hp10)")
add("hinge_pin", _d2("hinge_pin"), "STS304 Ø6", "헤딩 핀", 27, kind="cots", nohole=True)
_tp = _d2("top_panel")
add("top_panel", _tp, SECC + " 0.8", "프레스 + 분체도장 (12-28 D2: 앞 턱 z842.2 까지, 앞 R4, 세로 R8)", 29)
HX, HY = 525.0, -22.0   # 12-28 D2 경첩 축 (hinge_pin 가운데)
PARTS["top_panel"]["shape"] = PARTS["top_panel"]["shape"].cut(box(18.5, 146.5, -1.0, 1.6, 815.0, 846.5))   # 12-27 디자인 노치 (물통 서랍 통로) 를 D2 윗판에도
for _s in STEPS:
    if _s["no"] == 22: _s["title"] = "앞판 묶음 (D2: 평평한 앞판·경첩 고정 팔 M5 4개·조작부 띠·고무 턱·걸쇠·스위치)"
    if _s["no"] == 26: _s["title"] = "문 묶음 (D2: 문 테·평면 강화유리·안쪽 볼·가스켓·경첩 문 쪽 판). 공급사 완성품 납품"
    if _s["no"] == 27: _s["title"] = "경첩 핀 (위나 아래로) + 마개"

# ---- 8. 12-28 19:2x 수리성 (서비스·인증 63절·마케팅: 주 기판 9단계 이하): 윗판을 제품을 끌어내지 않고 뗌
#   옛 뒤 나사 2개 (scr_stf_top_247·353, 접지 겸함) 를 지우고 뒤 플랜지 걸이 2개 (윗판 뒤 플랜지에서 뒤로 굽힌 혀 + 끝을 아래로, 보강 채널 구멍에 끼움)
#   -> 떼기 (20:4x 디자인): 잠금 나사 풀기 -> 앞을 10 mm 들기 (조작부 유리 띠 z849 를 넘김, 오른쪽 클립 빠짐) -> 앞으로 5 mm (걸이가 채널 구멍에서 빠짐) -> 위로 들기. 걸이는 접지로 안 셈 (인증)
#   잠금·접지 나사 1개: 물통을 뺀 자리 위 앞 왼쪽 (y30, z843.5) 에서 옆으로 (-x) 조이는 M4x8 T20 + 톱니 와셔 (맨 금속 마스킹, 녹에 강한 나사, 풀림 방지)
#   윗판 앞 왼쪽 아래로 굽힌 혀 (x16.8~17.6) 를 옆판 L 에 스폿용접한 받침 top_lock_bracket (SECC 1.2, 용접 너트 M4 나사산 3 이상) 에 조임
#   나사를 빠뜨리면 물통을 뺐을 때 빈 구멍이 바로 보임. 물통을 뺀 고객이 손으로 밀어도 T20 없이는 안 빠짐. 쌓기 키트는 옆판·바닥에 (윗판 아님)
_J[:] = [j for j in _J if not j["name"].startswith(("scr_stf_top_", "scr_top_L_", "scr_top_R_")) and j["name"] != "scr_fp_base_540"]   # 20:4x 서비스: 윗판 옆 걸림 탭 6개와 앞판 x540 탭을 없앰 (주 기판 8단계)
# 20:5x 서비스·인증 70절: 잠금 나사를 앞에서 곧게 (+y) 조임. 물통을 빼면 드러나는 앞판·옆판 앞 모서리 구멍 Ø8 (x10, z828, 물통 띠가 가림) 으로 보통 T20 드라이버가 들어가고 손잡이는 제품 밖
PARTS["side_panel_L"]["shape"] = PARTS["side_panel_L"]["shape"].cut(box(1.0, 17.0, 14.5, 22.0, 848.0, 849.5)).cut(ycyl(7.0, 2.5, 5.0, 10.8, 828.0))   # 21:4x 디자인·서비스·생산기술: Ø7 중심 x10.8 (모서리 굽힌 뒤 뚫음)   # 혀가 지나는 위 턱 따냄 + 공구 구멍
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(ycyl(7.0, -1.0, 2.0, 10.8, 828.0))   # 21:4x Ø7 x10.8 (x7.3~14.3), 날 안쪽·가장자리 R0 눌러 도장   # 공구 구멍 (물통 띠 band_drawer 뒤라 안 보임)
_tp = PARTS["top_panel"]["shape"]
for _x in (247.0, 353.0):
    _tp = _tp.fuse(union(box(_x - 0.8, _x + 6.2, 645.7, 650.4, 833.0, 833.8), box(_x - 0.8, _x + 6.2, 649.6, 650.4, 830.0, 833.8)))   # 21:3x 생산기술: 폭 7 (x246.2~253.2, 351.2~358.2)   # 걸이 (0.8, 뒤로 + 아래로 3.8)
_tg = cq.importers.importStep(os.path.join(os.path.dirname(_D2), "..", "mfg", "check", "d2_1228", "top_lock_tongue.step")).val()   # 21:4x 생산기술: 트인 홈 혀 (x6.8~16.2, 축 x10.8 z828, 오른쪽 위 턱 1.0)
_tp = _tp.fuse(_tg).fuse(box(6.8, 16.2, 19.6, 20.4, 845.0, 849.2))   # 혀 뿌리 (윗판 겉판까지)
# 20:4x 디자인: 뒤 턱 양 끝 17 mm 잘라냄 (옆판 뒤 턱에 걸림), 뒤 턱을 0.5 앞으로 (보강 채널과 틈 0 -> 0.5)
_tp = _tp.cut(box(-1.0, 21.5, 640.0, 648.0, 829.0, 849.2)).cut(box(578.5, 601.0, 640.0, 648.0, 829.0, 849.2))   # 12-31: 겉판 밑까지 (앞으로 4 당길 때 옆판 뒤 턱 y641~645 에 걸리던 것). 남는 구멍 약 6 x 19 는 HF-1 폼 조각 둘 자리 (인증 73절, 모양 미정)   # 21:5x 생산기술: x21.5 / 578.5 까지 (왼쪽 4.6 밀기)
_tp = _tp.cut(box(21.5, 578.5, 646.5, 647.1, 829.9, 838.7)).fuse(box(21.5, 578.5, 645.7, 646.2, 830.0, 838.6))
#   (21:5x: 오른쪽 아래 혀 + 클립은 버림 -> 왼쪽으로 4.6 밀어 푸는 걸이 top_slide_hook)   # 앞 왼쪽 혀 + 나사 구멍 (네모 3.6, 헐겁게)
PARTS["top_panel"]["shape"] = _tp.clean()
PARTS["top_panel"]["note"] = PARTS["top_panel"].get("note", "") + " | 12-28 수리성: 뒤 나사 2개 -> 뒤 플랜지 걸이 2개 (x247·353), 앞 왼쪽 아래 혀 (x16.8~17.6, y22~38, z838~849.2) 를 물통 자리에서 T20 1개로 잠금·접지"
_st = PARTS["rear_panel_stiffener"]["shape"].cut(box(241.0, 253.8, 646.0, 649.0, 829.5, 836.5)).cut(box(346.0, 358.8, 646.0, 649.0, 829.5, 836.5))   # 21:3x 생산기술: 왼쪽 4.6 밀기 자리 (채널 폭 그대로)   # 걸이 구멍 12 x 7
PARTS["rear_panel_stiffener"]["shape"] = _st.clean()
add("top_lock_bracket", union(box(0.8, 2.0, 21.0, 40.0, 816.0, 838.0), box(0.8, 16.8, 21.0, 22.2, 816.0, 838.0),
                              box(10.0, 16.8, 22.2, 22.9, 834.2, 835.0), box(10.0, 16.8, 22.2, 22.9, 821.0, 821.8))
                         .cut(ycyl(4.6, 20.0, 23.0, 10.8, 828.0)).cut(box(10.8, 17.0, 20.0, 23.0, 825.7, 830.3)),
    SECC + " 1.2", "레이저 + 굽힘, 옆판 L 안쪽에 스폿용접 (옆판 묶음). 오른쪽으로 트인 홈 높이 4.6 + 클립 너트 돌림 막는 낮은 턱 둘", 29, nohole=True,
    note="12-28 21:4x: 윗판 잠금·접지 받침 (앞면 y21.0, 축 x10.8 z828 +y), 용접 너트 없앰 -> U자 클립 너트. 옆판 L 과 맨 금속 스폿 -> 접지. 도면 글: 받침 앞면·윗판 혀 뒷면 Ø14 도장 가림 (맨 금속), 접지 0.1 Ω 이하")
add("top_lock_clipnut", union(box(10.8, 16.8, 20.5, 21.0, 822.0, 834.0), box(10.8, 16.8, 22.2, 22.7, 822.0, 834.0), box(16.8, 17.3, 20.5, 22.7, 822.0, 834.0),
                              ycyl(7.0, 22.7, 25.2, 10.8, 828.0), box(6.0, 10.8, 20.5, 21.0, 824.0, 832.0), box(6.0, 10.8, 22.2, 22.7, 824.0, 832.0))
                         .cut(ycyl(4.4, 20.0, 22.3, 10.8, 828.0)).cut(ycyl(3.4, 22.0, 26.0, 10.8, 828.0)),
    "스프링강 0.5 기계식 아연 도금", "프레스 + 원통 나사산 M4 (3산 이상)", 29, kind="cots", nohole=True,
    note="12-28 21:5x 생산기술 (clipnut.py): 받침 오른쪽 가장자리에 끼우는 M4 U자 클립 너트. 끝을 누른 M4x12 와 한 벌로 옆판 공급사가 3바퀴 푼 채 달아 옴, 바꿀 때는 윗판을 떼고 벌째 오른쪽으로 뺌. 접지 길 판정은 인증 대기")
# 21:5x 생산기술·서비스 (mfg/check/d2_1228/top_slide_hook.step, 21:3x 정정: 앞 잠금 나사 x10 z828 +y 그대로, 토크 1.5 N·m): 오른쪽 앞 = 왼쪽으로 4.6 밀어 푸는 강판 걸이. 앞 잠금 나사가 혀 구멍으로 윗판의 x 를 잡아 걸이가 풀리지 않음
#   떼기: 물통 -> T20 (앞판 구멍, +y) -> 윗판 왼쪽으로 4.6 -> 앞을 약 1도 들며 앞으로 4 -> 12도 들어 앞·위로. 조립은 거꾸로 (윗판 옆면이 옆판과 같은 면이고 나사 구멍이 맞으면 걸림 확인)
_hk = [q for q in cq.importers.importStep(os.path.join(os.path.dirname(_D2), "..", "mfg", "check", "d2_1228", "top_slide_hook.step")).val().Solids() if q.BoundingBox().xmin > 500.0][0]
add("top_slide_hook", _hk.cut(PARTS["top_panel"]["shape"]), SECC + " 1.2", "레이저 + 굽힘, 윗판 앞 턱 안쪽 x523~583 에 점용접 (띠가 가림, 윗면 점용접 금지)", 29, nohole=True,
    note="12-31 생산기술 접촉 해석 합격판 (top_slide_hook.step): 끝 y14~44, 윗면 z848, 덧판 없음, 안쪽 레이저 12 mm 네 줄 (x525~537·540.5~552.5·556~568·570.5~582.5, 가운데 z844.1, 녹 막이), 다리 z842.6~845.6, 굽힘 바깥 R2, 재료 항복 260 MPa 이상. 50 N 에 1.1 mm 들림, 뺀 뒤 0.05 이하. 위에 부직포 0.5")
for _i, _q in enumerate(cq.importers.importStep(os.path.join(_D2, "top_corner_foam.step")).val().Solids()):   # 12-31 디자인·인증 73절: 뒤 구멍 6 x 19 막는 HF-1 폼 (윗판 뒤 플랜지 안쪽에 붙임, 옆판 턱에 0.3 눌림)
    add(f"top_corner_foam_{'LR'[_i]}", _q, "UL 94 HF-1 폼 + 점착 테이프", "타발", 29, nohole=True, kind="cots",
        note="12-31 디자인 top_corner_foam.step: 15.5 x 6 x 19.7, 좌우 같은 조각. 옆판에는 붙이지 않음 (윗판과 함께 떨어짐)")
    PARTS[f"top_corner_foam_{'LR'[_i]}"]["check_shape"] = _q.cut(box(-1.0, 15.8, 600.0, 700.0, 800.0, 860.0)).cut(box(584.2, 601.0, 600.0, 700.0, 800.0, 860.0))   # 눌리는 0.3 은 검사에서 뺌
add("top_hook_felt", box(583.2, 588.2, 14.5, 18.5, 848.0, 848.4), "PET 부직포 0.5 (눌려 0.4) 점착", "타발", 29, nohole=True, kind="cots",
    note="12-28 21:5x: 걸이와 옆판 턱 사이 떨림 막음")
PARTS["side_panel_R"]["shape"] = PARTS["side_panel_R"]["shape"].cut(box(584.0, 599.0, 3.0, 9.1, 841.8, 849.5))
# 12-31 디자인·인증 79절·생산기술: 왼 옆판 위 턱을 x9~15.8, y626~645.3 따냄 (윗판을 들 때 왼쪽 폼이 턱 밑에서 말리던 것) + 뒤 턱 x9~15.8 을 z847.4 -> 848.6 (윗판 밑면과 틈 0.73 ±0.2, 도면 "공차 포함 1.0 이하", 시제품에서 한 번 잼). 미끄럼 테이프는 왼쪽 뒤 x0~8 만
PARTS["side_panel_L"]["shape"] = PARTS["side_panel_L"]["shape"].cut(box(9.0, 15.8, 626.0, 645.3, 848.3, 849.5)).fuse(box(9.0, 15.8, 645.4, 646.2, 847.3, 848.6)).clean()
#   옆판 윗면 앞뒤 네 곳 (x2~14, 586~598 의 y30~60·600~630) 에 PTFE 미끄럼 테이프 0.13 (밀 때 도장 긁힘 막음, 부피는 CAD 에서 뺌)   # 앞 턱 위 끝 z841.8 (걸이가 지나감)
joint("scr_top_lock", "M4x12 T20 + 톱니 와셔 Ø9, 끝 나사산 눌러 안 빠짐 (12-28 21:5x: 윗판 잠금·접지 1개, 앞에서 곧게 +y, 물통을 빼면 앞판 구멍 Ø7 로 축 Ø5 이하 T20, 3바퀴만 풀고 윗판을 왼쪽으로 밀어 뺌, 1.5 N·m)", (10.8, 19.6, 828.0), (0, 1, 0), 4, 12, 29,
      thread_into="top_lock_clipnut", clamps=["top_panel", "top_lock_bracket"])
_J[-1]["head"] = (7.0, 4.0)   # 12-31 생산기술·서비스: 높은 원통 머리 T20 + 톱니 와셔 Ø9 ("머리 + 와셔 2.3 이하" 조건은 지움, 물통과 축이 나란해 무관)

# ---- 9. 12-31 서비스·생산기술·인증 96절·디자인 (design/step_d2_hp10/side_port_*.step, side_port.py): 오른 옆판 드럼 틈 확인 구멍
#   흡입관 앞 굽힘 x436~442 y143 이 드럼과 가장 좁은 곳 (7.9 mm, 가운데 (436, 143, 291)). 구멍 Ø10 버링 (도장 전), 가운데 (y147, z383), 30도 기운 6 mm 막대가 옆판 말고는 안 닿음.
#   옆판을 26 x 46 깊이 3.0 (옆면 45도) 눌러 들인 자리에 강판 덮개 0.8 (세로 캡슐 18.6 x 38.6, 위 혀 하나) + M4 T20 나사산 만드는 나사 1.0 N·m (z363). 폭 600 안.
#   접지: 덮개 뒷면과 눌림 바닥 나사 둘레 Ø10 만 도장 가림. 공장 전수: 6 mm 막대 + 덮개 확인
_sp = cq.importers.importStep(os.path.join(_D2, "side_port_panel_patch.step")).val()
PARTS["side_panel_R"]["shape"] = PARTS["side_panel_R"]["shape"].cut(box(594.0, 600.2, 112.0, 182.0, 328.0, 418.0)).fuse(_sp).clean()
add("gap_check_cover", cq.importers.importStep(os.path.join(_D2, "side_port_cover.step")).val(), SECC + " 0.8 흰 분체 도장 (뒷면 맨 금속)", "프레스", 13, nohole=True,
    note="12-31 디자인 side_port_cover.step: 드럼 틈 확인 구멍 덮개 4 g, 위 혀 하나 + 아래 나사 하나. 플라스틱·고무 금지 (인증 96절)")
# 12-31 생산기술·인증 99·101절: 버링 안은 거둠 -> 옆판 안쪽 M4 용접 너트 (돌기 용접, 도장 전), 구멍 Ø4.5, 보통 나사산 M4 낮은 머리 (Ø10 x2.0 이하, T20, 머리 밑 이, 옆면 나사와 같은 품번) 1.5 N·m
#   나사 끝은 너트 밖으로 3 mm 를 넘지 않음 (M4x6: 머리면 x597.8 -> 끝 x591.8, 너트 x590.7~594.2 안). 구멍 60 mm 안에 전선 두지 않음 (배선 그림에 적을 것)
add("gap_cover_weldnut", xcyl(10.0, 590.7, 594.2, 147.0, 363.0).cut(xcyl(3.4, 590.0, 595.0, 147.0, 363.0)), "강 용접 너트 M4 (돌기 3, 아연)", "돌기 용접 (옆판 R 묶음, 도장 전)", 13, kind="cots", nohole=True,
    note="12-31: 확인 구멍 덮개 나사 받이, 대각 약 10, 높이 3.5")
PARTS["side_panel_R"]["shape"] = PARTS["side_panel_R"]["shape"].cut(xcyl(4.5, 593.0, 598.5, 147.0, 363.0))
joint("scr_gap_cover", "M4x6 T20 낮은 둥근 머리 Ø10 x2.0 + 머리 밑 이, 1.5 N·m (12-31: 오른 옆판 확인 구멍 덮개, 옆면 나사와 같은 품번, 안쪽 용접 너트)", (597.8, 147.0, 363.0), (-1, 0, 0), 4, 6, 13,
      thread_into="gap_cover_weldnut", clamps=["gap_check_cover", "side_panel_R"])
_J[-1]["head"] = (10.0, 2.0)
# ---- 10. 12-31 디자인 필터 번호 (생산기술·성능 판정 남음): 바닥 필터 앞면 손잡이 오목 104 x 36 깊이 18 + "2" (키 16), 보풀 필터 손잡이 윗면 19도 + "1" (키 7.5)
PARTS["plinth_filter_cassette"]["shape"] = cq.importers.importStep(os.path.join(_D2, "plinth_filter_cassette_mark2.step")).val()
PARTS["plinth_filter_cassette"]["note"] = PARTS["plinth_filter_cassette"].get("note", "") + " | 12-31 디자인 mark2: 앞면 가운데 104 x 36 깊이 18 손잡이 오목 (폭 40 손잡이) + 볼록 '2' 키 16 (바람길 안으로 약 20)"
PARTS["lint_filter"]["shape"] = cq.importers.importStep(os.path.join(_D2, "lint_filter_mark1.step")).val()
PARTS["lint_filter"]["note"] = PARTS["lint_filter"].get("note", "") + " | 12-31 디자인 mark1: 손잡이 윗면 앞으로 19도 + 볼록 '1' 키 7.5"
for _n in ("plinth_filter_cassette", "lint_filter"):
    PARTS[_n].pop("check_shape", None)
# ---- 11. 12-31 디자인 (01-01 판): 필터 2 를 빠뜨리면 발판 덮개가 안 붙게 = 덮개 자석 두 개를 x54·534 -> x200·400, 필터 2 앞면 STS430 원판 둘에 붙음
PARTS["kick_flap"]["shape"] = cq.importers.importStep(os.path.join(_D2, "kick_flap_interlock.step")).val()
for _i, _q in enumerate(cq.importers.importStep(os.path.join(_D2, "filter2_strikes.step")).val().Solids()):
    add(f"filter2_strike_{_i + 1}", _q, "STS430 Ø11.9 x 0.8", "타발, 필터 2 앞면에 눌러 끼움 또는 초음파 코킹 (양면 테이프 안 씀)", 25, kind="cots", nohole=True,
        note="12-31 디자인 filter2_strikes.step: 덮개 자석이 붙는 자리. 서비스 조건: 자석 두 개 힘 합 <= 필터 뽑는 힘 최소의 절반")
for _k, _x in ((1, 200.0), (2, 400.0)):
    _m = PARTS[f"flap_magnet_{_k}"]["shape"]; _b = _m.BoundingBox()
    PARTS[f"flap_magnet_{_k}"]["shape"] = _m.translate(V(_x - (_b.xmin + _b.xmax) / 2, 0, 228.0 - (_b.zmin + _b.zmax) / 2))

# ---- 12. 12-31 인증 103·111·140절, 생산기술, 디자인 01-01 고침 (design/step_d2_hp10/evap_guard.step, evap_guard_bosses.step): 필터 2 뒤 증발기 앞 막이 (기사만 뗌)
#   세로 살 1.6, 틈 4.5 (+0.3/-0.2) 41개, 가로 살 1.2 x 4 여섯, 열린 넓이 67.7 % (핀 면 기준), 뒤 핀까지 4.5 (50 N 휜 뒤 1.8). 재료 난연 PP-GF (60 °C 휨 탄성 4,500 MPa 이상, 모듈 하우징 이상 난연)
#   고정 M4x8 T20 넷 + DIN 562 네모 너트 (둘 다 스테인리스), 너트 주머니는 막힌 끝 + 0.5 턱 (풀어도 안 떨어짐). 토크 0.5 ±0.1 N·m (생산기술: 너트 닿는 넓이 33 mm²; 0.8 이면 너트 밑 SUS 받침판 10x10) - 인증 확인 대기
add("evap_guard", cq.importers.importStep(os.path.join(_D2, "evap_guard.step")).val(), "난연 PP-GF (60 °C 휨 탄성 4,500 MPa 이상, 모듈 하우징 이상 난연)", MOLD, 4.6, nohole=True,
    note="디자인 01-01 evap_guard.step: 증발기 앞 5 mm 막이, 기사가 T20 넷으로 뗌 (필터 구멍으로 그대로 빠짐), 고객은 솔 청소만")
for _q in cq.importers.importStep(os.path.join(_D2, "evap_guard_bosses.step")).val().Solids():
    _n = "hp_module_lower" if _q.BoundingBox().zmin < 150.0 else "hp_module_upper"
    PARTS[_n]["shape"] = PARTS[_n]["shape"].fuse(_q)
    PARTS["evap_top_foam"]["shape"] = PARTS["evap_top_foam"]["shape"].cut(_q.BoundingBox() and box(_q.BoundingBox().xmin, _q.BoundingBox().xmax, _q.BoundingBox().ymin, _q.BoundingBox().ymax, _q.BoundingBox().zmin, _q.BoundingBox().zmax))
for _x in (203.0, 401.0):
    for _z, _n in ((64.75, "hp_module_lower"), (229.65, "hp_module_upper")):
        add(f"evg_nut_{int(_x)}_{int(_z)}", box(_x - 3.5, _x + 3.5, 148.0, 150.4, _z - 3.5, _z + 3.5).cut(ycyl(3.4, 147, 151, _x, _z)), "SUS304 DIN 562 M4 네모 너트", "모듈 하우징 주머니에 옆에서 넣음", 4, kind="cots", nohole=True)
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(box(_x - 3.6, _x + 3.6, 147.9, 150.5, _z - 3.6, _z + 3.6))
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(ycyl(4.4, 144.0, 153.0, _x, _z))
        joint(f"scr_evg_{int(_x)}_{int(_z)}", "M4x8 T20 SUS (12-31: 증발기 앞 막이, 0.5 ±0.1 N·m, 인증 확인 대기)", (_x, 142.75, _z), (0, 1, 0), 4, 8, 4.6, thread_into=f"evg_nut_{int(_x)}_{int(_z)}", clamps=["evap_guard"])
# 디자인 필터 2 3차 (filter2_v3.py, 21:07 판): 둘레 혀 실 두 줄 (앞 y19.5~25.5, 뒤 y126~132) 이 하우징 테 (filter2_housing_ribs) 에 닿음 -> 옛 평판 실 plinth_cassette_seal 은 버림
PARTS["plinth_sponge"]["shape"] = cq.importers.importStep(os.path.join(_D2, "filter2_sponge.step")).val()
PARTS.pop("plinth_cassette_seal", None)
_J[:] = [j for j in _J if j["thread_into"] != "plinth_cassette_seal" and "plinth_cassette_seal" not in j["clamps"]]
for _i, _q in enumerate(cq.importers.importStep(os.path.join(_D2, "filter2_lips.step")).val().Solids()):
    add("filter2_lip_rear" if _q.BoundingBox().ymin > 100 else "filter2_lip_front", _q, "TPE 쇼어 A 50 (V-2 이상)", "따로 찍는 TPE 고리, 카세트 앞 둘레 띠 자리에 끼움 (01-01 04:1x 디자인; 금형·각도 생산기술 확인 중)", 25, nohole=True,
        note="디자인 filter2_v3: 끝이 앞·바깥을 보는 혀 (두께 약 0.8, 폭 6). 끼울 때 눕고 바람에 눌림. 둘레 새는 몫 2 % 이하 (인증 114절)")
# 디자인 필터 2 6차 (23:57): 먼저 keepout (옛 테, 아래 하우징 앞 턱 y12~18.5 z37 위, 윗하우징 뚜껑 앞 끝) 을 비우고 새 테를 붙임
_ko = cq.importers.importStep(os.path.join(_D2, "filter2_housing_keepout.step")).val()
# 주의: keepout 묶음 (4 솔리드) 을 한 번에 cut 하면 OCC 가 하우징을 거의 다 지움 (1,775 -> 0.01 cm³) -> 솔리드마다 따로 자름
for _n in ("hp_module_lower", "hp_module_upper"):
    for _k in _ko.Solids():
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(_k)
for _q in cq.importers.importStep(os.path.join(_D2, "filter2_housing_ribs.step")).val().Solids():
    _n = "hp_module_upper" if _q.BoundingBox().zmin > 233.0 else "hp_module_lower"
    PARTS[_n]["shape"] = PARTS[_n]["shape"].fuse(_q.cut(PARTS["module_seal_gasket"]["shape"]).cut(PARTS["hp_module_lower" if _n == "hp_module_upper" else "hp_module_upper"]["shape"]))
# 생산기술 12-31: 앞 혀가 펴지면 z40~248 -> 앞판 필터 구멍을 x157~443, z39.5~248.5 로 넓힘 (발판 덮개 z34~250 뒤에 가려짐)
#   -> 01-01 디자인 6차 값: 앞판 필터 구멍 x157.2~442.8, z38.2~248.8 (발판 덮개 윗끝 z252 가 가림)
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(157.2, 442.8, -3.0, 4.0, 38.2, 248.8))
# 디자인 7차: 구멍을 넓히며 앞판 안에 떠 남은 옛 구멍 테 조각 넷 (y4~10.8, z42.2~43·244~244.8) 지움
for _z0, _z1 in ((41.8, 43.4), (243.6, 245.2)):
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(150.0, 450.0, 3.5, 11.2, _z0, _z1))
# 오른쪽 관판 가스켓은 옛 카세트로 잘라 만들었음 -> 새 카세트·혀로 다시 자름
for _n in ("plinth_filter_cassette", "filter2_lip_rear"):
    PARTS["ts_R_gasket"]["shape"] = PARTS["ts_R_gasket"]["shape"].cut(PARTS[_n]["shape"])
# 바닥 필터 스펀지 턱 (디자인 01-01, 솟음 1.5) 은 스펀지를 눌러 잡음 -> 검사에서는 스펀지 쪽을 뺌
PARTS["plinth_sponge"]["check_shape"] = PARTS["plinth_sponge"]["shape"].cut(PARTS["plinth_filter_cassette"]["shape"]).cut(PARTS["evap_guard"]["shape"])
# 막이 앞면 y138.9 가 스펀지 뒤면 (y140) 을 1.1 눌림 (스펀지 PU, 디자인에 알림), 관판 가스켓 35 mm³ 눌림 (디자인 README 대로 받아들임)
PARTS["ts_R_gasket"]["check_shape"] = PARTS["ts_R_gasket"]["shape"].cut(PARTS["evap_guard"]["shape"])
# ---- 13. 12-31 서비스·생산기술: 롤러 받침 보강 나사 둘 (드럼-흡입관 틈이 여기 달림) 은 옆판을 뗄 때마다 다시 조이므로 태핑 -> M4 + 브래킷 탭 안쪽 용접 너트 (DIN 929, 2.0 탭이라 규격 판 두께 안)
#   옆판 확인 구멍은 DIN 929 목 Ø6 이 판에 들어가므로 Ø6 (덮개 구멍은 그대로)
PARTS["side_panel_R"]["shape"] = PARTS["side_panel_R"]["shape"].cut(xcyl(6.0, 593.0, 598.5, 147.0, 363.0))
for _z in (285, 318):
    for _side, _xs, _x0, _x1, _ax in (("1", 2.5, 5.8, 9.3, (1, 0, 0)), ("2", 597.5, 590.7, 594.2, (-1, 0, 0))):
        _n = f"rbr_gus_weldnut_{_side}_{_z}"
        PARTS[f"roller_bracket_{_side}"]["shape"] = PARTS[f"roller_bracket_{_side}"]["shape"].cut(xcyl(4.5, _x0 - 3, _x1 + 3, 80.0, float(_z)))
        add(_n, xcyl(10.0, _x0, _x1, 80.0, float(_z)).cut(xcyl(3.4, _x0 - 1, _x1 + 1, 80.0, float(_z))), "DIN 929 M4 육각 용접 너트 (탄소 0.25 % 이하)", "브래킷 탭에 프로젝션 용접", 4, kind="cots", nohole=True)
        for _jj in _J:
            if _jj["name"] == f"scr_rbr_gus_{_side}_{_z}":
                _jj["spec"] = "M4x10 T20 낮은 둥근 머리 Ø10 x2.0 + 머리 밑 이, 1.5 ±0.2 N·m (12-31: 옆판 -> 롤러 받침 탭, 용접 너트; 옆판 다시 달 때 맨 마지막, 드럼 빈 채)"
                _jj["thread_into"] = _n; _jj["L"] = 10; _jj["d"] = 4
# ---- 14. 01-01 디자인 경첩 핀·마개 2차 (pin_pull.py; 인증 148~152·158절, 생산기술): 옛 마개 (틈 0.05, 잡는 것 없음) 는 버림 = 옛 마개로 만든 시제품은 문 여닫기 시험에 쓰지 않음
#   핀 STS304 한 몸 Ø6 z465~595 + 위 머리 Ø7.6x2 (경첩 눈에 걸려 마개가 녹아도 안 내려감), 머리 쪽 M3 암나사 하나 (밀어 만드는 탭, 밑구멍 Ø2.8)
#   마개 POM 코폴리머 두 갈래 솟음 0.35 (빠지는 힘 계산 31~70 N), 무두나사 M3x12 풀림 막이 둘 (위·아래, 끝에서 20.7 ±1.0), 원통 속 홈 (hinge_barrel_*_snap)
for _n, _f, _m in (("hinge_barrel_1", "hinge_barrel_1_snap", "PA66 흰색 (속 솟음 홈, 안쪽 코어)"), ("hinge_barrel_2", "hinge_barrel_2_snap", "PA66 흰색 (속 솟음 홈, 안쪽 코어)"),
                   ("pin_plug_1", "pin_plug_1_snap", "POM 코폴리머 (두 갈래, 솟음 0.35)"), ("pin_plug_2", "pin_plug_2_snap", "POM 코폴리머 (두 갈래, 솟음 0.35)"), ("hinge_pin", "hinge_pin_m3", "STS304 Ø6 + 머리 Ø7.6x2, 머리 쪽 M3 암나사")):
    PARTS[_n]["shape"] = cq.importers.importStep(os.path.join(_D2, _f + ".step")).val()
    PARTS[_n]["material"] = _m
    PARTS[_n]["note"] = f"01-01 디자인 {_f}.step (pin_pull.py)"
_ls = cq.importers.importStep(os.path.join(_D2, "plug_lock_screw_m3x12.step")).val()
add("plug_lock_screw_top", _ls, "M3x12 무두나사 (육각 1.5, 풀림 막이)", "위 마개 갈래 잠금", 27, kind="cots", nohole=True)
_pb1, _pb2 = PARTS["pin_plug_1"]["shape"].BoundingBox(), PARTS["pin_plug_2"]["shape"].BoundingBox()
_lsb = _ls.BoundingBox()
add("plug_lock_screw_bot", _ls.translate(V(0, 0, (_pb1.zmax - (_lsb.zmax - _pb2.zmin)) - _lsb.zmin)), "M3x12 무두나사 (육각 1.5, 풀림 막이)", "아래 마개 갈래 잠금 (위와 거울 자리)", 27, kind="cots", nohole=True)
# ---- 15. 01-01 디자인 E50 스피커 자리 (speaker_box.py, 인증 159절 조건부): 조작부 받침 뒤 x341~459 y12~40 z781~834, Ø50 2 W 방수 스피커 + 뒤 울림통 (50 cm³ 이상, 1 kHz 80 dBA)
#   받침 아래 살을 x350~450 만큼 틈 (유리 띠 밑 1.0 틈으로 소리). 재료: 24 V 이음 3 mm 안 V-0, 그 밖 HB40
# 01-01 01:11 디자인·생산기술: 통을 셋으로 (받침 앞 벽 + 창, 따로 찍는 통, 초음파 뒤 뚜껑) + 기포 고무 1 mm, 앞 50 / 뒤 47 cm³
for _n, _f, _m in (("e50_spk_tub", "speaker_tub", "PC V-0"),
                   ("e50_spk_lid", "speaker_lid", "PC V-0 (초음파 접합 뚜껑)"), ("e50_spk_gasket", "speaker_gasket", "기포 고무 1.5 (EPDM, STEP 은 눌린 0.8)"), ("e50_spk_bushing", "speaker_bushing", "실리콘 부싱 (스피커 선 구멍 Ø6, 02:10 디자인)")):
    add(_n, cq.importers.importStep(os.path.join(_D2, _f + ".step")).val(), _m, MOLD if "PC" in _m else "-", 26, nohole=True, kind="custom" if "PC" in _m else "cots",
        note=f"01-01 디자인 {_f}.step (speaker_box.py): 물 길·시험 손가락·유리 띠 50 N 휨은 QA 항목")
add("e50_speaker", cq.Solid.makeCylinder(25, 3, V(400, 19.0, 808), V(0, 1, 0)).fuse(cq.Solid.makeCylinder(15, 12, V(400, 22.0, 808), V(0, 1, 0))), "-", "표준품 Ø50 2 W 방수 스피커 (1 kHz)", 26, kind="cots", nohole=True)
# 디자인 7차: 받침 살 창 다섯 (speaker_window_cut.step), 통은 앞 50 / 뒤 47 cm³ 두 칸 (x347~453, z781~835)
# 01-01 01:5x 디자인 스피커 통 4차: 받침 = speaker_ui_carrier_merged (ui_carrier_fr − speaker_carrier_cut + speaker_front_wall), 앞판에서 speaker_panel_notch 만큼 더 땀, 아래 덧판 (control_skin) 윗끝 z776.9 -> 776.1
PARTS["ui_carrier_fr"]["shape"] = cq.importers.importStep(os.path.join(_D2, "speaker_ui_carrier_merged.step")).val()
PARTS["ui_carrier_fr"]["note"] = PARTS["ui_carrier_fr"].get("note", "") + " | 01-01 디자인 speaker_ui_carrier_merged.step (스피커 앞 벽 한 몸, 나사 기둥 넷 Ø6.6)"
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(cq.importers.importStep(os.path.join(_D2, "speaker_panel_notch.step")).val())
PARTS["control_skin"]["shape"] = PARTS["control_skin"]["shape"].cut(box(140.0, 610.0, -5.0, 5.0, 776.1, 780.0))
# 무두나사는 마개 구멍 (Ø2.7/2.5, 나사산 없음) 을 스스로 파며 들어감, 스피커 테는 배플에 눌려 앉음 -> 검사에서는 받는 쪽을 뺌
PARTS["pin_plug_1"]["check_shape"] = PARTS["pin_plug_1"]["shape"].cut(PARTS["plug_lock_screw_bot"]["shape"])
PARTS["pin_plug_2"]["check_shape"] = PARTS["pin_plug_2"]["shape"].cut(PARTS["plug_lock_screw_top"]["shape"])
PARTS["e50_speaker"]["check_shape"] = PARTS["e50_speaker"]["shape"].cut(PARTS["ui_carrier_fr"]["shape"]).cut(PARTS["e50_spk_tub"]["shape"]).cut(PARTS["e50_spk_gasket"]["shape"])
# 저압 스위치 갈래는 흡입관 위쪽에 땜으로 붙음 (T) -> 검사에서는 흡입관과 닿는 몫을 뺌
PARTS["lp_switch"]["check_shape"] = PARTS["lp_switch"]["shape"].cut(PARTS["pipe_suction"]["shape"])
# ---- 16. (보류, 01-01 01:13 생산기술) 바닥판 앞 턱 용접 너트 둘은 넣지 않음: 너트 (Ø10, z19~29) 가 바닥 z21.2 아래로 내려가고 위는 구동 전선 덮개 z26~38.5, 앞판이 턱을 z38.2 까지 덮음 = 자리 없음.
#   모듈 뗀 건조기 막이는 디자인 막이 판 2차 (PC 3 mm + 강철 돌림쇠 일곱으로 앞판 구멍 테를 묾, 본체 안 바꿈) 로 감, 인증 판정 대기
# ---- 17. 01-01 인증 168절: 고압 스위치 T (이음쇠 땜 3) 가 스위치 무게를 받지 않게 받침 클립. 뒤 칸막이는 그 자리가 뚫려 있어 (드럼 뒤) 못 씀 ->
#   토출관 P 클립 받침 탭 (drive_bracket, x570~584.5 z287~290) 을 y550 까지 늘리고 그 위에 스위치를 감싸는 띠 + 발 둘, ST4.2 둘로 위에서 조임. 클립은 T 땜 끝에서 50 mm 밖이 아니면 QA 가 볼 것
PARTS["drive_bracket"]["shape"] = PARTS["drive_bracket"]["shape"].fuse(box(570.0, 584.5, 484.0, 550.0, 287.0, 290.0))
_hsc = xcyl(23.0, 572.0, 578.0, 530.0, 300.0).cut(xcyl(20.2, 571.0, 579.0, 530.0, 300.0)).cut(box(570.0, 580.0, 500.0, 560.0, 280.0, 290.0))
_hsc = _hsc.fuse(box(572.0, 578.0, 510.0, 520.0, 290.0, 291.0)).fuse(box(572.0, 578.0, 540.0, 550.0, 290.0, 291.0))
for _y in (515.0, 545.0):
    _hsc = _hsc.cut(zcyl(4.6, 289.0, 292.0, 575.0, _y))
    PARTS["drive_bracket"]["shape"] = PARTS["drive_bracket"]["shape"].cut(zcyl(3.7, 286.0, 291.0, 575.0, _y))
add("hp_switch_clip", _hsc, "SUS301 0.5 + EPDM 안감 (CAD 는 한 덩어리)", "프레스 (표준품 P 클립 변형)", 10, kind="cots",
    note="01-01 인증 168절: 고압 T 는 소켓 땜 채움 80 % 이상, T 를 단 채 87 bar, 세 이음 응력 20 MPa 이하; 스위치 무게는 이 클립이 받음. 점화원까지: 보조 팬 100 mm, 드럼 모터 123 mm")
for _y in (515.0, 545.0):
    joint(f"scr_hp_switch_clip_{int(_y)}", "ST4.2x6.5 T20 (01-01: 고압 스위치 받침 클립 -> 토출관 P 클립 받침 탭)", (575.0, _y, 291.0), (0, 0, -1), 4.2, 6.5, 10, thread_into="drive_bracket", clamps=["hp_switch_clip"])
# ---- 18. 01-01 디자인 latch_hook_screw (인증 162-3절): 문 쪽 갈고리를 문 안쪽에서 T20 M4 둘 (x83, z521·539) 로만 풂, 문 테에 구멍 둘 (door_ring_hook_holes), 뗀 자리용 latch_hook_blank 는 서비스 부품
PARTS["latch_hook"]["shape"] = cq.importers.importStep(os.path.join(_D2, "latch_hook_screw.step")).val()
PARTS["latch_hook"]["material"] = "PA66-GF30 먹색 (문 테와 같은 색)"
for _k in cq.importers.importStep(os.path.join(_D2, "door_ring_hook_holes.step")).val().Solids():
    PARTS["door_ring"]["shape"] = PARTS["door_ring"]["shape"].cut(_k)
for _z in (521.0, 539.0):
    PARTS["door_ring"]["shape"] = PARTS["door_ring"]["shape"].cut(ycyl(9.5, -12.8, -8.0, 83.0, _z))
    joint(f"scr_latch_hook_{int(_z)}", "PT M4x10 T20 (01-01: 문 쪽 갈고리를 문 안쪽에서, 머리 자리 Ø9, 0.8 ±0.1 N·m (생산기술 01-01), 둘레 꽉 찬 물림 6.6)", (83.0, -12.8, _z), (0, -1, 0), 4, 10, 26, thread_into="door_ring", clamps=["latch_hook"])
    _J[-1]["head"] = (8.5, 2.0)
# ---- 19. 01-01 인증 170절·전장: 고압 묶음이 세로 (x128) 에서 가로 (z32) 로 꺾이는 곳 (x124~133.5, z28~36) 이 덮개 밖 -> 절연 관 (유리 섬유 + 실리콘 V-0, 벽 0.8) 을
#   세로 z60 부터 꺾임을 돌아 x136 까지 (덮개와 2.5 겹침뿐: x141 모듈 나사 scr_mod_141_25 머리가 x137~145 를 막음. 11.5 겹침은 그 나사를 옮겨야 함). 실제 꺾임은 안쪽 R24 쯤 (CAD 는 직각)
from core import pipe as _pipe
add("harness_hv_sleeve", _pipe([(128.0, 22.5, 60.0), (128.0, 22.5, 32.0), (145.0, 22.5, 32.0)], 8.8, 8.0), "난연 열수축 관 VW-1 급 (벽 0.4, 선에 조여 붙임)", "표준품 잘라 열수축 (전장 배선 작업)", 21, kind="cots", nohole=True,
    note="01-01 인증 170절·전장: 세로 z60 부터 꺾임을 돌아 x145 (덮개와 11.5 겹침), 관 z27.6~36.4 (덮개 천장 z37 과 0.6, 낮은 머리 나사 윗면 z26.7 과 0.9). 덧 절연 벽 두께는 인증 판정")
PARTS["harness_hv_sleeve"]["check_shape"] = PARTS["harness_hv_sleeve"]["shape"].cut(PARTS["harness_drive"]["shape"])
# 01-01 생산기술 판정 (mfg/check/module_screw/README.md): 모듈 나사 다섯 = ISO 7380 M4x8 T20 낮은 머리 (2.2), 0.6 ±0.1 N·m + 풀림 막는 수지 점. 와셔는 Ø13x1 하나로 (x145·y270 만 와셔 없음, 옆벽 때문)
# x141·y25 는 모듈 귀 나사 자리를 Ø14 깊이 1.0 파냄 -> 머리 자리 z23.2, 와셔 + 머리 윗면 z26.4 (열수축 관 바닥 z27.6 과 1.2). x464·y60 은 밑 덧판 z18~20 에 Ø6 구멍
for _jj in _J:
    if not _jj["name"].startswith("scr_mod_"):
        continue
    _nut = "바닥판 DIN 929 용접 너트" if _jj.get("thread_into") == "base_pan" else "받침판 클린치 너트"
    _jj["L"] = 8
    if _jj["name"] == "scr_mod_145_270":
        _jj["head"] = (7.6, 2.2); _jj["spec"] = f"ISO 7380 M4x8 T20 낮은 둥근 머리, 와셔 없음 (옆벽), 0.5 ±0.1 N·m (인증 187절) + 풀림 막는 수지 점 ({_nut})"
    else:
        _jj["head"] = (13.0, 3.2); _jj["spec"] = f"ISO 7380 M4x8 T20 낮은 둥근 머리 + 평와셔 Ø13x1, 0.5 ±0.1 N·m (인증 187절) + 풀림 막는 수지 점 ({_nut})"
    if _jj["name"] == "scr_mod_141_25":
        for _k in ("p", "p_head", "pos", "head_p"):
            if _k in _jj and _jj[_k] is not None:
                _jj[_k] = (_jj[_k][0], _jj[_k][1], 23.2)
        _jj["spec"] += " / 귀 자리 Ø14 깊이 1.0 파냄"
PARTS["hp_module_lower"]["shape"] = PARTS["hp_module_lower"]["shape"].cut(zcyl(14.0, 23.2, 24.6, 141.0, 25.0))
for _n in list(PARTS):
    if _n in ("hp_pallet", "hp_module_lower") or _n.startswith("scr_"):
        continue
    _bb = PARTS[_n]["shape"].BoundingBox()
    if _bb.xmin < 461 < 467 < _bb.xmax and _bb.ymin < 57 < 63 < _bb.ymax and _bb.zmin < 20.0 and _bb.zmax > 18.0 and _bb.zmax < 40:
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(zcyl(6.0, 17.0, 21.0, 464.0, 60.0))
        print("d2front: Ø6 hole for scr_mod_464_60 in", _n)
# 용접 너트 DIN 929 M4 (바닥판 밑, 둥근 어림 Ø9 x3.5, 가운데 Ø4 구멍)
for (_x, _y) in [(141, 25), (145, 270), (464, 500)]:
    _pb = PARTS["base_pan"]["shape"].intersect(zcyl(6.0, 0.0, 40.0, _x, _y)).BoundingBox()
    add(f"base_weldnut_{_x}_{_y}", zcyl(9.0, _pb.zmin - 3.5, _pb.zmin, _x, _y).cut(zcyl(3.3, _pb.zmin - 4, _pb.zmin + 1, _x, _y)), "강 DIN 929 M4 용접 너트", "표준품 (바닥판에 점용접)", 2, kind="cots", nohole=True, note="01-01 생산기술: 모듈 나사 M4x8 물림 2.8~3.8")
    PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].cut(zcyl(4.5, _pb.zmin - 0.5, _pb.zmax + 0.5, _x, _y))
    for _jj in _J:
        if _jj["name"] == f"scr_mod_{_x}_{_y}":
            _jj["thread_into"] = f"base_weldnut_{_x}_{_y}"
            _jj["clamps"] = ["hp_module_lower", "base_pan"]
# 01-01 생산기술: 압축기 받침판 나사 넷 M5x8 -> M5x10 T25 (받침판 2.0 + 바닥판 1.2 + 덧판 2.0 = 5.2, 덧판 밑 DIN 929 M5 용접 너트 높이 4 에 모두 물림, 끝 z13.2)
for (_x, _y) in PAL_SCR:
    _pb = PARTS["base_doubler_cmp"]["shape"].intersect(zcyl(6.0, 0.0, 40.0, _x, _y)).BoundingBox()
    add(f"pal_weldnut_{_x}_{_y}", zcyl(11.0, _pb.zmin - 4.0, _pb.zmin, _x, _y).cut(zcyl(4.2, _pb.zmin - 5, _pb.zmin + 1, _x, _y)), "강 DIN 929 M5 용접 너트", "표준품 (덧판 밑에 점용접)", 2, kind="cots", nohole=True, note="01-01 생산기술: 압축기 받침판 나사 M5x10 물림 4.0")
    PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].cut(zcyl(5.5, 19.5, 21.7, _x, _y))
    PARTS["base_doubler_cmp"]["shape"] = PARTS["base_doubler_cmp"]["shape"].cut(zcyl(5.5, 17.5, 20.5, _x, _y))
    for _jj in _J:
        if _jj["name"] == f"scr_pal_{_x}_{_y}":
            _jj["L"] = 10; _jj["thread_into"] = f"pal_weldnut_{_x}_{_y}"; _jj["clamps"] = ["hp_pallet", "base_pan", "base_doubler_cmp"]
            _jj["spec"] = "M5x10 T25 (덧판 밑 DIN 929 M5 용접 너트, 물림 4.0; 01-01 생산기술 M5x8 -> x10)"
# 01-01 03:0x 성능·디자인·생산기술: 필터 2 바깥 길 밖 틈 25 mm² 아래 목표 -> 하우징 테 앞면 도면 글
for _n in ("hp_module_lower", "hp_module_upper"):
    PARTS[_n]["note"] = PARTS[_n].get("note", "") + " | 도면 글 (필터 2 테 앞면 y18.5, 테 구멍에서 폭 5 혀 닿는 띠): 물결 길이 25 mm 안 0.05 이하, 밀핀·게이트·갈림줄 없음, 뒤 살 두께는 벽의 절반 이하. 아래 턱 평평함 0.4 (목표)"
# ---- 20. 01-01 04:3x 생산기술 나사 물림 판정 (mfg/check/screws/README.md) + 도는 부품 옆 나사 끝
# (a) 송풍기 모터 나사 셋 M4x6 -> M4x5 (끝 y638.5), 날개를 허브에서 1.0 앞으로 (뒤판 y635.0 -> 끝과 3.5). 모터 공급 사양: 막힌 탭 자리 (끝 막힘 살 1.0 이상, 탭 깊이 4 이상)
PARTS["fan_impeller_FC170x80"]["shape"] = PARTS["fan_impeller_FC170x80"]["shape"].translate(V(0, -1.0, 0))
if PARTS["fan_impeller_FC170x80"].get("check_shape") is not None:
    PARTS["fan_impeller_FC170x80"]["check_shape"] = PARTS["fan_impeller_FC170x80"]["check_shape"].translate(V(0, -1.0, 0))
PARTS["fan_motor_inner"]["note"] = PARTS["fan_motor_inner"].get("note", "") + " | 01-01 공급 사양: 나사 자리 셋은 막힌 탭 (끝 막힘 살 1.0 이상, 탭 깊이 4 이상), 날개 허브 자리 1.0 앞으로"
for _jj in _J:
    if _jj["name"].startswith("scr_fanmot_"):
        _jj["L"] = 4.5; _jj["spec"] = "M4x5 (01-01: 날개와 3 mm 이상, 모터 막힌 탭 자리)"
        _jj["eng_basis"] = ("모터 판 뒤로 나온 M4 버링 합 높이 4.0 + 뒤 집 벽 Ø8 구멍 (01-01 생산기술; 끝이 판 밖으로 안 나옴)", 3.5)
        _jj["spec"] = "M4x5 (01-01 생산기술: 모터 판 뒤쪽 버링 h4.0 에 물림 3.5, 끝이 판 밖으로 안 나옴)"
# (b) 받침판 M4 둘 (x464·y60, y250): 밑에 클린치 너트 PEM S-M4-2 꼴 (높이 2.0, 바깥 7.9), 바닥판·덧판 구멍 Ø10; y250 은 받침판을 x472 까지 넓힘
PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].fuse(box(455.0, 472.0, 240.0, 260.0, 21.2, 23.2).cut(PARTS["base_pan"]["shape"])).clean()
for (_x, _y) in [(464, 60), (464, 250)]:
    add(f"pal_clinch_m4_{_x}_{_y}", zcyl(7.9, 19.2, 21.2, _x, _y).cut(zcyl(3.3, 18.0, 22.0, _x, _y)), "강 클린치 너트 PEM S-M4-2 꼴", "표준품 (받침판에 눌러 박음, 공급사)", 2, kind="cots", nohole=True)
    for _n in ("base_pan", "base_doubler_cmp"):
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(zcyl(10.0, 17.0, 21.5, _x, _y))
    PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].cut(zcyl(4.5, 20.0, 24.0, _x, _y))
    for _jj in _J:
        if _jj["name"] == f"scr_mod_{_x}_{_y}":
            _jj["thread_into"] = f"pal_clinch_m4_{_x}_{_y}"; _jj["clamps"] = ["hp_module_lower"]
            _jj["eng_basis"] = ("클린치 너트 S-M4-2 (판 2.0 + 너트, 물림 3.4)", 3.4)
# (c) 압축기 M8 볼트 셋: 받침판 밑 클린치 너트 PEM S-M8-2 꼴 (높이 5.5), 바닥판·덧판 Ø15 구멍, M8x25 -> M8x30 (끝 z16.5, 물림 4.7)
for _i, (_x, _y) in enumerate(GROM):
    add(f"cmp_clinch_m8_{_i+1}", zcyl(12.7, 15.7, 21.2, _x, _y).cut(zcyl(6.8, 15.0, 22.0, _x, _y)), "강 클린치 너트 PEM S-M8-2 꼴", "표준품 (받침판에 눌러 박음, 공급사)", 3, kind="cots", nohole=True)
    for _n in ("base_pan", "base_doubler_cmp"):
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(zcyl(15.0, 15.0, 21.5, _x, _y))
    PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].cut(zcyl(9.0, 20.0, 24.0, _x, _y))
    for _jj in _J:
        if _jj["name"] == f"bolt_cmp_{_i+1}":
            _jj["L"] = 26; _jj["thread_into"] = f"cmp_clinch_m8_{_i+1}"
            _jj["spec"] = "M8x30 플랜지 볼트 (받침판 밑 클린치 너트 S-M8-2, 물림 4.7; 01-01 생산기술), 방진고무 슬리브"
# (d) 고압선 덮개 나사: 밑에서 박던 ST2.9 둘 (받던 수지가 0.2 조각뿐) -> 덮개에 바닥판까지 내려오는 통 기둥 둘 (x200·400, y8, Ø10), 위에서 M4x16 T20 -> 바닥판 DIN 929 용접 너트
_J[:] = [j for j in _J if not j["name"].startswith("scr_hvcover_")]
_hc = PARTS["harness_drive_cover"]["shape"]
for _x in (200.0, 400.0):
    _pb = PARTS["base_pan"]["shape"].intersect(zcyl(6.0, 0.0, 40.0, _x, 8.0)).BoundingBox()
    _hc = _hc.fuse(zcyl(12.0, _pb.zmax, 38.5, _x, 8.0)).cut(zcyl(10.0, _pb.zmax + 3.0, 39.0, _x, 8.0)).cut(zcyl(4.5, _pb.zmax - 1, _pb.zmax + 3.5, _x, 8.0))
    PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].cut(zcyl(4.5, _pb.zmin - 0.5, _pb.zmax + 0.5, _x, 8.0))
    add(f"hvc_weldnut_{int(_x)}", zcyl(9.0, _pb.zmin - 3.5, _pb.zmin, _x, 8.0).cut(zcyl(3.3, _pb.zmin - 4, _pb.zmin + 1, _x, 8.0)), "강 DIN 929 M4 용접 너트", "표준품 (바닥판에 점용접)", 21, kind="cots", nohole=True)
    joint(f"scr_hvcover_{int(_x)}", "ISO 7380 M4x8 T20 (01-01 생산기술·인증 199-4: 덮개 통 기둥 안지름 Ø10·바깥 Ø12·바닥 3.0, 벽 구멍 없음, 위에서 바닥판 용접 너트로; 공구로만 뗌)", (_x, 8.0, _pb.zmax + 3.0), (0, 0, -1), 4, 8, 21,
          thread_into=f"hvc_weldnut_{int(_x)}", clamps=["harness_drive_cover", "base_pan"])
    _J[-1]["head"] = (7.6, 2.2)
PARTS["harness_drive_cover"]["shape"] = _hc.clean()
# (e) 얇은 판 나사의 실제 제법 (물림 표 근거). 모양 없는 너트·버링은 높이만 적음
_EB = {"scr_sL_base_": ("바닥판 DIN 929 M4 용접 너트 h3.5 (01-01 생산기술)", 3.5), "scr_sR_base_": ("바닥판 DIN 929 M4 용접 너트 h3.5 (01-01 생산기술)", 3.5), "scr_rp_base_": ("바닥판 뒤 플랜지 DIN 929 M4 용접 너트 h3.5 (01-01 생산기술)", 3.5), "scr_cap_cover": ("모듈 윗면 나사 기둥 +1.5 (01-01 생산기술)", 6.0), "scr_drv_": ("바닥판 DIN 929 M5 용접 너트 h4.0", 4.0), "scr_cradle_": ("바닥판 DIN 929 M5 용접 너트 h4.0", 4.0),
       "scr_auxb_": ("바닥판 DIN 929 M4 용접 너트 h3.5", 3.5), "scr_palaux_": ("바닥판 DIN 929 M4 용접 너트 h3.5", 3.5),
       "scr_ebox_": ("바닥판 DIN 929 M4 용접 너트 h3.5", 3.5), "earth_fp_base_60": ("바닥판 DIN 929 M4 용접 너트 h3.5 (접지 나사 하나뿐, 꼭)", 3.5),
       "scr_rbso_": ("칸막이 DIN 929 M4 용접 너트 h3.5, M4x70 -> M4x65", 3.5), "scr_rbr_": ("롤러 받침 버링 탭 합 높이 3.6 이상", 3.6),
       "scr_eboxlid_": ("전기함 공급사 클린치 너트 S-M4-1 (판 속에 묻혀 모양 없음; ST·PT 가 아닌 기계 나사, 생산기술 01-01 그대로)", 1.5), "scr_rp_L_": ("옆판 0.8 버링 합 높이 1.6", 1.6), "scr_rp_R_": ("옆판 0.8 버링 합 높이 1.6", 1.6),
       "scr_hp_switch_clip_": ("받침판 3.0 에 M4 탭 + M4x6", 3.0), "scr_hinge_": ("경첩 탭 강판 (생산기술 합격)", None), "scr_tng_": ("경첩 탭 강판 (생산기술 합격)", None),
       "scr_pclip_": ("버링 탭 강판 (생산기술 합격)", None)}
for _jj in _J:
    for _pfx, _b in _EB.items():
        if _jj["name"].startswith(_pfx) and "eng_basis" not in _jj:
            _jj["eng_basis"] = _b
            if _pfx == "scr_rbso_":
                _jj["spec"] = _jj["spec"] + " (01-01 생산기술은 M4x65 권고: CAD 는 65 면 칸막이에 못 닿아 70 유지, 확인 요청)"
            if _pfx == "scr_hp_switch_clip_":
                _jj["d"] = 4; _jj["spec"] = "M4x6 T20 (01-01 생산기술: 받침판 3.0 에 M4 탭)"; _jj["pilot"] = 3.3; _jj["L"] = 5.5
    if _jj["name"].startswith(("scr_sL_", "scr_sR_", "scr_rbh_", "scr_fbh_", "scr_duct_", "scr_rbleg_", "scr_rp_base_")) and "eng_basis" not in _jj:
        _jj["eng_basis"] = ("ST4.2 판 태핑 1.2 (생산기술: 그대로)", None)

# (f) 아이들러 축 (생산기술 안 다): 축을 팔에 꽂아 앞면을 평평하게 두드려 고정 (앞 면 y377 = 팔 앞면, 벨트 뒷면 y375 와 2.0), 뒤로 나온 축을 받침판 버링의 무급유 부시 (길이 8) 에, 와셔 + E링은 받침판 뒤 (y385 뒤)
_J[:] = [j for j in _J if j["name"] != "bolt_idler_pivot"]
# 01-01 05:45 코디네이터 결정: 아이들러 없앰 (모터 흔들 판으로 장력) -> (f)(g) 는 기록으로만 남김
_IDLER_ON = False
if _IDLER_ON:
    # (g) 생산기술 01-01 04:48: 받침판 축 둘레 Ø36 만 뒤로 1.0 누름 (바닥 Ø29), 팔·축·스프링이 1.0 물러나 팔 앞면 y378 -> 벨트 뒷면 y375 와 3.0. 아이들러 풀리는 벨트 면 그대로, 풀리 축 턱 13 -> 14
    _db = PARTS["drive_bracket"]["shape"]
    _db = _db.cut(ycyl(36.0, DRV_Y[0] - 0.01, DRV_Y[0] + 1.0, *PIV)).fuse(ycyl(36.0, DRV_Y[1] - 0.5, DRV_Y[1] + 1.0, *PIV).cut(ycyl(9.0, 380, 390, *PIV)))
    PARTS["drive_bracket"]["shape"] = _db.clean()
    _arm = PARTS["idler_arm"]["shape"].cut(ycyl(12.5, 360.0, 377.0, *IDL)).translate(V(0, 1.0, 0)).fuse(ycyl(12.0, 364.0, 378.0, *IDL))
    PARTS["idler_arm"]["shape"] = _arm.clean()
    PARTS["idler_arm"]["note"] = PARTS["idler_arm"].get("note", "") + " | 01-01: 판 1.0 뒤로 (y378~380.5), 풀리 축 턱 14, 코킹 축 시험: 당김 1,000 N·돌림 3 N·m, 풀리 자리 300 N 1분 기울기 변화 0.1도 이하, E링 앞으로 30 N"
    PARTS["idler_torsion_spring"]["shape"] = PARTS["idler_torsion_spring"]["shape"].translate(V(0, 1.0, 0))
    PARTS["idler_stop_pin"]["shape"] = PARTS["idler_stop_pin"]["shape"].translate(V(0, 1.0, 0))
    joint("pin_idler_pivot", "아이들러 축 Ø8 (팔에 코킹, 앞면 평평) + 받침판 버링 무급유 부시 L8 (전기 통하는 청동 소결, PTFE 금지; 풀리 겉~받침판 1 GΩ 이하, 팔~받침판 1 MΩ 이하) + 와셔·E링 뒤에서 (01-01 생산기술 안 다, 인증 199-4)", (PIV[0], 378.0, PIV[1]), (0, 1, 0), 8, 12, 7,
          clamps=["idler_arm", "drive_bracket"], head=(8.0, 0.01), nut=(1.2, 14, 8.0), kind="clinch")

# ---- 21. 01-01 04:52 성능: 드럼 모터 75 W -> 120 W 급 (주위 60 °C 에서 0.70 N·m 60분 연속 + 1.5 N·m 3초). 같은 앞면·나사 자리·축 Ø8·풀리, 몸통 지름 Ø100 그대로 길이 85 -> 110 (뒤로 +25)
_MD = 25.0
PARTS["drum_motor"]["shape"] = union(ycyl(100, 395, 480 + _MD, *MOT), ycyl(80, DRV_Y[1] + 0.5, 395, *MOT), ycyl(12, 377.0, DRV_Y[1] + 0.5, *MOT), ycyl(10, 358, 377.0, *MOT),
                                     box(MOT[0] - 18, MOT[0] + 18, 420, 460, MOT[1] + 49, MOT[1] + 63), ycyl(6, 480 + _MD, 485 + _MD, *MOT))
# 01-01 08:3x 생산기술·인증 223: 커넥터 상자는 똑바로 위 (90°) + 물 떨어짐 고리; 모터 공급 사양
PARTS["drum_motor"]["process"] = "표준품 내전형 BLDC 120 W 급 310 V DC (01-01 09:2x 전장 drum_motor_120w.md 와 맞춤: 주위 60 °C 0.79 N·m 60분 연속 + 1.7 N·m 3초 (Ø20 풀리 값), 성적 없이 받을 수 있는 급), Ø100 x 110, 약 2.3 kg (75 W 어림 1.7), 3상 선 AWG20 (0.5 mm²) + 커넥터 같은 종류, 센서리스 600~1800 rpm, 회전자 균형 G2.5 (전장·생산기술), 커넥터 상자 똑바로 위 + 물 떨어짐 고리"
PARTS["drum_motor"]["mass_kg"] = 2.3
for _n in ("drum_motor_cradle", "motor_earth_bracket", "motor_earth_spring"):
    PARTS[_n]["shape"] = PARTS[_n]["shape"].translate(V(0, _MD, 0))
for _jj in _J:
    if _jj["name"].startswith("scr_cradle_") or _jj["name"] == "scr_motor_earth":
        _p = _jj["p"]; _jj["p"] = (_p[0], _p[1] + _MD, _p[2])
from core import _jholes as _jh
from lib import cyl_axis as _cyla
for _n, _pre in (("drum_motor", ("scr_mot_", "scr_motor_earth")), ("base_pan", ("scr_cradle_",)), ("drum_motor_cradle", ("scr_cradle_",)), ("motor_earth_bracket", ("scr_motor_earth",))):
    _keep = [j for j in _J if j["name"].startswith(_pre)]
    _all = _J[:]; _J[:] = _keep
    for (_p0, _p1, _d) in _jh(_n):
        PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(_cyla(_d, _p0.toTuple(), _p1.toTuple()))
    _J[:] = _all
# ---- 22. 01-01 05:3x 벨트 양 방향 기동 (코디네이터 판단 (가), 전장 Ø20 꼭지 1.75 N·m): 두 번째 뒤면 아이들러 Ø32 를 모터 -> 드럼 오른쪽 줄 바깥에, 팔마다 제 비틀림 스프링 + 가장 물러난 자리 멈춤 턱
#   (당김이 된 쪽 아이들러는 턱에 닿아 고정, 느슨 쪽이 약 61 N 을 잡음). 모터 풀리 유효 Ø15 -> Ø20 (모터 약 1,283 rpm, 연속 0.79·기동 1.7 N·m)
IDL2 = (577.0, 380.0); PIV2 = (583.0, 442.0)
_tb = 4.0
_IDL2_ON = False
_bp, _bl, _bw = loop([((CX, CZ), R_DR + _tb / 2 + 0.15), (IDL, -(25 + _tb / 2 + 0.15)), (MOT, 10.0 + _tb / 2 + 0.15)] + ([(IDL2, -(16 + _tb / 2 + 0.15))] if _IDL2_ON else []), n_arc=240)
_band = Polygon(_bp).exterior.buffer(_tb / 2, join_style=2)
_bws = cq.Workplane("XZ", origin=(0, BELT_Y[0], 0)).polyline(list(_band.exterior.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0])).val()
for _ii in _band.interiors:
    _bws = _bws.cut(cq.Workplane("XZ", origin=(0, BELT_Y[0] - 1, 0)).polyline(list(_ii.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0] + 2)).val())
PARTS["drum_belt"]["shape"] = _bws
PARTS["drum_belt"]["process"] = f"표준품 4PJ {round(_bl / 5) * 5} 대전 방지 (ISO 1813), 주문 2178 ±0.5 % 한 번호 (CAD 는 경첩 0° 자리라 약 2190 으로 그려짐; 명목 2178 은 약 −7°), 01-01 고정 뒤면 풀리 + 흔드는 모터 판 (감김 " + ", ".join(str(round(_x)) for _x in _bw) + "°)"
print("d2front belt 2 idlers: len", round(_bl), "wraps", [round(_x) for _x in _bw])
PARTS["drum_motor_pulley"]["shape"] = ycyl(20.2, 363, 377, *MOT).cut(ycyl(10.0, 362, 378, *MOT))
# 09:4x 인증 224-2·전장: 풀리 Ø20 그대로, 축은 단 있는 축 (베어링 자리 Ø12, 풀리 자리 Ø10 + 평행 키 또는 D 컷); 4PJ 홈 밑 ~ 구멍 살 약 3 mm 라 풀리는 소결강 또는 일체 축 (모터 공급사가 고름)
PARTS["drum_motor_pulley"]["process"] = "4PJ 풀리 유효 Ø20 (01-01: Ø15 는 PJ 권장 최소 아래), 축에 압입"
# 01-01 05:4x: 두 번째 아이들러 안은 보류 (고정 턱이 벨트 늘어남을 못 따라감, 생산기술 지적) -> _IDL2_ON 이 참일 때만
if _IDL2_ON:
    add("idler2_pulley", ycyl(32, 365, 376, *IDL2).cut(ycyl(8, 364, 377, *IDL2)), "PA66 대전 방지 등급 (표면 저항 10^6~10^9 Ω) + 608ZZ", "표준품 뒤면 아이들러 Ø32 (PJ 뒤면 최소 지름 확인 필요)", 7, kind="cots", nohole=True)
    _ax2 = math.dist(PIV2, IDL2); _u2 = ((IDL2[0] - PIV2[0]) / _ax2, (IDL2[1] - PIV2[1]) / _ax2); _n2 = (-_u2[1], _u2[0])
    _pts2 = [(PIV2[0] + _n2[0] * 8, PIV2[1] + _n2[1] * 8), (IDL2[0] + _n2[0] * 8, IDL2[1] + _n2[1] * 8), (IDL2[0] - _n2[0] * 8, IDL2[1] - _n2[1] * 8), (PIV2[0] - _n2[0] * 8, PIV2[1] - _n2[1] * 8)]
    _arm2 = xz_prism(_pts2, 378.0, 380.5).fuse(ycyl(16, 378, 380.5, *PIV2)).fuse(ycyl(16, 378, 380.5, *IDL2)).fuse(ycyl(8, 364, 378, *IDL2))
    add("idler2_arm", _arm2.clean(), SPCC + " 2.5", "레이저 + 코킹 축 (아이들러 1 과 같은 공정)", 7, nohole=True, note="01-01: 제 비틀림 스프링, 가장 물러난 자리 멈춤 턱 (받침 접힘 턱), 코킹 축 시험 아이들러 1 과 같음")
    add("idler2_torsion_spring", ytube(20, 13, 380.5, 383.0, *PIV2), "스프링강 Ø1.6", "비틀림 스프링 (느슨 쪽 약 61 N 이 되게)", 7, kind="cots", nohole=True)
    _b2 = box(572.0, 597.0, 383.0, 386.0, 405.0, 470.0).fuse(box(594.0, 597.0, 386.0, 420.0, 405.0, 470.0)).cut(ycyl(8.4, 382, 387, *PIV2))
    add("idler2_bracket", _b2.clean(), SPCC + " 3.0", LASER + " + 절곡 (오른 옆판에 M5 둘, 멈춤 턱 접힘)", 7, nohole=True)
    joint("pin_idler2_pivot", "아이들러 2 축 Ø8 (팔에 코킹, 앞면 평평) + 받침 버링 청동 소결 부시 + 와셔·E링 뒤에서", (PIV2[0], 378.0, PIV2[1]), (0, 1, 0), 8, 12, 7,
          clamps=["idler2_arm", "idler2_bracket"], head=(8.0, 0.01), nut=(1.2, 14, 8.0), kind="clinch")

# ---- 23. 01-01 05:45 코디네이터·생산기술 결정: 아이들러 없앰, 모터를 비틀림 스프링 흔들 판에 달아 모터 풀리로 장력 (양 방향 같음, 거꾸로 상한 필요 없음)
#   명목 T0 약 195 N (감김 약 111°, 한도 비 5.5 의 1.5배 여유, 센 모터 1.92 N·m 줄 힘 차 200 N, 스프링 -10 %·늘어남), 모터 축 힘 약 320 N
#   경첩 HM (478, 62) 축 y, 모터 중심까지 약 79 mm, 움직임 -7 ~ +20 mm (벨트 공차 ±0.5 % + 늘어남 1 %) = 약 -5° ~ +15°
if not _IDLER_ON:
    for _n in ("idler_arm", "idler_stop_pin", "idler_torsion_spring"):
        PARTS.pop(_n, None)
    # 안 (다): 지금 아이들러 자리에 고정 뒤면 풀리 Ø50 (운전 중 안 움직임), 받침은 모터 경첩과 다른 부품으로 받침판에 따로 (법률 53-5)
    PARTS["idler_pulley"]["process"] = "표준품 고정 뒤면 풀리 Ø50 (PA66 대전 방지, 6001ZZ; 01-01 안 다: 벨트를 모듈 둘레로 꺾고 모터 감김 약 181°)"
    add("defl_pulley_bracket", union(box(IDL[0] - 22, IDL[0] + 22, 378.0, 381.0, IDL[1] - 22, IDL[1] + 22), ycyl(12, 364.0, 378.0, *IDL)), SPCC + " 3.0 + 축 Ø12 용접 + 클린치 너트 M5 둘 (S-M5-2)", "고정 풀리 받침 (받침판 앞면에 붙여 뒤에서 M5x8 둘, 받침판은 둥근 구멍 Ø5.5 + 자리 턱 하나; 모터 판과 따로, 운전 중 안 움직임)", 7, nohole=True)
    _J[:] = [j for j in _J if j["name"] not in ("bolt_idler_pivot", "pin_idler_pivot")]
    HM = (575.0, 140.0)
    _pl = union(box(487.0, 556.0, 378.0, 381.0, 72.0, 168.0), box(550.0, 575.0, 378.0, 381.0, 128.0, 152.0), ycyl(24, 378.0, 381.0, *HM)).cut(ycyl(22.0, 377.0, 382.0, *MOT)).cut(ycyl(8.4, 377.0, 382.0, *HM))
    add("motor_swing_plate", _pl.clean(), SPCC + " 3.0", LASER + " (모터 앞 흔들 판: 경첩 + 모터 나사 넷, 벨트 걸기·운송 핀 구멍 Ø6)", 1.4, nohole=True,
        note="01-01: 모터 + 판 약 2.6 kg 이 경첩으로 돎. 벨트 두 줄 강성 때문에 고유 진동 약 17 Hz (모터 10~30 Hz 안) -> 마찰·고무 댐퍼 motor_swing_damper. 벨트 끊김 멈춤 = 받침판 접힘 + 고무")
    for _k in range(4):
        _a = math.radians(45 + 90 * _k)
        _pl = _pl.cut(ycyl(5.5, 377.0, 382.0, MOT[0] + 30 * math.cos(_a), MOT[1] + 30 * math.sin(_a)))
    PARTS["motor_swing_plate"]["shape"] = _pl.clean()
    # 받침판: 모터 나사 넷·축 자리를 경첩 둘레 호 슬롯으로 (-6° ~ +16°)
    _db = PARTS["drive_bracket"]["shape"]
    for _t in [x * 0.5 for x in range(-32, 33)]:
        _c, _s = math.cos(math.radians(_t)), math.sin(math.radians(_t))
        _rt = lambda p: (HM[0] + (p[0] - HM[0]) * _c - (p[1] - HM[1]) * _s, HM[1] + (p[0] - HM[0]) * _s + (p[1] - HM[1]) * _c)
        if -14.0 <= _t <= 14.0:
            _db = _db.cut(ycyl(30.0, DRV_Y[0] - 1, DRV_Y[1] + 1, *_rt(MOT)))
        for _k in range(4):
            _a = math.radians(45 + 90 * _k)
            _db = _db.cut(ycyl(10.5, DRV_Y[0] - 1, DRV_Y[1] + 1, *_rt((MOT[0] + 30 * math.cos(_a), MOT[1] + 30 * math.sin(_a)))))
    PARTS["drive_bracket"]["shape"] = _db.cut(ycyl(8.4, DRV_Y[0] - 1, DRV_Y[1] + 1, *HM)).clean()
    # 모터 나사: 흔들 판 앞에서, 받침판 슬롯 안은 어깨 칼라 (Ø10, 길이 3.2) 가 지나 받침판을 조이지 않음
    for _jj in _J:
        if _jj["name"].startswith("scr_mot_"):
            _p = _jj["p"]; _jj["p"] = (_p[0], 378.0, _p[2]); _jj["L"] = 12; _jj["clamps"] = ["motor_swing_plate"]
            _jj["spec"] = "M5x12 T25 + 어깨 칼라 Ø10 x 3.2 (받침판 호 슬롯 안, 받침판은 안 조임; 01-01 모터 흔들 판)"
    for _k in range(4):
        _a = math.radians(45 + 90 * _k)
        add(f"motor_swing_collar_{_k+1}", ytube(10.0, 5.5, 381.0, 384.9, MOT[0] + 30 * math.cos(_a), MOT[1] + 30 * math.sin(_a)), "강 (아연 도금)", "어깨 칼라", 1.4, kind="cots", nohole=True)
    joint("pin_motor_swing", "경첩 축 Ø8 (흔들 판에 코킹) + 받침판 청동 소결 부시 L8 + 와셔·E링 뒤에서 (01-01 모터 흔들 판)", (HM[0], 378.0, HM[1]), (0, 1, 0), 8, 45, 1.4,
          clamps=["motor_swing_plate", "drive_bracket"], head=(8.0, 0.01), nut=(1.2, 14, 44.0), kind="clinch")
    add("motor_swing_spring", ytube(38.0, 25.0, 522.0, 584.0, *HM), "강선 Ø6.5 (인장 세기 1,560 MPa 이상), 바깥 38, 8.5바퀴 (률 약 21 N·m/rad; 9바퀴는 감기면 66.4 > 자리 66)", "비틀림 스프링 (11:2x 생산기술·인증 226 정함: 돌림힘 +13° 17.7 / 0° 22.6 / -13° 27.4 N·m = T0 207 / 236 / 268 N, 축 힘 최대 536 N (시험 850 N), 지레 42.8 / 47.9 / 51.2 mm (생산기술·인증 값), 핀 자리 약 1,227 MPa; 심봉 = 핀 Ø12 + 통 Ø23; 고정 다리는 뒤 끝에서 아래로 45, 움직이는 다리는 앞 끝에서 왼쪽으로 45; 멈춤 = 고무 고리가 받침판 호 슬롯 끝 ±14.5°; 양의 각 = 앞에서 보아 반시계 = 벨트 길어짐)", 1.4, kind="cots", nohole=True)
    add("motor_swing_damper", union(box(488.0, 498.0, 381.0, 381.9, 152.0, 166.0)), "EPDM 마찰 패드 + 판 스프링", "흔들 판 마찰 댐퍼 (도면: 패드는 흔들 판에 붙임. 09:3x: 판 왼쪽 위 (x488~498 z152~166) ~ 받침판 사이, 칼라·멈춤 고리와 떨어짐; 사양 = 감쇠비 0.15 이상 (전장·인증 224: 고유 진동 약 18 Hz 가 정속 21.4 Hz 에 가까움); 모터 몸통은 받침판과 0.5 띄워 마찰은 여기서만)", 1.4, kind="cots", nohole=True)
    # 뒤 받침대 = 같은 축의 흔들 고리 (바닥판에 나사로 고정하지 않음)
    _J[:] = [j for j in _J if not j["name"].startswith("scr_cradle_")]
    PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].cut(box(440.0, 620.0, 470.0, 560.0, 15.0, 44.0)).fuse(ycyl(24, 488.0 + _MD, 490.0 + _MD, *HM).fuse(box(HM[0] - 14.0, HM[0], 488.0 + _MD, 490.0 + _MD, HM[1] - 12, HM[1] + 12))).cut(ycyl(12.4, 480, 530, *HM))
    PARTS["drum_motor_cradle"]["note"] = PARTS["drum_motor_cradle"].get("note", "") + " | 01-01: 뒤 흔들 고리 (앞 경첩과 같은 축, 바닥판 뒤 기둥 motor_swing_post 의 축에 걸림)"
    add("motor_swing_post", union(box(HM[0] - 10, HM[0] + 10, 490.0 + _MD, 493.0 + _MD, 21.2, HM[1] + 12), box(HM[0] - 10, HM[0] + 9.0, 470.0 + _MD, 591.0, 21.2, 24.2), box(HM[0] - 4.0, HM[0] + 10, 588.0, 591.0, 21.2, HM[1] + 12), box(HM[0] + 8.0, HM[0] + 12.7, 582.0, 588.0, 92.0, 112.0)).cut(ycyl(12.4, 480, 600, *HM)), SPCC + " 3.0", "레이저 + 절곡 ㄷ 자 (11:2x 생산기술: 앞 벽 y515~518 + 바닥 + 뒤 벽 y588~591 x571~585 에 핀 Ø12 양쪽 받침, 고정 다리 멈춤 혀; 바닥판에 용접 너트 M5 둘)", 1.4, nohole=True)
    PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].cut(PARTS["hp_pallet"]["shape"]).clean()
    add("motor_swing_pin_rear", union(ycyl(12.0, 511.0, 591.5, *HM), ytube(23.0, 12.2, 524.0, 588.0, *HM)), "강 핀 Ø12 + 통 Ø23 (심봉, 뒤 벽에 고정)", "뒤 경첩 축 Ø12 + 스프링 심봉 통 Ø23 + E링 (11:2x 생산기술: 심봉이 없으면 코일이 옆판으로 밀림)", 1.4, kind="cots", nohole=True)
if not _IDLER_ON:
    # ---- 25. 01-01 08:0x 법률 57절: 풀리 받침을 받침판 앞면 (y382) 에 붙임 (1.0 틈 없앰), M5 둘 뒤에서, 둥근 구멍 + 자리 턱; 스프링 두 다리; 멈춤 = 고무 고리가 받침판 호 슬롯 끝에 닿음
    from core import _jholes as _jh
    _dpb = union(box(IDL[0] - 22, IDL[0] + 22, 379.0, 382.0, 270.0, IDL[1] + 22), box(478.0, 558.0, 379.0, 382.0, 274.0, 290.0), ycyl(12, 364.0, 379.0, *IDL))
    PARTS["defl_pulley_bracket"]["shape"] = _dpb
    PARTS["defl_pulley_bracket"]["process"] = "고정 풀리 받침 (08:2x 생산기술·법률 57-5: 받침판 앞면에 붙여 뒤에서 M5x6 둘, 3.0 판 M5 탭, 3.0 ±0.3 N·m. 조립 = 오른쪽 (550, 282) 에 느슨히 달아 25° 내린 채 드럼을 넣고 올려 왼쪽 (482, 282) 을 잠금; 두 구멍 모두 받침판 둥근 구멍, 왼쪽은 한 자리뿐, 스프링·고무 없음, 두 나사 잠근 채로만 운전; 모터 판과 따로)"
    for _nm, _x in (("R", 550.0), ("L", 486.0)):
        joint(f"scr_defl_{_nm}", "M5x6 플랜지 나사 T25, 받침판 뒤에서 (y385) 풀리 받침 3.0 판 M5 탭으로 (물림 3.0), 3.0 ±0.3 N·m + 나사 고정제 (법률 57-5: 두 나사 모두 잠근 채로만 운전)",
              (_x, 385.0, 282.0), (0, -1, 0), 5, 6, 14, thread_into="defl_pulley_bracket", clamps=["drive_bracket"], head=(11.0, 3.0))
        _J[-1]["eng_basis"] = ("풀리 받침 3.0 판 M5 탭 (01-01 생산기술)", 3.0)
    _keep = list(_J); _J[:] = [j for j in _keep if j["name"].startswith("scr_defl_")]
    for _pn in ("drive_bracket", "defl_pulley_bracket"):
        _sh = PARTS[_pn]["shape"]
        for (_a0, _a1, _dd) in _jh(_pn):
            _sh = _sh.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
        PARTS[_pn]["shape"] = _sh
    _J[:] = _keep
    # 08:2x 생산기술: 벨트 걸 때 당기는 귀를 흔들 판 위로 (구멍 Ø6 (525, 240), 눈금 바늘은 귀 끝; 옛 (550, 246) 은 옆판에 부딪침), 받침판 창 x484~587 z228~256
    PARTS["motor_swing_plate"]["shape"] = PARTS["motor_swing_plate"]["shape"].fuse(box(513.0, 537.0, 378.0, 381.0, 160.0, 253.0)).fuse(box(537.0, 555.0, 378.0, 381.0, 232.0, 248.0)).cut(box(521.0, 529.0, 377.0, 382.0, 240.0, 248.0)).cut(ycyl(6.5, 377.0, 382.0, 549.0, 240.0)).clean()
    PARTS["drive_bracket"]["shape"] = PARTS["drive_bracket"]["shape"].cut(box(492.0, 566.0, DRV_Y[0] - 1, DRV_Y[1] + 1, 228.0, 256.0)).fuse(box(489.0, 492.0, DRV_Y[1], DRV_Y[1] + 10.0, 228.0, 256.0)).fuse(box(566.0, 569.0, DRV_Y[1], DRV_Y[1] + 10.0, 228.0, 256.0)).cut(ycyl(6.5, DRV_Y[0] - 1, DRV_Y[1] + 1, 575.0, 243.0)).clean()
    # 09:3x 생산기술: 창 x492~566 + 양쪽 살 뒤로 10 꺾음, 핀 구멍 Ø6.5 (575, 243) = 흔들 판 핀 구멍 (549, 240) 의 -14.5° 자리 (조립 핀 자리)
    PARTS["drive_bracket"]["shape"] = PARTS["drive_bracket"]["shape"].fuse(box(578.0, 584.0, DRV_Y[0], DRV_Y[1], 233.0, 253.0)).cut(ycyl(6.5, DRV_Y[0] - 1, DRV_Y[1] + 1, 575.0, 243.0)).clean()
    PARTS["aux_bracket"]["shape"] = PARTS["aux_bracket"]["shape"].cut(box(HM[0] - 10.5, HM[0] + 10.5, 560.0, 591.5, 15.0, 30.0)).clean()
    add("motor_swing_wire_guard", union(box(HM[0] - 23.5, HM[0] - 21.5, 529.5, 586.0, HM[1] - 32.0, HM[1] + 30.0), box(HM[0] - 23.5, HM[0] + 6.0, 529.5, 586.0, HM[1] - 32.0, HM[1] - 30.0), box(HM[0] - 23.5, HM[0] + 6.0, 586.0, 587.9, HM[1] - 32.0, HM[1] + 30.0)).cut(ycyl(24.5, 585.0, 589.0, *HM)), "PP V-0 2.0", "스프링 쪽 선 막이 ㄱ 자 (옆 + 스프링 밑, 코일과 2 mm 이상) + 뒤 막이 (보조 응축기 쪽, 인증 225-4·6·226-3; 뒤 기둥에 끼움)", 1.4, nohole=True)
    add("spine_edge_rubber", box(585.5, 588.5, 470.0, 560.0, 75.0, 77.0), "EPDM U자 고무 (모서리 보호)", "팔레트 등뼈 위 모서리 고무 (인증 224-4: 모터 선 고리 옆)", 1.4, kind="cots", nohole=True)
    PARTS["motor_earth_bracket"]["note"] = PARTS["motor_earth_bracket"].get("note", "") + " | 01-01 08:2x: 뒤 축 접지 받침은 모터 뒤면에 M4 로 붙어 모터와 함께 돎 (바닥판에 붙이지 않음), 받침 ~ 흔들 고리 접지점은 꼰 동선 고리 (흔들 범위 ±14.5° 에서 늘어짐 10 mm 이상)"
    # 멈춤: 흔들 판 앞 모터 축 둘레 강 고리 + EPDM 겉 (바깥 Ø27), 받침판 호 슬롯 Ø28 이 -14 ~ +14° 만 트여 끝에서 닿음 (약 ±14.5°; 양의 각 = 모터 왼쪽 아래 = 벨트 늘어남 받음, 01-01 08:1x 생산기술 부호 바로잡음)
    # 뒤 흔들 고리 아래를 비스듬히 잘라 +19.5° 멈춤에서 바닥판과 3 mm 이상 (08:1x 생산기술: +19.5° 에서 닿음)
    from core import xz_prism as _xzp
    PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].cut(_xzp([(430.0, 10.0), (620.0, 10.0), (620.0, 24.2 + 3.0), (HM[0], 24.2 + 3.5), (430.0, 24.2 + 3.5 + 0.36 * (HM[0] - 430.0))], 470.0, 560.0))
    # 08:4x: 경첩 (575, 140) 에서 +14.5° 때 뒤 고리 오른쪽 아래가 팔레트 등뼈 (x586) 에 닿음 -> 경첩 둘레 밖 오른쪽 아래를 깎음
    PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].cut(box(548.0, 600.0, 470.0, 560.0, 0.0, 118.0)).cut(box(566.0, 600.0, 470.0, 560.0, 0.0, 126.0)).clean()
    PARTS["drum_motor_cradle"].pop("check_shape", None)
    # 09:2x 전장: 위 깎기로 뒤 흔들 고리가 두 조각 (아래 x485~548, 경첩 x561~587) 으로 끊김 -> 비스듬한 띠로 이음 (깎은 자리 안, 팔레트 등뼈·바닥판과 떨어짐)
    PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].fuse(_xzp([(532.0, 78.0), (548.0, 78.0), (568.0, 120.0), (568.0, 140.0), (556.0, 140.0), (532.0, 100.0)], 513.0, 515.0)).clean()
    # 전장 11-9: 3상 선 모터 쪽 클립 혀 (490, z150), 뒤 기둥 선 고정 클립 받침 (576, z90); 접지 M4 용접 너트 (바닥판 x540 y540) 와 스프링 쪽 선 막이 (틈 약 9) 는 글로만
    PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].fuse(box(485.0, 495.0, 513.0, 530.0, 147.0, 153.0)).fuse(box(485.0, 495.0, 513.0, 515.0, 60.0, 153.0)).clean()
    # 10:4x 인증 225-1: 아래 조각과 띠가 아직 떨어져 있었음 (4.1 mm) -> 넓은 다리로 확실히 이음 (접지 나사 머리 (525, z93) 둘레 Ø14 비움)
    PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].fuse(_xzp([(495.0, 60.0), (548.0, 60.0), (568.0, 120.0), (568.0, 132.0), (555.0, 132.0), (495.0, 90.0)], 513.0, 515.0).cut(ycyl(14.0, 512.0, 516.0, 525.0, 93.0))).clean()
    PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].fuse(box(571.0, 581.0, 518.0, 533.0, 87.0, 93.0)).clean()
    PARTS["drum_motor_cradle"]["note"] = PARTS["drum_motor_cradle"].get("note", "") + " | 09:3x: 아래 조각과 경첩 조각을 띠로 이음 (축 힘이 앞·뒤 경첩으로 나뉨), 3상 선 클립 혀 (490, y530, z150). 전장 11-9: 접지 M4 용접 너트 (바닥판 x540 y540, 초록·노랑 AWG18 200 mm), 스프링 쪽 선 막이 (틈 약 9 mm) 는 다음 판 모양"
    add("motor_swing_stop_ring", ytube(29.0, 21.5, 381.0, 384.9, *MOT), "강 고리 안 21.5 바깥 26 (흔들 판에 용접) + EPDM 겉 1.5 (바깥 29, 쇼어 A 70)", "멈춤 고리: 받침판 호 슬롯 끝 = 멈춤 턱 둘 (±14.5°); 벨트 끊김·스프링 부러짐에도 모터가 이 안에서만 돎", 1.4, kind="cots", nohole=True)
    # 스프링 두 다리: 고정 다리는 뒤 기둥 오른쪽 면 (x575) 에 기댐, 움직이는 다리는 경첩 위 16 mm 에서 고리 받침 뒤 혀 를 -x 로 밀어 모터를 장력 쪽 (양의 각 = 왼쪽 아래) 으로
    add("motor_swing_spring_legs", union(_pipe([(HM[0] + 16.0, 580.0, HM[1] - 19.5), (HM[0] + 16.0, 580.0, HM[1] - 45.0)], 6.5), _pipe([(HM[0] - 22.0, 525.5, HM[1] + 16.0), (HM[0] - 45.0, 525.5, HM[1] + 16.0)], 6.5)),
        "스프링강 Ø6.5 (스프링 다리, 코일과 한 몸)", "비틀림 스프링 두 다리 (한 몸, 그림은 모양만)", 1.4, kind="cots", nohole=True)
    add("motor_swing_spring_tab", box(HM[0] - 48.0, HM[0] - 40.0, 515.0, 529.0, HM[1] + 4.0, HM[1] + 12.7), SPCC + " 2.0", "뒤 흔들 고리에 붙은 스프링 받이 혀 (점용접; 움직이는 다리가 중심에서 45 자리에서 위에서 누름)", 1.4, nohole=True)
# ---- 24. 01-01 인증 207-1: 고압 묶음에는 압축기·드럼 모터·송풍기 전원 선과 접지만. 드럼 홀·송풍 회전 신호 (24 V 급) 는 저압 묶음 harness_sensor 로 따로 (고압과 겉에서 겉 20 mm 이상)
PARTS["harness_drive"]["process"] = "고압 구동 묶음 (압축기·드럼 모터·송풍기 전원 310 V 급 + 보호 접지만; 01-01 인증 207-1: 센서·24 V 선은 harness_sensor 로 뺌). 전기함 앞벽 고압 그로밋 (114, z128) 에서 물빼기 고리 z108, x131~148 틈으로 내려감"
PARTS["rear_bulkhead"]["shape"] = PARTS["rear_bulkhead"]["shape"].cut(box(163.0, 177.0, 560.0, 592.0, 833.0, 850.0))
add("harness_sensor", _pipe([(60.0, 280.0, 151.0), (60.0, 280.0, 162.0), (40.0, 280.0, 162.0), (40.0, 35.0, 162.0), (40.0, 35.0, 660.0), (170.0, 35.0, 660.0), (170.0, 35.0, 840.0), (170.0, 592.0, 840.0), (505.0, 592.0, 840.0), (505.0, 596.0, 762.0)], 6.0),
    "-", "저압 센서 묶음 (드럼 홀 2선, 송풍 회전 신호 3선, 24 V 급; 01-01 인증 207-1). 전기함 위 -> 왼쪽 앞 (x40, y35) 으로 z660 까지 -> x170 으로 옮겨 윗판 밑 (z840) 으로 뒤까지 (뒤 칸막이 위 끝 홈 + 고무 부싱) -> 드럼 홀 커넥터. 송풍 회전 가지선은 fan 뒤에서 (모양 어림)", 21, kind="cots", nohole=True)
# x458 ~ 591.5 긁힘 막이 관 + 고정 클립 둘
add("harness_drive_sleeve2", _pipe([(458.5, 22.5, 32.0), (591.5, 22.5, 32.0)], 9.6, 8.0), "PA 주름관 V-0 (긁힘 막이, 벽 0.8)", "표준품 잘라 씀 (배선 공급사)", 21, kind="cots", nohole=True)
# 고정 클립은 있던 harness_drive_clip_1·2 (x458~591.5 안 둘) 가 긁힘 막이 관째 잡음
PARTS["harness_drive_sleeve2"]["check_shape"] = PARTS["harness_drive_sleeve2"]["shape"].cut(PARTS["harness_drive"]["shape"]).cut(PARTS["harness_drive_clip_1"]["shape"]).cut(PARTS["harness_drive_clip_2"]["shape"])
PARTS["ebox_lid"]["shape"] = PARTS["ebox_lid"]["shape"].cut(zcyl(8.5, 140.0, 170.0, 60.0, 280.0))

# 01-01 06:4x: 고압 묶음 z40 안은 압축기 방진 고무와 겹쳐 버림 (z84 그대로, 흔들 판을 x572 까지 줄여 떨어뜨림)

# ---- 26. 01-01 10:3x 보조 팬 왼쪽 34 mm (법률 58절 됨, 성능 조건부: 어긋난 길잡이 통, 코일 옆 틈 막음), 스프링 Ø6.5·9바퀴 y520~586 자리
#   팬 y563~588 그대로 (앞으로 옮기면 모듈 하우징 x440~472 y~545 와 겹침) -> 통 = 붙임판 y588~590 + 어긋난 벽 y590~600 의 10 mm 뿐 (성능이 말한 45° 벽은 안 나옴: 성능 재판정)
if not _IDLER_ON:
    _AFX = -34.0
    PARTS["aux_fan_120"]["shape"] = PARTS["aux_fan_120"]["shape"].translate(V(_AFX, 0, 0))
    _FC = (525.0 + _AFX, 135.0)
    # 11:1x 성능 안 (3): 둘레가 막힌 상자 통 (x429~570 z48~222 y588~598) + 코일 틀과 폼 2 mm (y598~600), 코일 왼쪽 (x431~478) 뒷벽 막음, 그 앞 돌림 날개 3장 (두께 1, 45°, x440·452·464, z55~215)
    from core import xy_prism as _xyp
    _duct = union(box(429.0, 570.0, 588.0, 590.0, 48.0, 222.0).cut(ycyl(114.0, 587.0, 591.0, *_FC)),
                  box(429.0, 431.0, 588.0, 598.0, 48.0, 222.0), box(568.0, 570.0, 588.0, 598.0, 48.0, 222.0),
                  box(429.0, 570.0, 588.0, 598.0, 48.0, 50.0), box(429.0, 570.0, 588.0, 598.0, 220.0, 222.0),
                  box(431.0, 478.0, 596.0, 598.0, 50.0, 220.0))
    # 11:55 성능 권고 A: 돌림 날개 셋은 뺌 (뒷벽에 붙어 막힌 주머니가 됐음). 대신 코일 왼쪽 막은 뒷벽 안쪽 면을 (x431, y590) ~ (x478, y596) 곧은 빗면 (약 7°), 빗면 끝 x478 = 코일 틀 왼쪽 끝 (턱 2 는 도면 R2)
    _duct = _duct.fuse(_xyp([(431.0, 590.0), (478.0, 596.0), (478.0, 598.0), (431.0, 598.0)], 50.0, 220.0))
    _duct = _duct.clean()
    add("aux_duct_foam", box(476.0, 570.0, 598.0, 600.0, 48.0, 222.0).cut(box(478.0, 568.0, 597.0, 601.0, 50.0, 220.0)), "폼 PE 닫힌 기포 2 mm (난연 HF-1)", "길잡이 통 ~ 코일 틀 폼 (새는 구멍 0, 성능 11:0x)", 1.8, kind="cots", nohole=True)
    PARTS["aux_fan_shroud"]["shape"] = _duct.cut(ycyl(12.4, 587.0, 592.0, *HM)).clean()
    PARTS["aux_fan_shroud"]["process"] = "사출 PP, 막힌 상자 길잡이 통 + 돌림 날개 3장 (01-01 11:1x 성능 안 3: 팬 (491, 135) -> 코일 앞면 x478~568 z50~220, 코일 왼쪽 뒷벽 막음, 코일 틀과 폼 2 mm; 시제품에서 코일 앞 좌우 3점 풍속 + 전체 풍량 90 % 이상 = 인증 조건; 바람은 뒤로만 = 법률 58절)"
    for _jj in _J:
        if _jj["name"].startswith("scr_auxfan_"):
            _p = _jj["p"]; _jj["p"] = (_p[0] + _AFX, _p[1], _p[2]); _jj["L"] = 24.0
    _keep = list(_J); _J[:] = [j for j in _keep if j["name"].startswith("scr_auxfan_")]
    _sh = PARTS["aux_fan_shroud"]["shape"]
    for (_a0, _a1, _dd) in _jh("aux_fan_shroud"):
        _sh = _sh.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
    PARTS["aux_fan_shroud"]["shape"] = _sh
    _J[:] = _keep

# ---- 27. 01-01 11:4x 인증 225-5 덩이 수 검사에서 찾은 것: 떠 있는 판금 턱·걸이를 판에 잇고, 자르다 남은 부스러기 (부피 20 mm³ 아래) 를 지움
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].fuse(box(157.0, 159.0, 0.0, 4.2, 49.0, 238.0)).fuse(box(441.0, 443.0, 0.0, 4.2, 49.0, 238.0)).clean()
for _hx in (246.2, 352.2):
    PARTS["top_panel"]["shape"] = PARTS["top_panel"]["shape"].fuse(box(_hx, _hx + 7.0, 646.5, 647.3, 830.0, 833.8)).clean()
for _n in ("side_panel_L", "hp_module_lower"):
    _ss = [q for q in PARTS[_n]["shape"].Solids() if q.Volume() > 20.0]
    PARTS[_n]["shape"] = _ss[0] if len(_ss) == 1 else cq.Compound.makeCompound(_ss)

# ---- 28. 01-01 11:5x 법률 65절: (1) 스프링 받이 혀가 흔들 고리와 20 mm 떠 있었음 -> 고리 판 (y513~515) 에서 혀 밑까지 잇는 살 (같은 2.0 판, 레이저 한 몸); (3) 흔들 고리 (y513~515) 와 뒤 기둥 앞벽이 맞닿아 비빔 -> 앞벽을 y515.5 부터, 그 사이 POM 와셔 0.5
PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].fuse(box(HM[0] - 48.0, HM[0] - 13.0, 513.0, 515.0, HM[1] + 4.0, HM[1] + 12.7)).clean()
PARTS["drum_motor_cradle"]["note"] = PARTS["drum_motor_cradle"].get("note", "") + " | 11:5x 법률 65: 스프링 받이 혀 자리까지 살 (x527~562 z144~152.7) 이음, 혀는 그 위 y515 에 점용접"
PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].cut(box(HM[0] - 11.0, HM[0] + 11.0, 514.0, 515.5, 20.0, HM[1] + 13.0)).clean()
add("motor_swing_washer", ytube(24.0, 12.2, 515.0, 515.5, *HM), "POM 와셔 0.5 (바깥 24, 안 12.2)", "흔들 고리 ~ 뒤 기둥 앞벽 사이 미끄럼 와셔 (법률 65-3: 쇠끼리 비빔 없앰)", 1.4, kind="cots", nohole=True)
# (4) 옛 아이들러 이름: 지금 풀리는 고정 뒤면 풀리 -> defl_pulley
PARTS["defl_pulley"] = PARTS.pop("idler_pulley")

# ---- 29. 01-01 12:0x 여덟째 판: 생산기술 일곱째 판 판정 (mfg/check/belt/README.md 12:0x) + 인증 231 + 법률 65
from core import zcyl as _zc
# (a) 스프링 받이 혀: 점용접 2.0 대신 뒤 고리 판에서 접어 낸 살 3.0 x 높이 12 (x531~534, 움직이는 다리 바로 밑)
PARTS.pop("motor_swing_spring_tab", None)
PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].fuse(box(HM[0] - 48.0, HM[0] - 13.0, 513.0, 515.0, HM[1] + 0.7, HM[1] + 12.7)).fuse(box(HM[0] - 44.0, HM[0] - 41.0, 515.0, 529.0, HM[1] + 0.7, HM[1] + 12.7)).clean()
PARTS["drum_motor_cradle"]["note"] += " | 12:0x 생산기술 7: 스프링 받이 혀 = 고리 판에서 접은 살 3.0 x 높이 12 (x531~534 y515~529 z140.7~152.7; 고리 판 2.0 과 두께가 다름 -> 혀 자리만 3.0 덧판 용접인지 판 전체 3.0 인지 생산기술 확인)"
# (b) 뒤 기둥: 뒤 벽 양쪽을 앞으로 20 꺾음, 발을 x520 까지, 다리 부러짐 막이 판, 바닥 M5 + DIN 929 넷
_post = PARTS["motor_swing_post"]["shape"].fuse(box(571.0, 574.0, 568.0, 588.0, 21.2, 105.0)).fuse(box(582.0, 585.0, 568.0, 588.0, 21.2, 112.0))
_post = _post.fuse(box(520.0, 565.0, 515.0, 580.0, 21.2, 24.2)).fuse(box(585.0, 597.0, 574.0, 588.0, 93.5, 95.0))
PARTS["motor_swing_post"]["shape"] = _post.cut(PARTS["hp_pallet"]["shape"]).clean()
PARTS["motor_swing_post"]["note"] = PARTS["motor_swing_post"].get("note", "") + " | 12:0x 생산기술 3·4: 뒤 벽 양쪽 20 앞으로 꺾음 (x571~574 z~105, x582~585 z~112, 약 44 MPa), 발 x520~565 y515~580 + 바닥 M5 넷 (DIN 929 기둥 위), 인증 231: 고정 다리가 부러져도 고압 묶음에 안 닿게 막이 판 (x585~597 y574~588 z93.5~95; 고정 다리 끝을 z95 -> z100 으로 줄여 판과 1.75)"
PARTS["aux_bracket"]["shape"] = PARTS["aux_bracket"]["shape"].cut(PARTS["motor_swing_post"]["shape"]).clean()
add("motor_post_link", box(540.0, 580.0, 386.0, 515.0, 24.2, 27.2), SPCC + " 3.0", LASER + " (받침판 발 ~ 뒤 기둥 발 이음 판: 공급사가 미리 감은 묶음으로 낼 때 28 N·m 를 받침판까지, 생산기술 12:0x 5)", 1.4, nohole=True)
_newj = []
for (_x, _y, _lk) in ((527.0, 540.0, False), (527.0, 572.0, False), (578.0, 550.0, False), (577.0, 505.0, True)):
    _top = 27.2 if _lk else 24.2
    add(f"post_weldnut_{int(_x)}_{int(_y)}", _zc(11.0, _top, _top + 4.0, _x, _y).cut(_zc(4.2, _top - 1, _top + 5, _x, _y)), "강 DIN 929 M5 용접 너트 h4", "표준품 (" + ("이음 판" if _lk else "기둥 발") + " 위에 점용접)", 1.4, kind="cots", nohole=True)
    joint(f"scr_post_{int(_x)}_{int(_y)}", "M5x" + ("12" if _lk else "8") + " T25 밑에서 (바닥판 -> " + ("기둥 발 -> 이음 판" if _lk else "기둥 발") + " -> DIN 929), 4.5 ±0.5 N·m (생산기술 12:0x 4: 한쪽 약 620 N)",
          (_x, _y, 20.0), (0, 0, 1), 5, 11.0 if _lk else 8.0, 1.4, thread_into=f"post_weldnut_{int(_x)}_{int(_y)}", clamps=["base_pan", "motor_swing_post"] + (["motor_post_link"] if _lk else []))
    _newj.append(_J[-1]["name"])
for _jj in _J:
    if _jj["name"] == "scr_drv_570":
        _jj["p"] = (570.0, 396.0, 27.2); _jj["L"] = 10.0; _jj["clamps"] = ["motor_post_link", "drive_bracket"]; _jj["spec"] = "M5x10 나사 (이음 판 + 받침판 발 -> 바닥판 웰드너트; 12:0x 7 -> 10)"
joint("scr_drv_550", "M5x10 나사 (이음 판 + 받침판 발 -> 바닥판 웰드너트, 12:0x 이음 판 둘째)", (550.0, 396.0, 27.2), (0, 0, -1), 5, 10.0, 1.4, thread_into="base_pan", clamps=["motor_post_link", "drive_bracket"])
_newj += ["scr_drv_570", "scr_drv_550"]
# (c) 선 막이: 옆을 x553~554.5 (팬 틀과 2.0, 코일과 1.5), 앞 끝 y531 (움직이는 다리와 2.25)
PARTS.pop("motor_swing_wire_guard")
add("motor_swing_wire_guard", union(box(HM[0] - 22.0, HM[0] - 20.5, 531.0, 586.0, HM[1] - 32.0, HM[1] + 30.0), box(HM[0] - 22.0, HM[0] + 6.0, 531.0, 586.0, HM[1] - 32.0, HM[1] - 30.0), box(HM[0] - 22.0, HM[0] + 6.0, 586.0, 587.9, HM[1] - 32.0, HM[1] + 30.0)).cut(ycyl(24.5, 585.0, 589.0, *HM)),
    "PP V-0 옆 1.5 / 밑·뒤 2.0", "스프링 쪽 선 막이 ㄱ 자 + 뒤 막이 (12:0x: 팬 틀 2.0, 움직이는 다리 2.25, 코일 1.5; 뒤 기둥에 끼움)", 1.4, nohole=True)
# (d) 고압 묶음: 기둥 옆 구간을 z84 -> z70 으로 내림 (기둥 쇠 모서리·다리 끝에서 멀리) + 긁힘 막이 관 + 기둥 오른 살에 P 클립
# 묶음 길은 그대로 (z84, 팔레트 등뼈 z75 + 모서리 고무 위; z70 으로 내리면 등뼈와 겹침). 기둥 옆 구간 긁힘 막이 관 + P 클립
PARTS["harness_drive"]["note"] = PARTS["harness_drive"].get("note", "") + " | 12:0x 인증 231: 뒤 기둥 옆 (y466~588) 긁힘 막이 관 + P 클립 (기둥 오른 살), 고정 다리 끝 z100 + 막이 판 z93.5~95"
add("harness_drive_sleeve3", _pipe([(591.5, 466.0, 84.0), (591.5, 588.0, 84.0)], 9.6, 8.0), "PA 주름관 V-0 (긁힘 막이, 벽 0.8)", "표준품 잘라 씀 (배선 공급사; 뒤 기둥 옆 구간)", 21, kind="cots", nohole=True)
PARTS["harness_drive_sleeve3"]["check_shape"] = PARTS["harness_drive_sleeve3"]["shape"].cut(PARTS["harness_drive"]["shape"])
add("harness_drive_pclip", union(ytube(12.0, 9.6, 569.0, 575.0, 591.5, 84.0), box(585.0, 586.0, 569.0, 575.0, 80.0, 88.0)), "PA66 V-0", "표준품 P 클립 (뒤 기둥 오른 살 x585 면에 끼움, 관째 잡음)", 21, kind="cots", nohole=True)
PARTS["harness_drive_pclip"]["check_shape"] = PARTS["harness_drive_pclip"]["shape"].cut(PARTS["harness_drive_sleeve3"]["shape"])
# (e) 보조 팬 통: 핀 둘레를 반지름 7.5 로 비켜 막힌 벽 (핀 반쯤 걸린 구멍 없앰), 금형 두 쪽 (앞판 평판 + 상자), 팬 나사 넷 (스냅 대신), 폼 자유 두께 4
_sh = PARTS["aux_fan_shroud"]["shape"].cut(ycyl(15.0, 587.0, 599.0, *HM)).fuse(ytube(19.0, 15.0, 588.0, 598.0, *HM).intersect(box(560.0, 570.0, 588.0, 598.0, 120.0, 160.0))).clean()
_AFS = [(_FC[0] + _sx * 52.5, _FC[1] + _sz * 52.5) for _sx in (-1, 1) for _sz in (-1, 1)]
_bos = union(*[ycyl(9.0, 589.9, 596.0, _x, _z) for (_x, _z) in _AFS])
_cutf = box(420.0, 580.0, 586.0, 590.0, 40.0, 230.0)
PARTS["aux_fan_shroud"]["shape"] = _sh.intersect(_cutf).fuse(_bos).clean()
PARTS["aux_fan_shroud"]["process"] = "사출 PP 2.0 앞판 평판 (구멍 Ø114) + 나사 보스 넷 Ø9 (12:0x 생산기술: 통은 두 쪽, 스냅 넷 + 팬 나사 넷이 함께 누름)"
add("aux_fan_duct_box", _sh.cut(_cutf).cut(union(*[ycyl(9.4, 589.0, 597.0, _x, _z) for (_x, _z) in _AFS])).clean(), "PP 2.0", "사출 상자 (기운 뒷벽 x431 y590 -> x478 y596 약 7°, 옆벽·위아래·뒷벽; 앞으로 뺌; 핀 둘레 반지름 7.5 막힌 벽; 빗면 끝 턱 2 는 R2)", 1.8, nohole=True)
_J[:] = [j for j in _J if not j["name"].startswith("scr_auxfan_")]
for (_x, _z) in _AFS:
    joint(f"scr_afan_{int(_x)}_{int(_z)}", "PT 4x32 (팬 틀 25 관통 -> 통 앞판 2 + 보스 Ø9, 12:0x 생산기술: 나사 넷)", (_x, 563.0, _z), (0, 1, 0), 4, 32.0, 1.8, thread_into="aux_fan_shroud", clamps=["aux_fan_120"])
    _J[-1]["eng_basis"] = ("PP 보스 Ø9 PT4 물림 6 (앞판 2 + 보스 4)", 6.0); _newj.append(_J[-1]["name"])
PARTS["aux_duct_foam"]["material"] = "폼 PE 닫힌 기포, 자유 두께 4 (끼우면 2, 50 % 눌림; 난연 HF-1)"
# (f) 모세관 덮개: 모듈 윗판의 떠 있던 나사 기둥만 지움 (덮개 자리는 30절: 받침판 위로 내림)
PARTS["hp_module_upper"]["shape"] = sorted(PARTS["hp_module_upper"]["shape"].Solids(), key=lambda q: -q.Volume())[0]
# 새 이음만 골라 구멍을 뚫고 되돌림
_keep = list(_J); _J[:] = [j for j in _keep if j["name"] in _newj]
for _n in ("base_pan", "motor_swing_post", "motor_post_link", "drive_bracket", "aux_fan_shroud", "aux_fan_120"):
    _s = PARTS[_n]["shape"]
    for (_a0, _a1, _dd) in _jh(_n):
        _s = _s.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
    PARTS[_n]["shape"] = _s
_J[:] = _keep
PARTS["motor_swing_spring_legs"]["shape"] = union(_pipe([(HM[0] + 16.0, 580.0, HM[1] - 19.5), (HM[0] + 16.0, 580.0, HM[1] - 40.0)], 6.5), _pipe([(HM[0] - 22.0, 525.5, HM[1] + 16.0), (HM[0] - 45.0, 525.5, HM[1] + 16.0)], 6.5))
PARTS["motor_swing_spring_legs"]["note"] = PARTS["motor_swing_spring_legs"].get("note", "") + " | 12:0x: 고정 다리 끝 z95 -> z100 (중심에서 40; 다리 부러짐 막이 판과 고압 묶음 자리 때문), 멈춤 혀 힘 약 620 -> 700 N 은 생산기술 다시 셈"

# ---- 30. 01-01 13:0x 모세관 코일·덮개를 내려 모듈 받침판에 세움 (생산기술 "모세관 덮개 자리 고침" 13:0x, 인증 232·233, 성능 12:3x·12:5x)
from core import ztube as _zt
_SEC = "SECC 전기 아연 도금 강판"
_DZC = 43.0 - 257.0
PARTS["capillary_cap"]["shape"] = PARTS["capillary_cap"]["shape"].translate(V(0, 0, _DZC)).cut(box(470.0, 560.0, 270.0, 293.0, 30.0, 100.0))
_CR, _CZ0, _CZ1, _CA0, _CA1, _CNT = 24.0, 52.0, 86.0, 211.0, 331.7, 8.335
_pt = lambda a, r, z: (515.0 + r * math.cos(math.radians(a)), 320.0 + r * math.sin(math.radians(a)), z)
_top = _pt(_CA1, _CR, _CZ1); _bot = _pt(_CA0, _CR, _CZ0)
# 드라이어 14 앞으로 (인증 233-4: 드라이어 쪽 관 ~ 벨트 20 넘김; 생산기술 마지막 치수 y233~328)
_DRY = (560.0, 328.0, 296.0)
PARTS["filter_drier"]["shape"] = cyl_axis(19, _DRY, (560.0, 233.0, 296.0))
PARTS["filter_drier"]["note"] = PARTS["filter_drier"].get("note", "") + " | 13:0x: 14 앞으로 (y233~328; 인증 233-4)"
PARTS["pipe_liquid"]["shape"] = _pipe([(CO_OUT[0], CO_OUT[1], TOPZ), (CO_OUT[0], CO_OUT[1], 276), (460.0, CO_OUT[1], 276), (548.0, 215.5, 276), (560.0, 215.5, 276), (560.0, 215.5, 296), (560.0, 233.0, 296)], 4.76, 3.26)
PARTS["pipe_liquid"]["note"] = PARTS["pipe_liquid"].get("note", "") + " | 13:0x 생산기술: 가로 구간 비스듬히 (460, 229.5) -> (548, 215.5) z276, 드라이어 입구 y233"
add("ntc_cond_out_wire", _pipe([(436.8, CO_OUT[1], 278.0), (436.8, CO_OUT[1], 281.0), (420.0, CO_OUT[1], 281.0), (420.0, CO_OUT[1], 258.0)], 2.0), "-", "응축기 출구 NTC 선 (인증 234: 액관에서 비켜 -x 로 빼서 모듈 윗면 묶음 자리에)", 10, kind="cots", nohole=True)
add("ntc_cond_out_tie", box(416.0, 424.0, CO_OUT[1] - 4.0, CO_OUT[1] + 4.0, 256.0, 260.0), "PA66 V-0", "선 묶음 받침 (모듈 윗면 접착 받침 + 묶음 끈)", 10, kind="cots", nohole=True)
PARTS["ntc_cond_out_tie"]["check_shape"] = PARTS["ntc_cond_out_tie"]["shape"].cut(PARTS["ntc_cond_out_wire"]["shape"])
PARTS["ntc_cond_out_wire"]["check_shape"] = PARTS["ntc_cond_out_wire"]["shape"].cut(PARTS["ntc_cond_out"]["shape"])
_hx2 = cq.Wire.makeHelix(pitch=(_CZ1 - _CZ0) / _CNT, height=_CZ1 - _CZ0, radius=_CR, center=V(515.0, 320.0, _CZ0))
_hs2 = cq.Solid.sweep(cq.Wire.makeCircle(1.0, V(515.0 + _CR, 320.0, _CZ0), V(0, 1, 0)), [], _hx2, isFrenet=True).rotate(V(515, 320, 0), V(515, 320, 1), _CA0)
_DLP = [_DRY, (560.0, 342.0, 296.0), (541.0, 306.0, 262.0), (541.0, 306.0, 91.0), (_top[0], _top[1], 91.0), _top]
_dl = _pipe(_DLP, 2.0)
_ev = (485.0, 302.0, _CZ0)
_EVL = [_bot, _ev, (485.0, 302.0, 240.0), (468.0, 246.0, 246.0), (458.0, 216.0, 262.0), (442.0, 198.0, 270.0), (EV_IN[0], EV_IN[1], 270.0), (EV_IN[0], EV_IN[1], TOPZ)]
_el = _pipe(_EVL, 2.0)
PARTS["capillary_tube"]["shape"] = _dl.fuse(_el, tol=0.01).fuse(_hs2, tol=0.01).clean()
PARTS["capillary_tube"]["note"] = PARTS["capillary_tube"].get("note", "") + f" | 13:0x: 코일 가운데 (515, 320) r24 z52~86 {_CNT:.2f}바퀴 (아래 끝 211° = 증발기 쪽, 위 끝 332° = 드라이어 쪽). 드라이어 z296 -> (541, 306) 으로 줄곧 내려감 (성능 2), 증발기 쪽 다리만 올라감 (485, 302) -> z240 -> (468, 246, 246) -> (458, 216, 262) -> (442, 198, 270) -> 입구. 도면 굽힘 R10 이상·꺾임 0·찌그러짐 10 % 이하 (CAD 는 꺾은 선), 집게 구간마다 2~3 mm 느슨하게"
PARTS["capillary_cap"]["shape"] = PARTS["capillary_cap"]["shape"].cut(_pipe(_DLP[2:], 3.2)).clean()
PARTS["capillary_cap"]["material"] = "유리섬유 수지 (PA66-GF30 등), 더울 때 탄성률 4,500 MPa 이상, V-2 이상, PP 불가 (인증 232-6)"
PARTS["capillary_cap"]["process"] = "사출, 코일 땜·누설 검사·폼 뒤 위에서 씌움, 가운데 M4x12 하나 (모자 받침 용접 너트); 아래 트임, 모서리 R (20 N 위·옆), 갓 앞은 y293 에서 곧게 자름, 갓 홈 = 드라이어 쪽 다리 집게"
PARTS["capillary_cap"]["note"] = PARTS["capillary_cap"].get("note", "") + " | 13:0x: z43~92, 갓 y293 자름. 생산기술 gmsh (바닥판 휨 포함, M5 셋, 집게 기둥 포함): 첫 봉우리 132 Hz (선 123)"
# 폼: 코일을 나온 뒤 ~ 증발기 입구 이음 앞 10 까지 한 줄, 집게 자리만 맨 관 10 (인증 233-1)
def _sub(P, s0, s1):
    out, acc = [], 0.0
    for i in range(len(P) - 1):
        a, b = V(*P[i]), V(*P[i + 1]); L = (b - a).Length
        lo, hi = max(s0, acc), min(s1, acc + L)
        if hi > lo:
            pa = a + (b - a) * ((lo - acc) / L); pb = a + (b - a) * ((hi - acc) / L)
            if not out: out.append(pa.toTuple())
            out.append(pb.toTuple())
        acc += L
    return out, acc
_FP = _EVL[1:]
_, _LT = _sub(_FP, 0, 1e9)
_sbar = (196.0 - _CZ0); _scor = _sbar + (240.0 - 196.0) + math.dist((485.0, 302.0, 240.0), (468.0, 246.0, 246.0))
_win = [(-10.0, 0.0), (_sbar - 5.0, _sbar + 5.0), (_scor - 5.0, _scor + 5.0), (_LT - 10.0, _LT + 10.0)]
_fs = []
for (a0, a1), (b0, b1) in zip(_win[:-1], _win[1:]):
    _pp, _ = _sub(_FP, max(a1, 8.0), b0)
    if len(_pp) >= 2: _fs.append(_pipe(_pp, 14.0, 2.0))
add("capillary_foam", union(*_fs), "EPDM 닫힌 셀 폼 관 두께 6, 난연 HBF 이상, 이음은 겹쳐 붙이고 테이프", "증발기 쪽 찬 다리 보온 (성능 12:5x: 한 줄, 집게 자리만 맨 관 10 이하, 양옆 폼 바짝; 입구 센서 자리도 덮음)", 10, kind="cots", nohole=True)
PARTS["capillary_foam"]["check_shape"] = PARTS["capillary_foam"]["shape"].cut(_el).cut(PARTS["ntc_evap_in"]["shape"])
PARTS["capillary_foam"]["note"] = "덮개 안 코일 아래 반 바퀴는 CAD 에 폼 없음 (감은 줄 간격 4 라 Ø14 폼 자리 없음) -> 생산기술·성능 확인"
PARTS["capillary_cap"]["shape"] = PARTS["capillary_cap"]["shape"].cut(_pipe([(485.0, 302.0, 80.0), (485.0, 302.0, 100.0)], 14.5)).clean()
# 집게: 받침판에 세운 강판 ㄷ 기둥 + 수지 막대 (z192~200, 두 다리 맨 관), 윗하우징 모서리 (468, 246) 한 몸 집게
add("cap_clip_post", union(box(505.0, 521.0, 286.5, 288.0, 23.2, 200.0), box(505.0, 506.5, 278.0, 288.0, 23.2, 200.0), box(519.5, 521.0, 278.0, 288.0, 23.2, 200.0)), _SEC + " 1.5", "집게 기둥 ㄷ 자 (발은 받침판에 점용접; 생산기술 13:0x)", 10, nohole=True)
add("cap_clip_bar", union(box(485.0, 541.0, 288.0, 300.0, 192.0, 200.0), _zt(6.0, 2.0, 192.0, 200.0, 485.0, 302.0), _zt(6.0, 2.0, 192.0, 200.0, 541.0, 306.0)), "PA66 V-0", "집게 막대 (덮개 내린 뒤 기둥에 끼움, 두 다리 맨 관을 안지름 2.0 으로 잡음)", 10, kind="custom", nohole=True)
add("capillary_clip_corner", box(464.0, 472.0, 242.0, 250.0, 242.0, 250.0), "PA66 V-0", "모세관 집게 (윗하우징 모서리 (468, 246) 한 몸 꼴, 맨 관)", 10, kind="cots", nohole=True)
for _n in ("cap_clip_bar", "capillary_clip_corner"):
    PARTS[_n]["check_shape"] = PARTS[_n]["shape"].cut(PARTS["capillary_tube"]["shape"])
# 받침판 넓힘 (도금 강판) + 모자 받침 + 용접 너트
PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].fuse(box(455.5, 545.0, 258.0, 342.0, 21.2, 23.2)).clean()
PARTS["hp_pallet"]["material"] = _SEC + " 2.0 (등뼈 1.5) (인증 233-2: 도금 없는 SPCC 는 안 됨)"
add("cap_hat", union(box(490.0, 540.0, 300.0, 340.0, 41.5, 43.0), box(490.0, 491.5, 300.0, 340.0, 23.2, 41.5), box(538.5, 540.0, 300.0, 340.0, 23.2, 41.5), box(480.0, 490.0, 300.0, 340.0, 23.2, 24.7), box(540.0, 545.0, 300.0, 340.0, 23.2, 24.7)),
    _SEC + " 1.5", "모자 꼴 받침 (앞뒤 트임 = 물 안 고임, 받침판에 점용접; 윗면 z43)", 10, nohole=True)
add("cap_hat_weldnut", _zc(9.0, 38.0, 41.5, 515.0, 320.0).cut(_zc(3.3, 37.5, 42.0, 515.0, 320.0)), "강 DIN 929 M4 용접 너트", "표준품 (모자 윗면 안쪽에 점용접)", 10, kind="cots", nohole=True)
# 바닥판: 돋움 줄 셋 (y260·300·340, x468~588) 없애고 세로 줄 하나 x556~568 y245~372 높이 3; 덧판 base_doubler_drv 는 x570 부터
PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].cut(box(467.0, 589.0, 258.0, 352.0, 21.2, 26.0)).fuse(box(467.0, 589.0, 258.0, 352.0, 20.0, 21.2)).clean()
PARTS["base_pan"]["shape"] = PARTS["base_pan"]["shape"].fuse(box(556.0, 568.0, 245.0, 372.0, 20.0, 23.2)).cut(box(557.2, 566.8, 246.2, 370.8, 19.0, 22.0)).clean()
PARTS["base_pan"]["note"] = PARTS["base_pan"].get("note", "") + " | 13:0x 생산기술: 돋움 줄 셋 (y260·300·340) 없애고 세로 줄 x556~568 y245~372 높이 3 (100 N 처짐 0.13 / 0.20 / 0.17 mm), 강성은 QA"
PARTS["base_doubler_drv"]["shape"] = PARTS["base_doubler_drv"]["shape"].cut(box(550.0, 570.0, 290.0, 410.0, 10.0, 30.0)).clean()
_J[:] = [j for j in _J if j["name"] != "scr_cap_cover"]
_nj2 = []
joint("scr_cap_cover", "M4x12 T20 (덮개 가운데 -> 모자 받침 용접 너트; 끝은 모자 속 빈 곳, 관에 닿을 수 없음)", (515.0, 320.0, 45.5), (0, 0, -1), 4, 12.0, 10, thread_into="cap_hat_weldnut", clamps=["capillary_cap", "cap_hat"])
_nj2.append("scr_cap_cover")
for (_x, _y) in ((476.0, 276.0), (540.0, 276.0), (476.0, 334.0)):
    add(f"pal_weldnut_cap_{int(_x)}_{int(_y)}", _zc(11.0, 16.0, 20.0, _x, _y).cut(_zc(4.2, 15.0, 21.0, _x, _y)), "강 DIN 929 M5 용접 너트", "표준품 (바닥판 밑에 점용접)", 2, kind="cots", nohole=True)
    joint(f"scr_pal_cap_{int(_x)}_{int(_y)}", "M5x10 + DIN 929 (넓힌 받침판 바닥 고정 셋, 위에서, 생산기술 13:0x)", (_x, _y, 23.2), (0, 0, -1), 5, 10.0, 2, thread_into=f"pal_weldnut_cap_{int(_x)}_{int(_y)}", clamps=["hp_pallet", "base_pan"])
    _nj2.append(_J[-1]["name"])
_keep = list(_J); _J[:] = [j for j in _keep if j["name"] in _nj2]
for _n in ("base_pan", "hp_pallet", "capillary_cap", "cap_hat"):
    _s = PARTS[_n]["shape"]
    for (_a0, _a1, _dd) in _jh(_n):
        _s = _s.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
    PARTS[_n]["shape"] = _s
_J[:] = _keep
_s = PARTS["base_pan"]["shape"]
for (_a0, _a1, _dd) in _jh("base_pan"):
    if 455.0 <= _a0.x <= 590.0 and 244.0 <= _a0.y <= 373.0:
        _s = _s.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
PARTS["base_pan"]["shape"] = _s
PARTS["capillary_clip_corner"]["check_shape"] = PARTS["capillary_clip_corner"]["shape"].cut(PARTS["capillary_tube"]["shape"]).cut(PARTS["capillary_foam"]["shape"])
# 13:2x 떠 있는 조각 검사 (out/float.json): 집게 막대 오른쪽 고리가 막대에서 3 떠 있었음 -> 살로 이음; 고정 다리가 멈춤 혀에서 0.6 떠 있었음 -> 혀 면을 다리 면 (x587.75) 까지
PARTS["cap_clip_bar"]["shape"] = PARTS["cap_clip_bar"]["shape"].fuse(box(537.0, 545.0, 296.0, 304.0, 192.0, 200.0).cut(ycyl(2.0, 290.0, 310.0, 541.0, 196.0)).cut(_zc(2.0, 190.0, 202.0, 541.0, 306.0))).clean()
PARTS["cap_clip_bar"]["check_shape"] = PARTS["cap_clip_bar"]["shape"].cut(PARTS["capillary_tube"]["shape"])
PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].fuse(box(583.0, 587.75, 582.0, 588.0, 100.0, 112.0)).clean()
# 13:4x: 와셔 자리 따냄 (y514~515.5) 이 기둥 바닥까지 잘라 바닥 앞 조각이 떨어졌음 -> 바닥 살 되살림
PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].fuse(box(565.0, 584.0, 513.5, 516.0, 21.2, 24.2)).clean()

# ---- 31. 01-01 14:0x 아홉째 판 (인증 235절)
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as _BDSS
# (1) 드라이어 고무 클립 둘: 받침판 오른쪽 세운 살을 y322 까지 늘이고 (z283~289, pipe_aux_out 위), 그 위에 EPDM 끼운 띠 클립 (y264~272, y306~314)
PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].fuse(box(570.0, 584.0, 254.0, 322.0, 283.0, 289.0)).clean()
for _k, (_y0, _y1) in enumerate(((264.0, 272.0), (306.0, 314.0))):
    add(f"drier_clip_{_k + 1}", union(ytube(25.0, 19.0, _y0, _y1, 560.0, 296.0), box(566.0, 582.0, _y0, _y1, 289.0, 292.0)).cut(ycyl(19.0, _y0 - 1, _y1 + 1, 560.0, 296.0)),
        "SUS 띠 0.5 + EPDM 1.5 (쇼어 A 60)", "드라이어 고무 클립 (받침판 세운 살에 M4 하나; 인증 235-1: 드라이어 18~35 Hz 가 압축기 28~56 Hz 와 겹침)", 10, kind="cots", nohole=True)
# (2) 응축기 출구 NTC: 몸을 -x 로 0.7 (액관과 1.5), 선은 몸 옆 z270 에서 -x 로 빼 z274 아래 (드럼에서 멀리)
PARTS["ntc_cond_out"]["shape"] = PARTS["ntc_cond_out"]["shape"].translate(V(-0.7, 0, 0))
PARTS["ntc_cond_out_wire"]["shape"] = _pipe([(433.1, CO_OUT[1], 270.0), (420.0, CO_OUT[1], 270.0), (420.0, CO_OUT[1], 258.0)], 2.0)
PARTS["ntc_cond_out_wire"]["check_shape"] = PARTS["ntc_cond_out_wire"]["shape"].cut(PARTS["ntc_cond_out"]["shape"])
PARTS["ntc_cond_out_tie"]["check_shape"] = PARTS["ntc_cond_out_tie"]["shape"].cut(PARTS["ntc_cond_out_wire"]["shape"])
# (3) 증발기 쪽 다리: 덮개 갓에 혀 집게 하나 더 (z88~92, 맨 관) -> 코일 출구 ~ 갓 약 48, 갓 ~ 막대 약 106
PARTS["capillary_cap"]["shape"] = PARTS["capillary_cap"]["shape"].fuse(box(481.0, 495.0, 298.0, 306.0, 88.0, 92.0).cut(_zc(2.0, 86.0, 94.0, 485.0, 302.0))).clean()
_s30 = _CZ0
_win2 = [(-10.0, 0.0), (90.0 - _s30 - 5.0, 90.0 - _s30 + 5.0), (_sbar - 5.0, _sbar + 5.0), (_scor - 5.0, _scor + 5.0), (_LT - 10.0, _LT + 10.0)]
_fs = []
for (a0, a1), (b0, b1) in zip(_win2[:-1], _win2[1:]):
    _pp, _ = _sub(_FP, max(a1, 8.0), b0)
    if len(_pp) >= 2: _fs.append(_pipe(_pp, 14.0, 2.0))
PARTS["capillary_foam"]["shape"] = union(*_fs)
PARTS["capillary_foam"]["check_shape"] = PARTS["capillary_foam"]["shape"].cut(_el).cut(PARTS["ntc_evap_in"]["shape"])
PARTS["capillary_cap"]["shape"] = PARTS["capillary_cap"]["shape"].cut(PARTS["capillary_foam"]["shape"]).clean()
# (4) 떠 있던 여섯에 잡는 자리 (가장 가까운 두 점 사이를 잇는 클립·보스, 도면은 표준 클립·보스로)
def _bridge(part, to, pad=3.0, note=""):
    for _i, _q in enumerate([q for q in PARTS[part]["shape"].Solids() if q.Volume() > 1.0]):
        _d = _BDSS(_q.wrapped, PARTS[to]["shape"].wrapped); _d.Perform()
        _pa, _pb = _d.PointOnShape1(1), _d.PointOnShape2(1); a, b = V(_pa.X(), _pa.Y(), _pa.Z()), V(_pb.X(), _pb.Y(), _pb.Z())
        lo = [min(a.x, b.x) - pad, min(a.y, b.y) - pad, min(a.z, b.z) - pad]; hi = [max(a.x, b.x) + pad, max(a.y, b.y) + pad, max(a.z, b.z) + pad]
        _nm = f"hold_{part}_{to}_{_i + 1}"
        add(_nm, box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), "PA66 V-0", f"잡는 자리 ({part} -> {to}, {_d.Value():.1f} mm 틈을 잇는 {note}; 인증 235)", PARTS[part]["step"], kind="cots", nohole=True)
        PARTS[_nm]["check_shape"] = PARTS[_nm]["shape"].cut(PARTS[part]["shape"]).cut(PARTS[to]["shape"])
for (_p, _t, _nt) in (("power_cord", "rear_panel", "코드 고정 클립 (당김 막이 앞)"), ("power_cord", "ebox", "코드 클립 (전기함 옆)"), ("door_switch", "door_catch", "스위치 받침 스냅 혀"),
                      ("fire_sense_conn", "front_bulkhead", "커넥터 받침 (칸막이 구멍 스냅)"), ("overflow_probe", "hp_module_lower", "전극 보스 (하우징 한 몸)"),
                      ("moisture_bars", "lint_housing", "막대 보스 (하우징 한 몸, 막대마다)"), ("cmp_terminal_cover", "compressor_R290", "단자 울 스냅 걸이")):
    if _p in PARTS and _t in PARTS: _bridge(_p, _t, note=_nt)
PARTS["motor_swing_wire_guard"]["note"] = PARTS["motor_swing_wire_guard"].get("note", "") + " | 도면: 뒤 기둥 뒤 벽 (y586~588) 에 끼우는 스냅 혀 둘 + 기둥 발에 걸림 (지금 CAD 틈 0.1 은 끼움 틈)"

# ---- 32. 01-01 14:2x 아홉째 판: 생산기술 여덟째 판 판정 (mfg/check/belt/README.md 맨 위) + 전장 11-10 (모터 뒤 덮개 나사 자리)
_SAPH = "SAPH440 급 3.2"
# (1) 뒤 고리 판을 모터 뒤 면 (y505) 에 M5 넷: 통 Ø12x7.0 ±0.1 은 모터 뒤 덮개 (알루미늄 다이캐스트) 와 한 몸, M5x12 막힌 구멍 물림 8 이상, 4.0 ±0.4 N·m + 고정제
_MB = [(550.0, 147.0), (545.0, 101.0), (540.0, 86.0), (505.0, 88.0)]   # 15:0x 전장: (546,100) -> (545,101), +14.5° 에서 뒤 기둥과 3 넘김
PARTS["drum_motor"]["shape"] = PARTS["drum_motor"]["shape"].fuse(union(*[ycyl(12.0, 504.5, 512.0, _x, _z) for (_x, _z) in _MB])).clean()
PARTS["drum_motor"]["note"] = PARTS["drum_motor"].get("note", "") + " | 14:2x 전장 11-10: 뒤 덮개에 통 Ø12x7.0 ±0.1 넷 (550,147)·(545,101)·(540,86)·(505,88) + M5 막힌 구멍 (물림 8 이상) 을 모터 규격에 넣음"
# (2) 고리 판 전체 3.0 (y512~515), 접지 받침 자리 x518~532 z86~117 파냄, 혀 z122~152.7, 혀 ~ 고리 사이 메움 (x531~563 z112~146)
_cr = PARTS["drum_motor_cradle"]["shape"]
_cr = _cr.fuse(_cr.intersect(box(400.0, 620.0, 513.0, 515.0, 0.0, 300.0)).translate(V(0, -1.0, 0)))
_cr = _cr.fuse(box(HM[0] - 44.0, HM[0] - 41.0, 515.0, 529.0, HM[1] - 18.0, HM[1] + 12.7)).fuse(box(HM[0] - 44.0, HM[0] - 12.0, 512.0, 515.0, HM[1] - 28.0, HM[1] + 6.0))
_cr = _cr.cut(box(518.0, 532.0, 511.0, 516.0, 86.0, 117.0)).cut(ycyl(12.4, 510.0, 517.0, *HM))
try:
    PARTS["drum_motor_cradle"]["shape"] = _cr.clean()
except Exception:
    PARTS["drum_motor_cradle"]["shape"] = _cr
PARTS["drum_motor_cradle"]["material"] = _SAPH.replace("3.2", "3.0") + " (판 전체 3.0, 생산기술 14:1x)"
PARTS["drum_motor_cradle"]["note"] += " | 14:1x 생산기술 1·2: 모터 뒤 면에 M5 넷 (전장 자리), 판 3.0 (y512~515), 혀 z122~152.7 + 혀 ~ 고리 사이 메움 (866 -> 167 MPa), 접지 받침 자리 파냄"
_nj3 = []
for (_x, _z) in _MB:
    joint(f"scr_cradle_mot_{int(_x)}_{int(_z)}", "M5x12 8.8 (뒤 고리 판 3 -> 모터 뒤 덮개 통 Ø12x7 -> 막힌 구멍 물림 9), 5.0 ±0.4 N·m + 고정제 (전장·생산기술 14:2x; 조립: 앞 판·뒤 핀 먼저 -> 이 넷 -> 스프링 감기)", (_x, 515.0, _z), (0, -1, 0), 5, 12.0, 1.4, thread_into="drum_motor", clamps=["drum_motor_cradle"])
    _J[-1]["eng_basis"] = ("모터 뒤 덮개 알루미늄 막힌 구멍 물림 8 이상", 8.0); _nj3.append(_J[-1]["name"])
# (3) 기둥 바닥 모서리 살: 왼 살 (y568~571, x533~572, z30 -> 70), 뒤 벽 x594 까지 (z92~152), 오른 살 y555 까지 (z40 -> 75), 안쪽 R5 (도면), SAPH440 급 3.2
_rr = cq.Workplane("YZ").workplane(offset=582.0).polyline([(555.0, 21.2), (568.0, 21.2), (568.0, 75.0), (555.0, 40.0)]).close().extrude(3.0).val()
PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].fuse(_xzp([(533.0, 21.2), (572.0, 21.2), (572.0, 70.0), (533.0, 30.0)], 568.0, 571.0)).fuse(box(585.0, 594.0, 588.0, 591.0, 92.0, 152.0)).fuse(_rr)
PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].cut(box(585.0, 588.5, 581.0, 589.0, 104.0, 113.0)).cut(ycyl(12.4, 585.0, 592.0, *HM)).cut(PARTS["hp_pallet"]["shape"]).clean()
PARTS["motor_swing_post"]["material"] = _SAPH
PARTS["motor_swing_post"]["note"] += " | 14:1x 생산기술 3: 바닥 모서리 450~680 MPa -> 왼 살·오른 살·뒤 벽 x594 (안쪽 R5 는 도면), 멈춤 혀 위 끝 z104"
PARTS["aux_bracket"]["shape"] = PARTS["aux_bracket"]["shape"].cut(PARTS["motor_swing_post"]["shape"]).clean()
# (4) 이음 판: 기둥 발·받침판 발과 점용접 넷씩 (나사는 그대로)
PARTS["motor_post_link"]["process"] += "; 기둥 발과 점용접 넷, 받침판 발과 점용접 넷 (생산기술 14:1x)"
# (5) 집게 막대 z168~176 (기둥도 z176) -> 덮개 갓 혀 ~ 막대 약 82, 막대 ~ 모서리 약 127
PARTS["cap_clip_post"]["shape"] = PARTS["cap_clip_post"]["shape"].cut(box(500.0, 530.0, 270.0, 295.0, 176.0, 210.0)).clean()
PARTS["cap_clip_bar"]["shape"] = PARTS["cap_clip_bar"]["shape"].translate(V(0, 0, -24.0))
PARTS["cap_clip_bar"]["check_shape"] = PARTS["cap_clip_bar"]["shape"].cut(PARTS["capillary_tube"]["shape"])
_sbar2 = 172.0 - _CZ0
_win3 = [(-10.0, 0.0), (90.0 - _CZ0 - 5.0, 90.0 - _CZ0 + 5.0), (_sbar2 - 5.0, _sbar2 + 5.0), (_scor - 5.0, _scor + 5.0), (_LT - 10.0, _LT + 10.0)]
_fs = []
for (a0, a1), (b0, b1) in zip(_win3[:-1], _win3[1:]):
    _pp, _ = _sub(_FP, max(a1, 8.0), b0)
    if len(_pp) >= 2: _fs.append(_pipe(_pp, 14.0, 2.0))
PARTS["capillary_foam"]["shape"] = union(*_fs)
PARTS["capillary_foam"]["check_shape"] = PARTS["capillary_foam"]["shape"].cut(_el).cut(PARTS["ntc_evap_in"]["shape"])
# (6) 모서리 집게: 윗하우징 끝 (x455) 에서 팔 (폭 8, 두께 3) 한 몸
PARTS["capillary_clip_corner"]["shape"] = PARTS["capillary_clip_corner"]["shape"].fuse(box(454.0, 465.0, 242.0, 250.0, 246.5, 249.5)).clean()
PARTS["capillary_clip_corner"]["process"] = "윗하우징 끝 (x455) 에서 낸 팔 (폭 8, 두께 3) 끝의 집게 (맨 관, 폭 8; 생산기술 14:1x 6)"
PARTS["capillary_clip_corner"]["check_shape"] = PARTS["capillary_clip_corner"]["shape"].cut(PARTS["capillary_tube"]["shape"]).cut(PARTS["capillary_foam"]["shape"]).cut(PARTS["hp_module_upper"]["shape"])
# 그 밖: 심봉 통 끝 ~ 통 앞판 0 -> 1.0 (앞판·상자에서 심봉 둘레 Ø25 를 y589 까지 비움), 선 막이 뒤 판 ~ 기둥 0.1 -> 1.1 (y585~586.9, 심봉 구멍 Ø26)
for _n in ("aux_fan_shroud", "aux_fan_duct_box"):
    PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(ycyl(25.0, 586.0, 589.0, *HM)).clean()
PARTS["motor_swing_wire_guard"]["shape"] = PARTS["motor_swing_wire_guard"]["shape"].cut(box(HM[0] - 23.0, HM[0] + 7.0, 586.0, 588.5, HM[1] - 33.0, HM[1] + 31.0)).fuse(box(HM[0] - 22.0, HM[0] + 6.0, 585.0, 586.9, HM[1] - 32.0, HM[1] + 30.0)).cut(ycyl(26.0, 584.0, 589.0, *HM)).clean()
# 드라이어 클립 y270·y300 가운데로
for _k, _yc in enumerate((270.0, 300.0)):
    _y0, _y1 = _yc - 4.0, _yc + 4.0
    PARTS[f"drier_clip_{_k + 1}"]["shape"] = union(ytube(25.0, 19.0, _y0, _y1, 560.0, 296.0), box(566.0, 582.0, _y0, _y1, 289.0, 292.0)).cut(ycyl(19.0, _y0 - 1, _y1 + 1, 560.0, 296.0))
# 옆틈 덮개 용접 너트: 옆판 안쪽 면에 붙임 (+x 2.0)
PARTS["gap_cover_weldnut"]["shape"] = PARTS["gap_cover_weldnut"]["shape"].translate(V(2.0, 0, 0))
# 관 클립 나사 길 (받침판 세운 살을 늘인 자리) 과 새 나사 구멍
_nj3 += [j["name"] for j in _J if j["name"].startswith("scr_pclip_")]
_keep = list(_J); _J[:] = [j for j in _keep if j["name"] in _nj3]
for _n in ("hp_pallet", "drum_motor_cradle", "drum_motor"):
    _s = PARTS[_n]["shape"]
    for (_a0, _a1, _dd) in _jh(_n):
        _s = _s.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
    PARTS[_n]["shape"] = _s
_J[:] = _keep
# 14:5x 닿음 그래프 검사 (/tmp/float3.py): 선 막이가 어디에도 안 닿음 (틈을 1.1 로 벌린 뒤) -> 뒤 기둥 뒤 벽에 거는 스냅 혀 둘 (x572~576, x577~581, z110~114)
PARTS["motor_swing_wire_guard"]["shape"] = PARTS["motor_swing_wire_guard"]["shape"].fuse(box(572.0, 576.0, 586.5, 588.0, 110.0, 114.0)).fuse(box(577.0, 581.0, 586.5, 588.0, 110.0, 114.0)).clean()
_d = _BDSS(PARTS["drum_hall_sensor"]["shape"].wrapped, PARTS["drum_hall_carrier"]["shape"].wrapped); _d.Perform()
if 0.0 < _d.Value() < 3.0:
    _pa, _pb = _d.PointOnShape1(1), _d.PointOnShape2(1)
    PARTS["drum_hall_sensor"]["shape"] = PARTS["drum_hall_sensor"]["shape"].translate(V(_pb.X() - _pa.X(), _pb.Y() - _pa.Y(), _pb.Z() - _pa.Z()))
# ---- 33. 01-01 15:1x 열째 판 (인증 236 + 생산기술 아홉째 판 판정)
# (1) 모세관 모서리 집게: 따로 논 팔 (윗판과 2.3 떠 있었음) 대신 윗하우징 한 몸 팔 (x436~464 z247.5~252.5 두께 5, 윗판 위로 x426 까지 10 겹침) + 끝 집게
PARTS["hp_module_upper"]["shape"] = PARTS["hp_module_upper"]["shape"].fuse(box(426.0, 437.0, 242.0, 250.0, 249.5, 252.5)).fuse(box(436.0, 464.5, 242.0, 250.0, 247.5, 252.5)).fuse(PARTS["capillary_clip_corner"]["shape"].intersect(box(463.0, 473.0, 241.0, 251.0, 241.0, 251.0))).clean()
PARTS.pop("capillary_clip_corner")
PARTS["hp_module_upper"]["check_shape"] = PARTS["hp_module_upper"]["shape"].cut(PARTS["capillary_tube"]["shape"]).cut(PARTS["capillary_foam"]["shape"])
PARTS["hp_module_upper"]["note"] = PARTS["hp_module_upper"].get("note", "") + " | 15:1x 인증 236·생산기술: 모세관 모서리 집게를 한 몸 팔로 (x436~464 z247.5~252.5 두께 5, 윗판 위 x426~436 z249.5~252.5 로 10 겹침; 윗판 밑 z245 까지는 개스킷·응축기 폼과 겹쳐 못 내림), 끝 집게 폭 8 맨 관"
# (2) 선 막이 뒤 판 ~ 스프링 1.0 -> 1.5 (뒤 판 y585.5~586.9)
PARTS["motor_swing_wire_guard"]["shape"] = PARTS["motor_swing_wire_guard"]["shape"].cut(box(HM[0] - 23.0, HM[0] + 7.0, 584.5, 585.5, HM[1] - 33.0, HM[1] + 31.0)).clean()
# (3) 도면 글
PARTS["capillary_foam"]["material"] += ", 밀도 150 kg/m³ 이하 (인증 236)"
PARTS["drum_motor"]["note"] += " | 인증 236: 뒤 덮개 나사 구멍은 막힌 구멍 (도면)"
PARTS["motor_swing_spring"]["note"] = PARTS["motor_swing_spring"].get("note", "") + " | 도면·라벨: 스프링이 감긴 채 풀지 말 것 (핀 Ø6 을 먼저 꽂고 풂)"
for _n in [n for n in PARTS if n.startswith("hold_")]:
    PARTS[_n]["note"] = "자리만 그린 6 mm 상자: 시제품 도면 전에 실제 부품으로 (전원선 = 선을 누르는 고정구, 문 스위치·단자 덮개 = 두 곳 이상, 수분 막대 = 막대마다 두 점; 인증 236)"
# ---- 34. 01-01 15:5x 원가 깎기 1차 디자인 A·B (부품표 잘못 바로잡기, 모양 그대로)
PARTS["control_skin"]["material"] = "ABS 흰색 원착 (사용자가 고른 그림대로; 난연 등급은 인증 확인)"
PARTS["door_ring"]["material"] = "PC/ABS 먹색 원착 (칠 없음)"
PARTS["door_trim"]["material"] = "PC/ABS + 비전도 금속풍 도장"
# ---- 35. 01-01 16:2x QA 냉매 관 떨림 1차: 보조 응축기 출구 관 (pipe_aux_out, x588 z268) 고정 없음 74.5 Hz 불합격 -> 클립 둘 (y480 + y330, QA 단단히 본 값 216 Hz, 실제 약 180)
# (1) y480: 토출관 클립 dis_pclip_2 를 두 관 겹 P 클립으로 (아래로 띠를 내려 보조 관 고리)
_ax, _az = 588.0, 268.0
_dual = ytube(11.4, 6.35, 477.0, 483.0, _ax, _az).fuse(box(586.0, 590.0, 477.0, 483.0, _az + 5.2, 300.0 - 5.2))
PARTS["dis_pclip_2"]["shape"] = PARTS["dis_pclip_2"]["shape"].fuse(_dual).clean()
PARTS["dis_pclip_2"]["note"] += " | 16:2x QA 관 떨림: 두 관 겹 P 클립 (토출 x585 z300 + 보조 응축기 출구 x588 z268, 고무 라이닝 둘)"
# (2) y330: 받침판 오른쪽 세운 살 (z283~289) 을 y336 까지 늘이고 밑으로 고리 클립
PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].fuse(box(570.0, 584.0, 322.0, 336.0, 283.0, 289.0)).clean()
add("aux_pclip", ytube(11.4, 6.35, 327.0, 333.0, _ax, _az).fuse(box(580.0, 586.0, 327.0, 333.0, _az + 3.0, 283.0)).fuse(box(569.0, 586.0, 327.0, 333.0, 281.8, 283.0)), "STS304 + EPDM 라이닝", "표준품 P 클립 Ø6.35 폭 6, 받침판 세운 살 밑면에 발 (16:2x QA 관 떨림: 보조 응축기 출구 관 y330)", 10.5, kind="cots")
joint("scr_auxpclip", "M4x8 + 받침판 클린치 너트 (발 밑에서 위로)", (575.0, 330.0, 281.8), (0, 0, 1), 4, 6, 10.5, thread_into="hp_pallet", clamps=["aux_pclip"])
PARTS["capillary_foam"]["note"] = PARTS["capillary_foam"].get("note", "") + " | 16:2x QA 관 떨림: 모세관 코일은 덮개 끈 셋 (60·180·300°) 이 모든 바퀴에 걸려야 217 Hz (안 걸리면 18 Hz). 덮개 벽 안쪽에 바퀴마다 끈 거는 빗살 홈, 끈은 PA66 열 안정급 또는 STS 끈 (70 °C 노화 뒤 장력), 시제품 떨림대 28~120 Hz 훑기 = 출시 조건"
_keep = list(_J); _J[:] = [j for j in _keep if j["name"] == "scr_auxpclip"]
for _pn in ("hp_pallet", "aux_pclip"):
    _sh = PARTS[_pn]["shape"]
    for (_a0, _a1, _dd) in _jh(_pn):
        _sh = _sh.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
    PARTS[_pn]["shape"] = _sh
_J[:] = _keep
PARTS["aux_pclip"]["note"] = "인증 245: 옆판까지 8.0 mm 라 고리는 안쪽 (-x, 발 쪽) 으로 열림. 생산기술: 모듈 공급사 작업대에서 헬륨 검사 전에 끼움 (두 관 겹 클립도 같음)"
# ---- 36. 01-01 17:1x 인증 244: ntc_evap_in 이 폼에만 닿아 있었음 (재는 관 없음: 그 자리는 모세관 Ø2 뿐) -> 증발기 입구 짧은 관 (모세관이 안에 꽂혀 땜) 을 그리고 NTC 를 STS 띠 집게로
_ex, _ey = EV_IN[0], EV_IN[1]
add("evap_in_stub", _zt(6.35, 4.75, 256.0, 268.0, _ex, _ey), "Cu Ø6.35x0.8", "증발기 입구 짧은 관 (모세관 끝을 10 mm 꽂아 땜, 증발기 공급사 작업)", 10)
PARTS["ntc_evap_in"]["shape"] = _zc(6.0, 257.0, 267.0, _ex - 3.175 - 3.0, _ey)
PARTS["ntc_evap_in"]["note"] = PARTS["ntc_evap_in"].get("note", "") + " | 인증 244: 증발기 입구 짧은 관에 STS 띠 집게로 (냉매 점검 E31 풀기가 이 센서를 씀)"
_clip = _zt(8.75, 6.35, 261.0, 265.0, _ex, _ey).fuse(_zt(10.0, 6.0, 261.0, 265.0, _ex - 6.175, _ey)).cut(_zc(6.35, 260.0, 266.0, _ex, _ey)).cut(_zc(6.0, 260.0, 266.0, _ex - 6.175, _ey))
add("ntc_evap_in_clip", _clip, "STS301 띠 0.3 (8자 집게)", "표준품 NTC 관 집게 (Ø6.35 + 센서 Ø6)", 10, kind="cots")
PARTS["capillary_foam"]["shape"] = PARTS["capillary_foam"]["shape"].cut(_zc(13.0, 255.0, 269.0, _ex, _ey)).cut(_zc(12.0, 255.0, 269.0, _ex - 6.175, _ey))
PARTS["rear_felt_seal"]["note"] = PARTS["rear_felt_seal"].get("note", "") + " | 인증 244 (붙이는 법): 펠트는 예압 부재 (rear_felt_foam) 에 공급사가 한 덩어리로 붙여 옴 (아크릴 감압 접착, 130 °C 급), 예압 부재는 뒤 칸막이에 점착. 드럼 뒤 원판 쪽 0.5 mm 는 CAD 그림 틈: 실제로는 예압 7 mm 로 눌려 원판에 닿음 (떠 있는 조각 검사의 '폼에만 닿음' 은 이 그림 틈 때문)"
if "check_shape" in PARTS["capillary_foam"]:
    PARTS["capillary_foam"]["check_shape"] = PARTS["capillary_foam"]["check_shape"].cut(_zc(13.0, 255.0, 269.0, _ex, _ey)).cut(_zc(12.0, 255.0, 269.0, _ex - 6.175, _ey))
# ---- 37. 01-01 17:2x 전장 cutdown_elec.md: 묶음 선 수 바로잡기 (모양 그대로)
PARTS["harness_sensor"]["material"] = "저압 센서 묶음: 드럼 홀 3선 (5 V·신호·0 V) + 송풍기 권선 NTC 2선, 24 V 급 (송풍 회전 신호 선은 없음: 송풍기 회전은 인버터가 전류로 앎; 01-01 17:0x 전장)"
PARTS["harness_drive"]["material"] = "고압 구동 묶음 12선, 600 V 105 °C: 압축기 세 상 0.75 mm² x3, 드럼 모터·송풍기 세 상 0.5 mm² x6, 보호 접지 1.0 mm² x3. 세 모터 커넥터는 서로 다른 모양 (잘못 꽂기 막음; 17:0x 전장)"
# ---- 38. 01-01 18:4x 서비스·생산기술 "나": 드럼 모터만 바꿀 때 스프링 잠금 핀 (서비스 motor_swap_0101.md, 생산기술 belt/lockpin, 법률 81)
# (1) 뒤 고리 판 (drum_motor_cradle) 에 뒤로 뻗은 팔 + 귀 Ø16 (구멍 Ø6.4). 모터 판 −14.5° (벨트 뺀 뒤 멈춤 턱에 닿은 자세) 에서 귀 구멍이 (y572, z105), x 축과 나란 -> 시중 Ø6 핀을 오른쪽 (x600 밖) 에서 기둥 오른 살 구멍 -> 귀로 꽂음 (약 800 N). 핀 손잡이가 x600 밖으로 나와 오른 옆판이 안 닫힘. 눈금·여러 구멍 없음, 센서 없음 (법률 81)
_LK = (572.0, 105.0)
_ear = cq.Solid.makeCylinder(8.0, 3.0, V(_LK[0], 512.0, _LK[1]), V(0, 1, 0)).fuse(box(_LK[0] - 8.0, _LK[0] + 8.0, 512.0, 515.0, _LK[1], _LK[1] + 22.0))
_ear = _ear.cut(cq.Solid.makeCylinder(3.2, 3.0, V(_LK[0], 512.0, _LK[1]), V(0, 1, 0)))
_ear0 = _ear.rotate(V(HM[0], 0, HM[1]), V(HM[0], 1, HM[1]), -14.5)
PARTS["drum_motor_cradle"]["shape"] = PARTS["drum_motor_cradle"]["shape"].fuse(_ear0)
PARTS["drum_motor_cradle"]["note"] = PARTS["drum_motor_cradle"].get("note", "") + " | 18:4x 서비스 잠금 (생산기술 belt/lockpin): 고리 판 같은 3.0 판에 귀 Ø16 + 구멍 Ø6.4. 모터 판 −14.5° 에서 (572, 105). 시중 Ø6 볼 걸림 핀을 앞 (y488~511 Ø12 빈 길) 에서 +y 로 귀 -> 기둥 앞벽에 꽂음 (약 800 N, 전단 약 28 MPa). 핀에 붉은 손잡이 줄 약 60 을 달아 x600 밖 -> 오른 옆판이 안 닫힘. 구멍 하나, 눈금 없음, 롤러·센서 없음 (법률 81). 핀 둘이 꽂혀야 모터 뒤 나사 넷을 풂 (설명서)"
PARTS["motor_swing_post"]["shape"] = PARTS["motor_swing_post"]["shape"].cut(cq.Solid.makeCylinder(3.2, 8.0, V(_LK[0], 514.0, _LK[1]), V(0, 1, 0)))
PARTS["motor_swing_post"]["note"] += " | 18:4x 잠금 핀 구멍 Ø6.4 (572, 105) 앞벽"
# (2) 기둥 바닥 나사 넷: 밑에서 -> 위에서 (너트는 바닥판 밑, 생산기술·서비스: 모터를 오른쪽으로 빼려면 기둥 묶음을 위에서 뗌)
for _nm in [n for n in list(PARTS) if n.startswith("post_weldnut_")]:
    PARTS.pop(_nm)
_J[:] = [j for j in _J if not j["name"].startswith("scr_post_")]
for (_x, _y, _lk) in ((527.0, 540.0, False), (527.0, 572.0, False), (578.0, 550.0, False), (577.0, 505.0, True)):
    _top = 27.2 if _lk else 24.2
    _pb = PARTS["base_pan"]["shape"].intersect(_zc(6.0, 0.0, 30.0, _x, _y)).BoundingBox()
    add(f"base_weldnut_post_{int(_x)}_{int(_y)}", _zc(11.0, _pb.zmin - 4.0, _pb.zmin, _x, _y).cut(_zc(4.2, _pb.zmin - 5, _pb.zmin + 1, _x, _y)), "강 DIN 929 M5 용접 너트 h4", "표준품 (바닥판 밑에 점용접; 18:4x 기둥 나사를 위에서)", 1.4, kind="cots", nohole=True)
    joint(f"scr_post_{int(_x)}_{int(_y)}", "M5x" + ("12" if _lk else "10") + " T25 위에서 (" + ("이음 판 -> 기둥 발" if _lk else "기둥 발") + " -> 바닥판 -> 밑 DIN 929), 4.5 ±0.5 N·m (18:4x 생산기술·서비스: 위 공구 길, (527, 572) 는 보조 팬을 떼고)",
          (_x, _y, _top), (0, 0, -1), 5, (_top - _pb.zmin) + 4.0, 1.4, thread_into=f"base_weldnut_post_{int(_x)}_{int(_y)}", clamps=(["motor_post_link"] if _lk else []) + ["motor_swing_post", "base_pan"])
PARTS["motor_post_link"]["note"] = PARTS["motor_post_link"].get("note", "") + " | 18:4x 생산기술: 점용접 없이 나사로만 (기둥 묶음을 뗄 때 같이 빠짐)"
# ---- 39. 01-01 19:0x 원가 7+8 (QA 메시 받음: 기울기 0.016~0.017°, 축 925~1,211 N/mm; 인증 271 받음): 베어링 집 ADC12 + 덧판 둘 -> 딥드로잉 잔 + 뒤판까지 모자 통, 드럼 뒤 원판 1.5 -> 1.2
#   (qa_inputs/rear_bearing_press_0101/make.py 와 같은 모양. 롤러 가지 (branch_roller) 가 합격하면 이 절을 롤러로 바꿈)
for _nm in ("bearing_housing", "bearing_doubler", "bearing_doubler_rear"):
    PARTS.pop(_nm)
_J[:] = [j for j in _J if not j["name"].startswith("bolt_bh_")]
PARTS["drum_rear_head"]["shape"] = PARTS["drum_rear_head"]["shape"].cut(cq.Solid.makeCylinder(276.2, 0.3, V(CX, 563.5, CZ), V(0, 1, 0)))
PARTS["drum_rear_head"]["material"] = STS + " 1.2"
PARTS["drum_rear_head"]["note"] = PARTS["drum_rear_head"].get("note", "") + " | 19:0x 원가 7: 1.5 -> 1.2 (생산기술: 스파이더 용접 휨 때문에 1.0 은 안 됨)"
_cup = ytube(300, 51, 586.0, 588.0, CX, CZ).fuse(ytube(51, 47, 586.0, 610.0, CX, CZ)).fuse(ytube(51, 41, 592.0, 594.0, CX, CZ))
add("bearing_cup_press", _cup, SPCC + " 2.0 + 아연 니켈 도금", "딥드로잉 (잔 Ø300 플랜지 y586~588, 통 Ø51/47 y586~610, 안 턱 Ø41 y592~594 = 6204 바깥륜 받침) -> 뒤 칸막이 뒷면에 점용접 12 -> 베어링 구멍 사이징 (프로젝션 용접 뒤, 생산기술)", 14,
    note="19:0x 원가 8 (옛 ADC12 집 + 덧판 둘 대신). 인증 271: 도금, 잔~뒤 칸막이~뒤판 0.1 Ω 이하 (진동 500 h·습열·염수 뒤), 베어링 기름은 전기 길로 안 셈 -> 축 접지 접점 자리를 도면에. QA 조건: 시제품 빈 드럼·5·10 kg 젖은 짐으로 압축기 점 (28.2·33·40·45·55.7 Hz) 마다 허브 축 방향 가속도·1 m 소리, 3 dB(A) 넘는 봉우리면 그 점을 안 쓰거나 스프링·고무로 뗌 (젖은 26 kg 에서 30~34 Hz)")
_tie = ytube(114, 111, 588.0, 646.2, CX, CZ).fuse(ytube(114, 80, 644.7, 646.2, CX, CZ))
_tnuts = []
for _k in range(3):
    _a = math.radians(90 + 120 * _k)
    _x, _z = CX + 49 * math.cos(_a), CZ + 49 * math.sin(_a)
    _tie = _tie.cut(cq.Solid.makeCylinder(2.75, 2.0, V(_x, 644.3, _z), V(0, 1, 0)))
    _tnuts.append((_x, _z))
add("bearing_cup_tie", _tie, SPCC + " 1.5 + 아연 니켈 도금", "딥드로잉 모자 (두 번 드로잉, 깊이 58): 통 Ø114 y588~646.2, 뒤 끝 판 안 Ø80. 앞 끝을 잔 플랜지에 점용접 6, 뒤 끝 판은 뒤판 앞면에 닿고 M5 셋", 14,
    note="19:0x QA 1차 (잔만, 기울기 0.148°) 불합격 뒤 되살린 옛 뒤판 잇기. 교훈: 옛 다이캐스트가 뒤판까지 간 것은 강성 때문")
for _i, (_x, _z) in enumerate(_tnuts):
    _nn = f"tie_weldnut_{_i + 1}"
    add(_nn, ytube(11.0, 4.2, 640.7, 644.7, _x, _z), "강 DIN 929 M5 용접 너트 h4 (도금)", "표준품 (모자 통 끝 판 앞면에 프로젝션 용접)", 14, kind="cots", nohole=True)
    for _jj in _J:
        if _jj["name"] == f"scr_bhr_{_i + 1}":
            _jj["p"] = (round(_x, 2), _jj["p"][1], round(_z, 2)); _jj["d"] = 5; _jj["L"] = 20.0; _jj["thread_into"] = _nn; _jj["pilot"] = 4.1
            _jj["spec"] = "M5x20 T25 뒤에서 (뒤판 보강 채널 + 뒤판 -> 모자 통 끝 판 -> DIN 929), 4.5 ±0.5 N·m, 진동 500 h 뒤 풀림 0 (QA)"
_keep = list(_J); _J[:] = [j for j in _keep if j["name"].startswith("scr_bhr_")]
for _pn in ("rear_panel", "rear_panel_stiffener", "bearing_cup_tie"):
    for (_a0, _a1, _dd) in _jh(_pn):
        if _pn == "bearing_cup_tie" and _dd < 5: continue
        _sh = PARTS[_pn]["shape"].cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
        PARTS[_pn]["shape"] = _sh
_J[:] = _keep
# ---- 40. 01-01 19:2x 생산기술 (washer/mfg/review_0101b.md 1) + 디자인 hinge_post: 문 고리~경첩 문 쪽 판 나사 넷이 고리 구멍 Ø9.6 이 끝까지 뚫려 안 묶여 있었고 나사 목록에도 없었음
#   -> 고리에 기둥 Ø14 (y−25~벽) + 강 통 (안 5.3, 바깥 8, 길이 5) + M5x8, 머리 자리 y−20. 나사 자리는 반지름 212 위에서 안쪽으로 (x439.1 탭이 판 끝 x440 에 걸려 반쪽이던 것)
_HP = os.path.join(_D2, "hinge_post")
PARTS["door_ring"]["shape"] = cq.importers.importStep(os.path.join(_HP, "door_ring_post.step")).val()
PARTS["door_ring"]["note"] = PARTS["door_ring"].get("note", "") + " | 19:2x 디자인 hinge_post: 경첩판 나사 기둥 Ø14 넷 (447.3, 377.5) (462.4, 393.7) (447.3, 682.5) (462.4, 666.3), 옛 구멍 넷 메움, +4.3 cm³. 기둥 벽 수축은 문을 연 뒷면이라 받음 (디자인)"
PARTS["hinge_door"]["shape"] = cq.importers.importStep(os.path.join(_HP, "hinge_door_holes.step")).val()
PARTS["hinge_door"]["note"] = PARTS["hinge_door"].get("note", "") + " | 19:2x 나사 자리 안쪽으로 옮김 (M5 탭, 버링 없음: 유리까지 1.4)"
_sl = sorted(cq.importers.importStep(os.path.join(_HP, "ring_sleeve_x4.step")).val().Solids(), key=lambda s: (s.Center().z, s.Center().x))
for _i, _s in enumerate(_sl):
    _c = _s.Center(); _nm = f"ring_sleeve_{int(round(_c.x))}_{int(round(_c.z))}"
    add(_nm, _s, "강 통 안 Ø5.3 바깥 Ø8 길이 5 (아연 도금)", "표준품 (고리 기둥에 인서트 성형 또는 압입)", 26, kind="cots", nohole=True)
    joint(f"scr_hdoor_{int(round(_c.x))}_{int(round(_c.z))}", "M5x8 T25 검은색 (문 고리 기둥 강 통 -> 경첩 문 쪽 판 M5 탭 3.0), 3.5 ±0.4 N·m + 고정제 (생산기술: 물림 3.0 예외를 이 자리만 인정)",
          (round(_c.x, 2), -20.0, round(_c.z, 2)), (0, -1, 0), 5, 8.0, 26, thread_into="hinge_door", clamps=[_nm, "door_ring"])
# ---- 41. 01-01 19:2x 서비스 motor_swap_0101.md ①: 멈춤 고리 안지름 14 는 풀리 Ø20.2 가 못 지나감 -> 21.5 (706 줄). 공장도 풀리 압입한 모터를 뒤에서 끼울 수 있게
PARTS["motor_swing_stop_ring"]["note"] = PARTS["motor_swing_stop_ring"].get("note", "") + " | 19:2x 안 Ø14 -> 21.5 (풀리 Ø20.2 지나감, 서비스). 기둥 나사 (577, 505) 는 핀 밑이라 길이 70 이하 T25 공구 (설명서)"
# 19:3x 생산기술 belt_service (3): 고리 강 바깥 26 + 고무 29, 흔들 판 구멍 24 -> 22 (628 줄), 받침판 호 홈 28 -> 30 (641 줄)
# ---- 42. 01-01 19:4x 생산기술 belt_service (1): 앞 롤러 축을 거꾸로 (머리 = 받침 뒤 뺨 뒤, 너트 = 앞 칸막이 앞). 너트 둘 + 받침 나사 여덟을 풀면 칸막이만 빠지고 롤러·스페이서·축은 받침에 남아 드럼을 받침
#   받침은 이미 옆판에 M4 둘씩 (scr_rbr_gus, DIN 929, 12-31) 으로 붙어 있음 -> 생산기술이 말한 "옆판으로 M5 둘" 은 이것으로 갈음할지 생산기술 판정 (빈 드럼 앞 약 50 N)
for _jj in _J:
    if _jj["name"] in ("bolt_roller_1", "bolt_roller_2"):
        _i = _jj["name"][-1]; _p = _jj["p"]
        _jj["p"] = (_p[0], RBR_Y[3], _p[2]); _jj["axis"] = (0, -1, 0); _jj["L"] = 72.0
        _jj["clamps"] = [f"roller_bracket_{_i}", f"roller_spacer_r_{_i}", f"roller_spacer_f_{_i}", "front_bulkhead"]
        _jj["spec"] = "M8x72 육각볼트 (머리 뒤 뺨 뒤, 돌지 않게 뺨 턱) + 나일록 너트 (앞 칸막이 앞), 18 ±2 N·m (19:4x 생산기술: 칸막이를 떼도 롤러가 드럼을 받침; 너트는 곧바로 손으로 다시 끼움)"
# ---- 43. 01-01 20:2x 서비스·생산기술·디자인
# (1) 생산기술: 앞 롤러 축 머리 (뒤 뺨 뒤, 42절) 가 18 N·m 에 헛돌지 않게 뒤 뺨에서 뒤로 접은 혀 6 (머리 육각 아랫면에 닿음, 0.1 띄움)
for _i, (_x, _z) in enumerate(ROLL):
    _tab = box(_x - 8.0, _x + 8.0, RBR_Y[3] - 2.0, RBR_Y[3] + 6.0, _z - 6.9 - 2.0, _z - 6.9)
    PARTS[f"roller_bracket_{_i + 1}"]["shape"] = PARTS[f"roller_bracket_{_i + 1}"]["shape"].fuse(_tab.cut(PARTS[f"roller_bracket_{_i + 1}"]["shape"]).cut(ycyl(14.0, RBR_Y[3] - 3.0, RBR_Y[3] + 7.0, _x, _z))).clean()
    PARTS[f"roller_bracket_{_i + 1}"]["note"] = PARTS[f"roller_bracket_{_i + 1}"].get("note", "") + " | 20:2x 뒤 뺨 돌림 막이 혀 6 (축 M8 머리 육각 면과 0.4, 안쪽 굽힘 R0.5 이하: 0.9 넘으면 머리가 돌아 넘어감, 생산기술 20:50). 보수 부품: 새 나일록 M8 둘"
# (2) 서비스: 린트 홀 센서 자리가 왼 받침 (x144~147, z290~298) 을 3 mm 스침 -> 받침 안쪽 끝을 4 mm 따냄
_rb1 = PARTS["roller_bracket_1"]["shape"]
_cutb = box(LINT[0] - 7.5, LINT[0] + 20.0, 30.0, 130.0, 284.0, 304.0)
PARTS["roller_bracket_1"]["shape"] = max(_rb1.cut(_cutb).Solids(), key=lambda s: s.Volume())
# (3) 디자인: 테 door_trim -> 고리 door_ring ST2.9x9.5 열둘 (r230.2) 을 나사 목록에
for _a in (26, 45, 75, 105, 135, 165, -26, -45, -75, -105, -135, -165):
    _x = round(300.0 + 230.2 * math.cos(math.radians(_a)), 2); _z = round(530.0 + 230.2 * math.sin(math.radians(_a)), 2)
    joint(f"scr_trim_{_a % 360}", "ST2.9x9.5 T8 납작 머리 (문 고리 뒤 -> 테 나사 기둥, 디자인 D2; 사발 T10 과 홈이 달라 섞이지 않음), 0.6 ±0.1 N·m", (_x, -21.6, _z), (0, -1, 0), 2.9, 9.5, 26, thread_into="door_trim", clamps=["door_ring"])
# (4) 글: 잠금 핀 방향 바로잡음 (생산기술 20:05), 조립 차례
PARTS["drum_motor_cradle"]["note"] += " | 20:2x 바로잡음: 잠금 핀은 앞에서 뒤로 꽂는 ㄱ 꼴 (곧은 쪽 18~20, 끝 둥글게), 손잡이는 오른쪽으로 x600 밖 (뒤쪽은 선 막이와 틈 0), 공장에서도 오른쪽에서 앞으로 20 뽑음"
PARTS["bearing_cup_tie"]["note"] += " | 20:2x 조립 차례 (생산기술): 뒤판 나사 셋 (scr_bhr) 은 드럼 축을 끼운 뒤 마지막에 조임"
# ---- 44. 01-01 20:4x 디자인 bowl_fix 둘째 판 (in24; 생산기술 door_bowl 반영): 사발이 고리에 안 묶여 있던 것 -> 옛 구멍 메움, 경첩 쪽 벽 막음 (1도, 슬라이드 없음), 뒤에서 ST2.9x9.5 여섯
_BF = os.path.join(_D2, "bowl_fix", "in24")
PARTS["door_bowl"]["shape"] = cq.importers.importStep(os.path.join(_BF, "door_bowl.step")).val()
PARTS["door_bowl"]["note"] = PARTS["door_bowl"].get("note", "") + " | 20:4x bowl_fix 둘째 판 (도면: 메움 폭 양쪽 1 mm 넓힘, 생산기술): 테두리 옛 구멍 7 메움, 경첩 쪽 벽 (드럼 공기가 유리 뒤로 안 들어가게), 나사 자리 여섯, 혀~턱 0.3, 밑 R1 은 도면"
PARTS["door_ring"]["shape"] = cq.importers.importStep(os.path.join(_BF, "door_ring.step")).val()
PARTS["door_ring"]["note"] += " | 20:4x bowl_fix: 기둥 옆 틈을 y−16 까지 메움 + 사발 나사 기둥 여섯 (hinge_post Ø12.4 판 위에 고친 것)"
for (_x, _z) in ((404.8, 711.4), (245.8, 732.4), (118.6, 634.8), (118.6, 425.2), (245.8, 327.6), (404.8, 348.6)):
    joint(f"scr_bowl_{int(_x)}_{int(_z)}", "ST2.9x13 T10 머리 밑 평평 (사발 뒤 -> 문 고리 기둥, 구멍 밑까지 1.0; 21:2x 생산기술: 27인치 세탁기와 한 가지, 테 나사 T8 와 머리 홈을 달리해 섞이지 않게), 0.6 ±0.1 N·m, 고정제·기름 금지", (_x, -5.0, _z), (0, -1, 0), 2.9, 13.0, 26, thread_into="door_ring", clamps=["door_bowl"])
# ---- 45. 01-01 21:3x 생산기술·27인치 (dryer27/mfg/fan_housing_0101.md): 송풍 하우징 금형 지시
for _n in ("fan_housing_rear", "fan_housing_front"):
    PARTS[_n]["note"] = PARTS[_n].get("note", "") + " | 21:3x 금형 지시: 틀 +30 mm (27인치 목 66·깊이 117 갈아 끼우는 코어 자리, 24인치 금형을 만들기 전에 정함). 24인치 목은 42 그대로 (나선을 66 으로 키우면 밑이 바닥판 밑 약 20 mm 로 내려가고 위 확산부가 드럼 (지금 7.4)·보조 팬 통 (5.6) 에 닿아 자리 없음)"
# ---- 46. 01-01 21:5x 생산기술 (27인치 door540 에서 찾음): 걸쇠 나사 둘 (83, z521·539) 둘레 살이 처음 4~5 mm 는 30~86 % 만 참 -> 나사 둘레 Ø9 로 메움 (y−17.8~−12.8), 구멍 Ø3.6 다시
for _z in (521.0, 539.0):
    _fill = ycyl(9.0, -17.8, -12.8, 83.0, _z).cut(PARTS["door_ring"]["shape"]).cut(PARTS["latch_hook"]["shape"])
    PARTS["door_ring"]["shape"] = PARTS["door_ring"]["shape"].fuse(_fill).cut(ycyl(3.6, -24.0, -12.0, 83.0, _z))
PARTS["door_ring"]["note"] += " | 21:5x 걸쇠 나사 둘레 Ø9 메움 (뽑힘, 27인치와 같은 꼴)"
# ---- 47. 01-01 22:1x QA 문 메시 (고리 경첩 쪽 122~174 MPa, PC/ABS 항복 넘음) -> 고리 안 경첩 쪽 강판 보강 띠 (QA 가, 디자인 선호 꼴, 인증 283)
#   door_band: SECC 1.5 무광 검정, 반지름 193~219 (유리 검은 인쇄 r185 밖, 유리 뒷면 y−29.4 와 4.4 떨어져 유리에 안 닿음), y−25.0~−23.5 (경첩판 뒤면에 바로 겹침), 문 중심 (300, 530) 둘레 ±100° (경첩 쪽)
#   위아래 대칭 한 부품 (문 방향 바꿀 때 문 중심 둘레 180° 돌림). 경첩 나사 넷이 강 통 -> 띠 -> 경첩판을 함께 조임 (쇠끼리, 접지 0.1 Ω 길). 경첩 원통 둘레 (핀 축에서 반지름 20 밖) 와 x505 밖은 비움
_DC = (300.0, 530.0)
def _ann(r0, r1, y0, y1):
    return cq.Solid.makeCylinder(r1, y1 - y0, V(_DC[0], y0, _DC[1]), V(0, 1, 0)).cut(cq.Solid.makeCylinder(r0, y1 - y0, V(_DC[0], y0, _DC[1]), V(0, 1, 0)))
# 22:5x 생산기술 권고: 27인치 door_frame 과 같은 ㄷ 단면 (반지름 28.8 줄임): 바닥 r195~218.1 y−25~−23.4, 안 벽 r195~196.6 ~y−12.5, 바깥 벽 r216.5~218.1 ~y−19, 1.6
_band = _ann(195.0, 218.1, -25.0, -23.4).fuse(_ann(195.0, 196.6, -23.4, -12.5)).fuse(_ann(216.5, 218.1, -23.4, -19.0))
_wedge = cq.Workplane("XZ").polyline([(0, 0), (260 * math.cos(math.radians(100)), 260 * math.sin(math.radians(100))), (260, 260 * math.sin(math.radians(100))), (260, -260 * math.sin(math.radians(100))), (260 * math.cos(math.radians(100)), -260 * math.sin(math.radians(100)))]).close().extrude(-10).val()
_wedge = _wedge.translate(V(_DC[0], -29.0, _DC[1]))
_band = _band.cut(box(505.0, 560.0, -30.0, -20.0, 300.0, 760.0)).cut(cq.Solid.makeCylinder(20.0, 400.0, V(HX, HY, 330.0), V(0, 0, 1)))
for _jj in _J:
    if _jj["name"].startswith("scr_hdoor_"):
        _band = _band.cut(ycyl(5.5, -26.0, -12.0, _jj["p"][0], _jj["p"][2]))
for _z in (521.0, 539.0):
    _band = _band.cut(ycyl(4.6, -23.4, -12.0, 83.0, _z)).cut(ycyl(3.3, -26.0, -23.0, 83.0, _z))
for _nb in ("door_seal_soft", "door_bowl"):
    _band = _band.cut(PARTS[_nb]["shape"].translate(V(0, 0.3, 0))).cut(PARTS[_nb]["shape"].translate(V(0, -0.3, 0))).cut(PARTS[_nb]["shape"])
_band = max(_band.Solids(), key=lambda s: s.Volume())
add("door_band", _band, "냉연 340 급 1.6 (용접 뒤 무광 검정 전착, 경첩 나사 자리 맨 금속; 22:5x 27인치 door_frame 과 같은 ㄷ 단면, 반지름 28.8 줄임)", "레이저 + 평판 (ㄷ 단면 온 테 프레스, 위아래 대칭 한 부품; 경첩판과 레이저 겹침 용접 (좁은 바닥에 점용접 전극이 못 들어감, 생산기술) + 경첩 나사 넷, 경첩판 모서리 R3, 접지 0.1 Ω 전수)", 26, nohole=True,
    note="22:1x QA 문 메시 고칠 길 (가). 인증 283: 경첩과 금속 이음 (경첩 나사 넷 자리 맨 금속), 유리에 안 닿음, 유리를 힘 부품으로 세지 않음, 유리가 깨져도 문이 안 떨어짐 (띠 + 경첩판 + 고리), 늘어난 무게 (약 0.1 kg) 로 처짐·경첩 수명 다시, 북미 화재 봉쇄 시료도 이 문. 디자인: 유리 너머로 안 보임 (r193 밖 = 검은 인쇄 뒤), 문 열어도 고리 속")
# 고리는 띠 자리 홈 (둘레 0.2 틈), 기둥·강 통은 띠 두께만큼 짧게 (기둥 면 y−25 -> −23.5, 강 통 5 -> 3.5)
_gap = _ann(194.8, 218.3, -25.1, -23.2).fuse(_ann(194.8, 196.8, -23.4, -12.3)).fuse(_ann(216.3, 218.3, -23.4, -18.8))
_rg = PARTS["door_ring"]["shape"].cut(_gap.intersect(box(0, 505.2, -30, -10, 300, 760)))
print("d2front door_ring after band groove solids", [round(q.Volume()) for q in _rg.Solids()])
PARTS["door_ring"]["shape"] = max(_rg.Solids(), key=lambda s: s.Volume())
for _z in (521.0, 539.0):
    PARTS["door_ring"]["shape"] = PARTS["door_ring"]["shape"].cut(ycyl(4.5, -28.0, -12.0, 83.0, _z))
for _jj in _J:
    if _jj["name"].startswith("scr_latch_hook_"):
        _jj["L"] = 14.0; _jj["d"] = 4; _jj["thread_into"] = "door_band"
        _jj["spec"] = "M4x14 T15 (문 쪽 갈고리 -> 고리 -> 보강 테 바닥 버링 탭, 22:5x 27인치와 같은 꼴), 0.8 ±0.1 N·m + 나일론 패치"
PARTS["hinge_door"]["note"] = PARTS["hinge_door"].get("note", "") + " | 22:5x 보강 테 door_band 와 레이저 겹침 용접 (27인치와 같은 꼴) + 경첩 나사 넷, 모서리 R3, 눈 리머·탭은 전착 뒤"
for _n in [n for n in PARTS if n.startswith("ring_sleeve_")]:
    PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(box(0, 600, -26.0, -23.4, 0, 900))
    PARTS[_n]["material"] = "강 통 안 Ø5.3 바깥 Ø8 길이 3.4 (아연 도금; 테 바닥 1.6 만큼 짧게)"
for _jj in _J:
    if _jj["name"].startswith("scr_hdoor_"):
        _jj["clamps"] = [_jj["clamps"][0], "door_band", "door_ring"]
        _jj["spec"] = _jj["spec"].replace("(문 고리 기둥 강 통 -> 경첩 문 쪽 판", "(문 고리 기둥 강 통 -> 보강 띠 door_band -> 경첩 문 쪽 판")
# 22:3x 디자인 조건 (washer24_dryer27_judgment 9절): 경첩판~유리 틈 1.4 가 유리 뒤 스펀지보다 작아 세게 누르면 강화유리가 강판에 닿음 -> 경첩판 앞면에 0.9 실리콘 고무 띠. 경첩판·띠 무광 검정, 유리 검은 인쇄는 강판이 안 비치는 반지름까지 완전히 검게
_hf = PARTS["hinge_door"]["shape"].intersect(box(0, 600, -28.0, -27.1, 0, 900)).translate(V(0, -0.9, 0))
_hf = _hf.cut(cq.Solid.makeCylinder(221.0 + 50, 3.0, V(300.0, -30.0, 530.0), V(0, 1, 0)).cut(cq.Solid.makeCylinder(220.5, 3.0, V(300.0, -30.0, 530.0), V(0, 1, 0)))).cut(PARTS["door_trim"]["shape"])
add("hinge_glass_pad", max(_hf.Solids(), key=lambda s: s.Volume()), "실리콘 고무 띠 0.9 (쇼어 A 50, 검정, 한 면 점착)", "타발, 경첩 문 쪽 판 앞면에 붙임 (유리와 0.5)", 26, kind="cots", nohole=True)
PARTS["hinge_door"]["material"] = PARTS["hinge_door"]["material"] + " + 무광 검정 (부시 눈 안쪽은 도막 두께 뺌)"
PARTS["door_lens"]["note"] = PARTS["door_lens"].get("note", "") + " | 22:3x 검은 인쇄는 r185 부터 바깥 끝까지 완전히 검게 (보강 띠·경첩판이 안 비치게, 디자인)"
# ---- 48. 01-01 23:5x 생산기술 door_band (README, door_band_c.step, door_ring_c.step): 테를 경첩 쪽 ±35.5° 에서 끊은 C 꼴 (r200~218.1, 431 g), 고리 안벽 안 자름·앞을 y−31 까지 비움
#   (디자인 10절: 강판 안벽이 고리 안벽과 겹쳐 비침·넣을 길 없음, 밀봉재 속을 지남 -> 이 꼴로 풀림). 걸쇠 나사 x83 -> x88.6 (반지름 211.6, 바닥 안), 사발 나사 M4x22 를 테 바닥에 (27인치와 같게)
_MB = os.path.join(_D2, "..", "..", "mfg", "check", "door_band")
PARTS["door_band"]["shape"] = cq.importers.importStep(os.path.join(_MB, "door_band_c.step")).val()
PARTS["door_band"]["note"] = PARTS["door_band"]["note"] + " | 23:5x 생산기술 C 꼴 (경첩 쪽 ±35.5° 테 없음, 경첩판 3.0 이 이음; 35.5~51° 바깥 벽 없음). 바닥 폭 23 -> 18 이라 QA 메시 먼저 (레이저 없이 M5 넷만인 경우도). 줄 끝 R3, 끝 네 자리 지그로 눌러 용접"
PARTS["door_ring"]["shape"] = cq.importers.importStep(os.path.join(_MB, "door_ring_c.step")).val()
PARTS["door_ring"]["note"] += " | 23:5x 생산기술 door_ring_c (안벽 그대로, 테 자리 앞을 y−31 까지 비움, 한 덩이)"
_keep = list(_J)
for _jj in _J:
    if _jj["name"].startswith("scr_latch_hook_"):
        _jj["p"] = (88.6, -7.0, _jj["p"][2]); _jj["L"] = 20.0; _jj["clamps"] = ["latch_hook", "door_ring"]
        _jj["spec"] = "M4x20 T15 (문 쪽 갈고리 혀 뒤 y−7 -> 고리 -> 강판 테 바닥 버링 탭, 23:5x x88.6), 0.8 ±0.1 N·m + 나일론 패치"
    if _jj["name"].startswith("scr_bowl_"):
        _jj["L"] = 22.0; _jj["d"] = 4; _jj["thread_into"] = "door_band"; _jj["clamps"] = ["door_bowl", "door_ring"]
        _jj["spec"] = "M4x22 T20 검은 머리 (높이 2.5·지름 8 이하; 사발 뒤 -> 고리 기둥 Ø9 -> 강판 테 바닥 버링 탭, 27인치와 같게), 0.6 ±0.1 N·m + 나일론 패치"
_J[:] = [j for j in _keep if j["name"].startswith(("scr_latch_hook_", "scr_bowl_", "scr_hdoor_"))]
for _pn in ("latch_hook", "door_ring", "door_bowl", "door_band"):
    for (_a0, _a1, _dd) in _jh(_pn):
        PARTS[_pn]["shape"] = PARTS[_pn]["shape"].cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
_J[:] = _keep
for _z in (521.0, 539.0):
    PARTS["latch_hook"]["shape"] = PARTS["latch_hook"]["shape"].cut(ycyl(8.6, -7.0, 0.0, 88.6, _z))
PARTS["latch_hook"]["note"] = PARTS["latch_hook"].get("note", "") + " | 23:5x 나사 자리 x83 -> x88.6 (머리 자리 Ø8.6 따냄) (생산기술; 걸쇠는 27인치 꼴을 옮겨 씀 = 다음 판에 디자인 파일로)"
# ---- 49. 01-02 00:3x 경첩 Ø10 핀 하나 꼴 (QA: Ø6 핀 걸기 시험 220 N 에 899 MPa 불합격). 27인치 dryer27/cad/hinge10.py 를 x -72.5 로 받아 씀 (hp10/hinge10_24/make.py, 같은 부품)
#   부시 가운데 사이 150 (±68~82), 문 쪽 눈 = 이음매 없는 강관 18/10 x12 (±83.5~95.5) 용접, 겉 원통 끝 ±102 그대로, 접지 = 물결 와셔 (부시를 안 거침), 막이 높은 벽 ±84, 고정 나사 바깥 둘 (523, 454·606) -> (518, 442·618), 자리잡이 (517, 448·612) -> (517, 460·600)
_H10 = os.path.join(_D2, "..", "..", "hp10", "hinge10_24")
def _h10(n): return cq.importers.importStep(os.path.join(_H10, n + ".step")).val()
for _n, _m in (("hinge_fixed", "형강 550 MPa 급, 팔 둘 (±60~82), 눈 바깥 18, 도금"), ("hinge_bush_1", "기름 밴 청동 Ø10/12 x14 + 턱 1.0"), ("hinge_bush_2", "기름 밴 청동 Ø10/12 x14 + 턱 1.0"),
               ("hinge_pin", "STS304 냉간 인발 Ø10 h7 x192 (항복 500 이상)"), ("hinge_door", "강판 3.0 + 이음매 없는 강관 18/10 x12 둘 용접 (눈 끝 면 전착 가림)"),
               ("hinge_barrel_1", "PA66 흰색 (속 비움, 뒤 고정 팔 창)"), ("hinge_barrel_2", "PA66 흰색 (속 비움, 뒤 고정 팔 창)"),
               ("pin_plug_1", "POM 흰색 Ø12 마개 (둘째 막이)"), ("pin_plug_2", "POM 흰색 Ø12 마개 (둘째 막이)"),
               ("plug_lock_screw_bot", "M4 눌림 나사 + 나일론 패치 (문 쪽 눈이 핀을 묶음)"), ("plug_lock_screw_top", "M4 눌림 나사 + 나일론 패치 (문 쪽 눈이 핀을 묶음)"),
               ("finger_guard", "PA66 (높은 벽 ±84, 가운데 ±29.5 핀 뒤까지 채움)"), ("hinge_tap_1", "강판 1.6 닫힌 상자 (바깥 나사·자리잡이 구멍 옮김)"),
               ("door_band", "강판 C 꼴 + 고정 눈 도는 자리 비움"), ("door_ring", "고리 + 고정 눈 도는 자리 비움"),
               ("door_trim", "고정 눈 도는 자리 비움"), ("glass_foam", "경첩판 혀 자리 따냄")):
    PARTS[_n]["shape"] = _h10(_n)
    PARTS[_n].pop("check_shape", None)
    PARTS[_n]["note"] = PARTS[_n].get("note", "") + " | 01-02 경첩 Ø10 꼴: " + _m
PARTS["hinge_pin"]["material"] = "STS304 Ø10"
_hw = cq.importers.importStep(os.path.join(_H10, "hinge_washer_x2.step")).val().Solids()
for _i, _s in enumerate(sorted(_hw, key=lambda q: q.Center().z)):
    add(f"hinge_washer_{_i + 1}", _s, "STS 물결 와셔 14.5/18, 눌린 높이 1.5", "사서 씀", 27, kind="cots", nohole=True,
        note="01-02 경첩 접지 길: 고정 눈 도금 면 <-> 문 쪽 눈 맨 금속 면을 바로 이음 (부시를 안 거침)")
for _jj in _J:
    if _jj["name"] in ("scr_hinge_523_454", "scr_hinge_523_606"):
        _z = 442.0 if _jj["name"].endswith("454") else 618.0
        _jj["name"] = f"scr_hinge_518_{int(_z)}"; _jj["p"] = (518.0, _jj["p"][1], _z)
_fp = PARTS["front_panel"]["shape"]
for _x, _z, _dd in ((523.0, 454.0, 7.0), (523.0, 606.0, 7.0), (517.0, 448.0, 10.0), (517.0, 612.0, 10.0)):
    _fp = _fp.fuse(ycyl(_dd, 5.0, 5.8, _x, _z))
for _x, _z in ((518.0, 442.0), (518.0, 618.0)):
    _fp = _fp.cut(ycyl(5.5, 4.0, 7.0, _x, _z))
_fp = _fp.cut(ycyl(4.2, 4.0, 7.0, 517.0, 460.0)).cut(box(514.9, 519.1, 4.0, 7.0, 596.0, 604.0))
PARTS["front_panel"]["shape"] = _fp
PARTS["front_panel"]["note"] += " | 01-02 경첩 Ø10: 옛 바깥 나사·자리잡이 구멍 메움, 새 M5 (518, 442·618) Ø5.5, 자리잡이 둥근 Ø4.2 (517, 460)·긴 구멍 (517, 600)"
for _zz in ((447.5, 470.5), (589.5, 612.5)):
    for _pn in ("front_panel", "finger_guard"):
        PARTS[_pn]["shape"] = PARTS[_pn]["shape"].cut(box(527.3, 530.5, -0.5, 2.5, _zz[0], _zz[1]))
PARTS["hinge_tap_1"]["shape"] = PARTS["hinge_tap_1"]["shape"].cut(box(500.0, 545.0, -1.0, 5.0, 430.0, 630.0))
_J_all = list(_J)
_J[:] = [j for j in _J_all if j["name"] in ("scr_trim_26", "scr_trim_334")]
for (_a0, _a1, _dd) in _jh("hinge_door"):
    PARTS["hinge_door"]["shape"] = PARTS["hinge_door"]["shape"].cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
_J[:] = _J_all
import math as _m
for _n, _s in (("plug_lock_screw_bot", -1), ("plug_lock_screw_top", 1)):
    _u = V(_m.cos(_m.radians(300.0)), -_m.sin(_m.radians(300.0)), 0)
    _o = V(HX, HY, 530.0 + _s * 89.5)
    PARTS["hinge_pin"]["shape"] = PARTS["hinge_pin"]["shape"].cut(cq.Solid.makeCylinder(2.6, 3.0, _o + _u * 4.1, _u))
    PARTS[_n]["check_shape"] = cq.Solid.makeCylinder(1.6, 6.5, _o + _u * 4.2, _u)
PARTS["hinge_pin"]["note"] += " | 눌림 나사 자리 Ø5.2 깊이 0.9 둘 (생산기술: 자리 평면)"
for _z in (429.09, 630.91):
    PARTS["hinge_door"]["shape"] = PARTS["hinge_door"]["shape"].cut(ycyl(8.0, -32.0, -20.0, 506.9, _z))
PARTS["glass_foam"]["shape"] = PARTS["glass_foam"]["shape"].cut(PARTS["hinge_door"]["shape"])
for _n, _z0 in (("hinge_barrel_1", 430.0), ("hinge_barrel_2", 625.0)):
    PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(box(510.0, 514.0, -24.0, -20.0, _z0, _z0 + 5.0))
PARTS["hinge_door"]["note"] += " | 혀의 테 나사 기둥 자리 Ø8 (506.9, 429.1·630.9) 따냄"
# ---- 50. 01-02 00:5x 생산기술 16절 (인증 293절): 보강 상자가 경첩 나사와 따로 앞판에 묶이게 M3x8 낮은 머리 하나 (509, 575), 앞판 Ø3.6, 상자 오목 바닥 판 M3 탭; 반대쪽 같은 자리 (91, 485)
#   + 10·11절: 상자 앞 벽 (오목 바닥 판) 을 나사 둘레 위·아래 16, 문 구멍 쪽 12 로 넓힘 (앞판 0.8 나사 둘레 국부 항복 막음, 딤플·와셔판 안 씀). 왼쪽 앞판도 새 나사·자리잡이 자리로 (문 방향 바꾸기)
_tp = PARTS["hinge_tap_1"]["shape"]
for _a, _b in ((426.0, 432.2), (497.8, 501.0), (559.0, 562.2), (627.8, 634.0)):
    _tp = _tp.fuse(box(506.0, 543.0, 5.8, 7.4, _a, _b))
for _x, _z in ((518.0, 442.0), (518.0, 618.0), (528.0, 485.0), (528.0, 575.0)):
    _tp = _tp.cut(ycyl(4.2, 5.0, 8.0, _x, _z))
_tp = _tp.cut(ycyl(5.0, 5.0, 8.0, 517.0, 460.0)).cut(ycyl(5.0, 5.0, 8.0, 517.0, 600.0)).cut(ycyl(2.5, 5.0, 8.0, 509.0, 575.0))
PARTS["hinge_tap_1"]["shape"] = _tp
PARTS["hinge_tap_1"]["note"] += " | 01-02 앞 벽 넓힘 (나사 둘레 위·아래 16, 문 구멍 쪽 12, 앞판 쪽 모서리 R1 도면 글), M3 탭 (509, 575) = 상자 따로 잡이; 왼쪽은 같은 부품 180° (탭 (91, 485))"
_fp = PARTS["front_panel"]["shape"]
_fp = _fp.cut(ycyl(3.6, 4.0, 7.0, 509.0, 575.0)).cut(ycyl(3.6, 4.0, 7.0, 91.0, 485.0))
for _x, _z, _dd in ((77.0, 454.0, 7.0), (77.0, 606.0, 7.0), (83.0, 448.0, 10.0), (83.0, 612.0, 10.0)):
    _fp = _fp.fuse(ycyl(_dd, 5.0, 5.8, _x, _z))
for _x, _z in ((82.0, 442.0), (82.0, 618.0)):
    _fp = _fp.cut(ycyl(5.5, 4.0, 7.0, _x, _z))
_fp = _fp.cut(ycyl(4.2, 4.0, 7.0, 83.0, 600.0)).cut(box(80.9, 85.1, 4.0, 7.0, 456.0, 464.0))
PARTS["front_panel"]["shape"] = _fp
PARTS["front_panel"]["note"] += " | 01-02 상자 잡는 M3 구멍 Ø3.6 (509, 575)·(91, 485), 왼쪽 경첩 자리도 새 꼴 (M5 (82, 442·618), 자리잡이 둥근 (83, 600)·긴 (83, 460))"
joint("scr_hbox_m3", "M3x8 T10 낮은 머리 (Ø5.5, 높이 1.9 이하; 01-02 생산기술 16절: 보강 상자를 경첩 나사와 따로 앞판에 묶음, 고정 경첩을 바꿀 때 상자가 안 떨어짐), 0.6 ±0.1 N·m",
      (509.0, 4.0, 575.0), (0, 1, 0), 3, 8.0, 22, thread_into="hinge_tap_1", clamps=["front_panel"], pilot=2.5)
for _jj in _J:
    if _jj["name"] in ("scr_tng_77_454", "scr_tng_77_606"):
        _z = 442.0 if _jj["name"].endswith("454") else 618.0
        _jj["name"] = f"scr_tng_82_{int(_z)}"; _jj["p"] = (82.0, 5.0, _z)
        PARTS["hinge_tap_2"]["shape"] = PARTS["hinge_tap_2"]["shape"].cut(ycyl(4.2, 5.0, 14.0, 82.0, _z))
        PARTS["blank_cover"]["shape"] = PARTS["blank_cover"]["shape"].cut(ycyl(10.5, 1.8, 5.1, 82.0, _z))
    if _jj["name"] == "scr_hbox_m3":
        _jj["p"] = (509.0, 5.0, 575.0)
PARTS["hinge_tap_1"]["shape"] = PARTS["hinge_tap_1"]["shape"].cut(ycyl(2.5, 5.0, 14.0, 509.0, 575.0))
PARTS["hinge_tap_2"]["note"] += " | 01-02 나사 자리 (77, 454·606) -> (82, 442·618) (경첩 Ø10 꼴과 같은 자리, 문 방향 바꿔도 같은 구멍)"
# ---- 51. 01-02 01:2x 경첩 Ø10 2판: 27인치 건조기가 고친 묶음 (dryer27/cad/door540/ 01:08; 생산기술 hinge10_0102 다섯 + 인증 291절 접점 고리) 을 x -72.5 로 받음 (hp10/hinge10_24/make2.py -> v2/)
#   이어 누른 경첩판 (혀 4.5 뒤로, T0~T1 48~70 에서 이어짐), 핀 둘레 접점 고리 둘 (STS301 0.15, 고정 눈 안; 물결 와셔 뺌, 문 방향 바꿔도 같은 부품), 핀 끝 C2·둘레 홈 (눌림 나사 걸림)·양 끝 M4 빼는 나사산,
#   부시 턱 1.25 (위는 부시 턱이 문 무게), 막이 바깥 M5 자리에 강 통 둘. 보강 상자는 27인치 판 (x494~605.5) 이 24인치 옆판 밖으로 나가 안 받고 50절 것 그대로 (앞 벽 넓힘·M3 탭 같은 자리)
_V2 = os.path.join(_H10, "v2")
for _n in ("hinge_fixed", "hinge_pin", "hinge_bush_1", "hinge_bush_2", "hinge_barrel_1", "hinge_barrel_2", "pin_plug_1", "pin_plug_2",
           "plug_lock_screw_bot", "plug_lock_screw_top", "finger_guard", "hinge_door", "door_band", "door_ring", "door_trim", "glass_foam"):
    PARTS[_n]["shape"] = cq.importers.importStep(os.path.join(_V2, _n + ".step")).val()
    PARTS[_n].pop("check_shape", None)
    PARTS[_n]["note"] += " | 01-02 01:2x 2판 (27인치 고친 묶음)"
for _n in ("hinge_washer_1", "hinge_washer_2"):
    PARTS.pop(_n, None)
PARTS["hinge_pin"]["note"] += ": 끝 C2, 둘레 홈 폭 5 깊이 0.5 (±89.5), 양 끝 M4 깊이 8 (빼기), 겉 전착·칠 금지 (접점 고리 접지, 인증 291절)"
for _k, _s in enumerate(sorted(cq.importers.importStep(os.path.join(_V2, "hinge_contact_x2.step")).val().Solids(), key=lambda q: q.Center().z)):
    add(f"hinge_contact_{_k + 1}", _s, "STS301 강한 급 0.15, 폭 5.5, 물결 다섯 C 꼴", "프레스", 27, kind="custom", nohole=True,
        note="01-02 인증 291절: 경첩 접지 = 고정 눈 안에서 핀을 감싸는 접점 고리 (위아래 하나씩), 부시를 거치지 않음")
for _k, _s in enumerate(sorted(cq.importers.importStep(os.path.join(_V2, "guard_sleeve_x2.step")).val().Solids(), key=lambda q: q.Center().z)):
    add(f"guard_sleeve_{_k + 1}", _s, "강 통 8/5.3 x3.1 (도금)", "절단", 22, kind="cots", nohole=True,
        note="01-02 생산기술: 막이 (PA66) 바깥 M5 가 무는 자리에 강 통 (플라스틱 크리프 막음)")
for _jj in _J:
    if _jj["name"] in ("scr_hinge_518_442", "scr_hinge_518_618"):
        _jj["p"] = (518.0, -3.1, _jj["p"][2]); _jj["clamps"] = ["guard_sleeve_1" if _jj["p"][2] < 530 else "guard_sleeve_2", "hinge_fixed", "front_panel"]
    if _jj["name"].startswith("plug_lock"):
        pass
for _n, _s in (("plug_lock_screw_bot", -1), ("plug_lock_screw_top", 1)):
    _u = V(_m.cos(_m.radians(300.0)), -_m.sin(_m.radians(300.0)), 0)
    PARTS[_n]["check_shape"] = cq.Solid.makeCylinder(1.6, 6.4, V(HX, HY, 530.0 + _s * 89.5) + _u * 4.55, _u)
for _z in (429.09, 630.91):
    PARTS["hinge_door"]["shape"] = PARTS["hinge_door"]["shape"].cut(ycyl(8.0, -32.0, -20.0, 506.9, _z))
PARTS["glass_foam"]["shape"] = PARTS["glass_foam"]["shape"].cut(PARTS["hinge_door"]["shape"])
# ---- 52. 01-02 01:4x 자동 세척 자리를 모든 나라 공통 부품에 (생산기술 autowash2/4_confirmed: 나중에 넣으면 금형 두 번). 세척 부품 (밸브·호스·막대) 은 가지 branch_autowash 에만
#   윗하우징 앞 입술: 법률 89·89-5절 + 성능 값 = 아래 끝 z221.5 ±0.5 (옛 219.5, EP4407090B1 한 요소를 피해 핀 윗면 z220 보다 위), 벽째 1 mm 뒤로 y147.5~149.5 (핀 앞면 y150 과 틈 0.5, 닿지 않게 조립 공차 확인),
#   앞쪽 아래 모서리 45° x1.5 (벽 두께 안), 뒤 모서리 R0.2 이하, 꺾은 턱·홈통 없음. ㄷ 고리 둘 (x255·345, 생산기술 ②), 아래 하우징 왼 벽 위가 트인 U 홈 + 그로밋 (가운데 마개 꽂은 채, 모든 나라 같은 부품),
#   살창 윗면 받침 턱 둘, 필터 2 카세트 위 뒤 모서리 턱·스펀지 위 모서리 따냄. 바닥판은 밸브 받침 발 자리만 비워 둠 (공통 판에 구멍·자국 없음)
_WNY, _WNZ = 142.5, 242.0
_up = PARTS["hp_module_upper"]["shape"].cut(box(174.5, 430.3, 146.3, 148.7, 219.3, 245.0))
_lip = box(174.5, 430.3, 147.5, 149.5, 221.5, 245.0)
_chf = cq.Workplane("YZ", origin=(174.0, 0, 0)).polyline([(147.4, 221.4), (149.0, 221.4), (147.4, 223.0)]).close().extrude(257.0).val()
_up = _up.fuse(_lip.cut(_chf))
for _x in (255.0, 345.0):
    _hk = box(_x - 3.0, _x + 3.0, _WNY - 4.2, 149.5, _WNZ + 3.0, 247.5).fuse(box(_x - 3.0, _x + 3.0, 147.5, 149.5, 240.0, 247.5)).fuse(box(_x - 3.0, _x + 3.0, _WNY - 4.2, _WNY - 3.0, 238.6, _WNZ + 3.0))
    _up = _up.fuse(_hk.cut(cq.Solid.makeCylinder(3.0, 20.0, V(_x - 10.0, _WNY, _WNZ), V(1, 0, 0))))
PARTS["hp_module_upper"]["shape"] = _up.clean()
PARTS["hp_module_upper"]["note"] += " | 01-02 세척 공통: 앞 입술 y147.5~149.5·아래 끝 z221.5 ±0.5 (법률 89-5, 핀 윗면 z220 위)·앞 아래 45°x1.5, 입술 밑 ㄷ 고리 둘 (x255·345)"
PARTS["hp_module_lower"]["shape"] = PARTS["hp_module_lower"]["shape"].cut(cq.Solid.makeCylinder(5.0, 6.0, V(148.0, _WNY, _WNZ), V(1, 0, 0))).cut(box(148.0, 154.0, _WNY - 5.0, _WNY + 5.0, _WNZ, 250.0))
PARTS["hp_module_lower"]["note"] += " | 01-02 왼 벽 위가 트인 U 홈 (세척 그로밋, 모든 나라 같은 금형)"
def _dprof(r, flat, x0, x1):
    return cq.Solid.makeCylinder(r, x1 - x0, V(x0, _WNY, _WNZ), V(1, 0, 0)).cut(box(x0 - 1, x1 + 1, _WNY - r - 1, _WNY + r + 1, _WNZ + flat, _WNZ + r + 1))
_gr = cq.Solid.makeCylinder(5.0, 3.0, V(150.0, _WNY, _WNZ), V(1, 0, 0)).fuse(box(150.0, 153.0, _WNY - 5.0, _WNY + 5.0, _WNZ, 245.0))
_gr = _gr.fuse(cq.Solid.makeCylinder(6.5, 1.0, V(149.0, _WNY, _WNZ), V(1, 0, 0))).fuse(cq.Solid.makeCylinder(6.5, 1.0, V(153.0, _WNY, _WNZ), V(1, 0, 0)))
_gr = _gr.cut(box(140, 160, _WNY - 10, _WNY + 10, 245.0, 252)).cut(box(152.99, 160, 147.3, 152, 230, 252))
add("wash_grommet", _gr.cut(_dprof(3.0, 2.2, 140.0, 160.0)), "EPDM 그로밋 (D 꼴 안 구멍, 양쪽 입술)", "성형", 4, kind="custom", nohole=True,
    note="01-02 모든 나라 공통 (모듈 공급사가 끼워 헬륨·기밀 시험). 세척 없는 판은 가운데 마개를 꽂은 채 출하")
add("wash_grommet_plug", _dprof(3.0, 2.2, 149.5, 153.5), "EPDM 가운데 마개 (그로밋과 얇은 살로 이어 성형)", "성형", 4, kind="custom", nohole=True,
    note="01-02 세척 없는 판: 그대로. 세척 판 (호주·유럽·영국): 라인에서 뜯고 막대를 넣음")
_eg = PARTS["evap_guard"]["shape"]
for _x0 in (253.5, 343.5):
    _eg = _eg.fuse(box(_x0, _x0 + 8.0, 140.0, 146.0, 234.0, 238.9).cut(_eg))
PARTS["evap_guard"]["shape"] = _eg
PARTS["evap_guard"]["note"] += " | 01-02 윗면 받침 턱 둘 (x253.5~261.5·343.5~351.5, 윗면 z238.9; 세척 막대 받침, 모든 나라 같은 금형; 처음 x251 자리는 구멍 x251·341 물줄기를 막아 2.5 옮김)"
PARTS["plinth_sponge"]["shape"] = PARTS["plinth_sponge"]["shape"].cut(box(160.0, 440.0, 137.0, 140.0, 238.0, 241.0))
PARTS["plinth_filter_cassette"]["shape"] = PARTS["plinth_filter_cassette"]["shape"].cut(box(150.0, 450.0, 136.2, 140.0, 238.5, 243.0))
_sol = sorted(PARTS["hp_module_upper"]["shape"].Solids(), key=lambda q: -q.Volume())
_up = _sol[0]
for _q in _sol[1:]:
    _b = _q.BoundingBox()
    _up = _up.fuse(_q).fuse(box(_b.xmin, _b.xmax, _b.ymin, 147.7, _b.zmin, _b.zmax))
PARTS["hp_module_upper"]["shape"] = _up.clean()
PARTS["hp_module_upper"]["note"] += " | 입술 앞 걸림 혹 둘 (x197~209·395~407) 을 뒤로 1 mm 늘려 새 입술에 붙임"
print("hp_module_upper solids", len(PARTS["hp_module_upper"]["shape"].Solids()))
# ---- 53. 01-02 02:0x 문 묶음 0102b: 생산기술 bundle_0102 (상자 앞 벽 한 평면 y5.8, x494·z416~644, 센서 마개 z454~474 트기; 옛 자리잡이 긴 구멍이 새 M5 탭과 겹치던 것 메움)
_tp = PARTS["hinge_tap_1"]["shape"].cut(box(490.0, 545.0, 4.0, 5.8, 410.0, 650.0))
_pl = box(494.0, 543.0, 5.8, 7.4, 416.0, 501.0).fuse(box(494.0, 543.0, 5.8, 7.4, 559.0, 644.0)).cut(ycyl(431.0, 0.0, 10.0, 300.0, 530.0)).cut(box(487.5, 512.0, 5.0, 7.5, 454.0, 474.0))
_tp = _tp.fuse(_pl)
for _x, _z, _dd in ((518.0, 442.0, 4.2), (518.0, 618.0, 4.2), (528.0, 485.0, 4.2), (528.0, 575.0, 4.2), (517.0, 460.0, 5.0), (517.0, 600.0, 5.0), (509.0, 575.0, 2.5)):
    _tp = _tp.cut(ycyl(_dd, 5.0, 14.0, _x, _z))
PARTS["hinge_tap_1"]["shape"] = _tp.clean()
PARTS["hinge_tap_1"]["note"] += " | 0102b: 앞 벽 y5.8 한 평면 x494~543 z416~644 (문 구멍 Ø431 밖, 센서 마개 z454~474 틈), 옛 자리잡이 (517, 448·612) 메움"
print("hinge_tap_1 solids", len(PARTS["hinge_tap_1"]["shape"].Solids()))
# ---- 54. 01-02 02:1x 경첩판을 ±57.8° 까지 (생산기술 hinge10_0102 22절, QA 0102 집중 자리 (440, −25, 365) = 경첩판이 약 50° 에서 끝나던 모서리): 반지름 201~217.5, y−28~−25 (판 3.0),
#   C 꼴 테 바닥 (y−25~−23.4) 뒤에 겹침. 레이저 겹침 용접 줄 한쪽 둘 (도면 글): r205 37~57°, r213 51.5~57°, 테 끝에서 약 5 mm 에 시작 (+0.03 $). 끝 모서리 R3
def _sect(r0, r1, y0, y1, a0, a1, cx=300.0, cz=530.0):
    return cq.Workplane("XZ", origin=(0, y0, 0)).transformed(offset=(cx, cz, 0)).circle(r1).circle(r0).extrude(-(y1 - y0)).val().intersect(
        cq.Workplane("XZ", origin=(0, y0 - 1, 0)).polyline([(cx, cz)] + [(cx + 400 * math.cos(math.radians(a0 + (a1 - a0) * k / 12)), cz + 400 * math.sin(math.radians(a0 + (a1 - a0) * k / 12))) for k in range(13)]).close().extrude(-(y1 - y0 + 2)).val())
_hd = PARTS["hinge_door"]["shape"]
for _a0, _a1 in ((28.0, 57.8), (-57.8, -28.0)):
    _hd = _hd.fuse(_sect(201.0, 217.5, -28.0, -25.0, _a0, _a1))
_hd = _hd.clean()
_ed = []
for _q in _hd.Edges():
    _b = _q.BoundingBox()
    if _q.geomType() == "LINE" and abs(_b.ylen - 3.0) < 0.02 and _b.xlen < 0.01 and _b.zlen < 0.01:
        _c = _q.Center(); _r = math.hypot(_c.x - 300.0, _c.z - 530.0); _ang = abs(math.degrees(math.atan2(_c.z - 530.0, _c.x - 300.0)))
        if abs(_ang - 57.8) < 0.3 and (abs(_r - 201.0) < 0.3 or abs(_r - 217.5) < 0.3):
            _ed.append(_q)
_rr = 0
for _R in (3.0, 2.0, 1.0):
    try:
        _k = _hd.fillet(_R, _ed); assert _k.isValid(); _hd = _k; _rr = _R; break
    except Exception:
        pass
PARTS["hinge_door"]["shape"] = _hd
PARTS["hinge_door"]["note"] += f" | 0102b ±57.8° 늘림 (r201~217.5), 끝 모서리 R{_rr:g} ({len(_ed)} 곳), 레이저 줄 r205 37~57°·r213 51.5~57° 한쪽 둘"
print("hinge_door ext", len(_ed), _rr, len(_hd.Solids()))
# 원통과 고정 눈 틈 0.15 -> 0.5 (인증 297 ②, 생산기술 22절 ②): 고정 눈이 지나는 구간만 안 반지름 9.5
for _n, _zz in (("hinge_barrel_1", (447.0, 471.0)), ("hinge_barrel_2", (589.0, 613.0))):
    PARTS[_n]["shape"] = PARTS[_n]["shape"].cut(cq.Solid.makeCylinder(9.5, _zz[1] - _zz[0], V(HX, HY, _zz[0]), V(0, 0, 1)))
    PARTS[_n]["note"] += " | 0102b 고정 눈 구간 안 반지름 9.5 (틈 0.5)"
_J_all = list(_J)
_J[:] = [j for j in _J_all if j["name"].startswith("scr_hdoor_")]
for (_a0, _a1, _dd) in _jh("hinge_door"):
    PARTS["hinge_door"]["shape"] = PARTS["hinge_door"]["shape"].cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
_J[:] = _J_all
# ---- 55. 01-02 02:3x 27인치 02:1x 판 받음 (make2 다시: 막이 높은 벽 y−27.5·안쪽 홈 메움, 원통 눈 용접 살 자리, 문 고리 가운데 끝 ±31 을 x513 까지 3 mm 물림 = 닫힌 문과 막이 12 mm, 마개 M3 막힌 구멍)
#   + 앞판 오목 바깥 가장자리를 문 가운데 (300, 530) 에서 반지름 278 (y0 면), 높이는 생산기술 23절대로 ±160 (z370~690; 27인치 ±176 은 24인치 물통 앞면과 겹침), 양쪽. 디자인 손가락 판정 전 (묶음은 그 뒤)
import sys as _sys
if "/mnt/project-files/dryer27/cad" not in _sys.path:
    _sys.path.insert(0, "/mnt/project-files/dryer27/cad")
import hinge10 as _H10m
def _zlim(g=0.0, hz=160.0):
    _k = math.tan(math.radians(10))
    _p = [(-9, hz + 9 * _k + g), (6.5, hz - 6.5 * _k + g), (6.5, -hz + 6.5 * _k - g), (-9, -hz - 9 * _k - g)]
    return cq.Workplane("YZ").polyline([(y, 530.0 + z) for y, z in _p]).close().extrude(700).val()
_fp = PARTS["front_panel"]["shape"]
# 01-02 04시 (생산기술 0102c ②, 디자인 손가락 ①②): 27인치 hinge10 03:56 판 (lobe R278 ±160 위아래 끝 R3, 안쪽 끝 벽 RM 0.95 비탈, 문 구멍 턱은 오목 안에서 뒤로 3 mm) 을 24인치 값으로
#   오른쪽 = 27인치 −72.5, 왼쪽 −13.5. 문 구멍 r190, 턱 강판 0.8 (r190~190.8). 오목 안에서는 앞으로 선 턱 없음 (오목 전체 ±160 에서 y5 앞에 턱 없음)
_opf = ycyl(380.0, -9.0, 20.0, 300.0, 530.0)
_RM = _H10m.RM
def _pzp(pts, a, b):
    return cq.Workplane("XY").workplane(offset=a).polyline(pts).close().extrude(b - a).val()
def _rim24(sd):
    _X = (lambda u: 474.0 + u) if sd > 0 else (lambda u: 126.0 - u)
    _far = _X(40.0)
    _pl = [(_X(0), 0.0), (_X(_RM * 5), 5.0), (_far, 5.0), (_far, 8.0), (_X(_RM * 5), 8.0), (_X(0), 5.0)]
    if sd < 0:
        _pl = _pl[::-1]
    return ycyl(381.6, -1.0, 20.0, 300.0, 530.0).cut(ycyl(380.0, -2.0, 21.0, 300.0, 530.0)).intersect(_pzp(_pl, 440.0, 620.0))
for _sd, _dx in ((1, -72.5), (-1, -13.5)):
    _T = V(_dx, 0, 0)
    _old = ycyl(382.6, -1.0, 7.0, 300.0, 530.0).intersect(box(474.0, 600.0, -1.0, 7.0, 0.0, 999.0) if _sd > 0 else box(0.0, 126.0, -1.0, 7.0, 0.0, 999.0))
    _cav = _H10m.cavity(0, -9.0, 0.0).translate(_T).intersect(_H10m.inner(_sd).translate(_T)).cut(_opf)
    _out = _H10m.cavity(0, 0.0, 0.8).translate(_T).intersect(_H10m.inner(_sd, 0.8, 0.0).translate(_T)).cut(_opf)
    _fp = _fp.cut(_old).fuse(_out).fuse(_rim24(_sd)).cut(_cav)
PARTS["front_panel"]["shape"] = max(_fp.clean().Solids(), key=lambda q: q.Volume())
PARTS["front_panel"]["note"] += " | 01-02 04시 오목: 27인치 hinge10 lobe (R278, ±160, 끝 R3) + 안쪽 끝 비탈 RM 0.95 (x474 / x126 부터), 문 구멍 턱은 오목 안에서 바닥 뒤로 3 mm (y5~8.8, 강판 0.8), 비탈에서 5 -> 3 으로 이음 (생산기술 0102c ②, 디자인 손가락)"
print("front_panel solids", len(_fp.clean().Solids()))
_fp = PARTS["front_panel"]["shape"]
for _x, _z in ((518.0, 442.0), (518.0, 618.0), (528.0, 485.0), (528.0, 575.0), (82.0, 442.0), (82.0, 618.0)):
    _fp = _fp.cut(ycyl(5.5, 3.0, 7.0, _x, _z))
for _x, _z in ((509.0, 575.0), (91.0, 485.0)):
    _fp = _fp.cut(ycyl(3.6, 3.0, 7.0, _x, _z))
_fp = _fp.cut(ycyl(4.2, 3.0, 7.0, 517.0, 460.0)).cut(box(514.9, 519.1, 3.0, 7.0, 596.0, 604.0)).cut(ycyl(4.2, 3.0, 7.0, 83.0, 600.0)).cut(box(80.9, 85.1, 3.0, 7.0, 456.0, 464.0))
for _zz in ((447.5, 470.5), (589.5, 612.5)):
    _fp = _fp.cut(box(527.3, 530.5, -0.5, 2.5, _zz[0], _zz[1]))
PARTS["front_panel"]["shape"] = _fp
_fp = PARTS["front_panel"]["shape"]
_fp = _fp.cut(ycyl(16.3, 3.0, 7.0, 502.5, 464.0)).cut(box(505.9, 514.1, 3.0, 7.0, 522.0, 538.0))
_fp = _fp.cut(box(90.4, 106.4, 3.0, 7.0, 587.5, 604.5)).cut(box(85.0, 96.0, 3.0, 7.0, 523.0, 537.0))
PARTS["front_panel"]["shape"] = _fp
PARTS["blank_cover"]["shape"] = cq.importers.importStep("/mnt/project-files/dryer27/cad/door540/blank_cover.step").val().translate(V(-13.5, 0, 0))
PARTS["blank_cover"]["note"] += " | 0102c 27인치 02:1x 덮개를 x −13.5 (24·27 금형 하나; 틈 0.5·R2·옆면 10도·면 0~0.3 낮게는 27인치 다음 판)"
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(510.5, 515.0, -0.5, 5.0, 434.0, 626.0)).cut(box(89.6, 106.4, 3.0, 7.0, 587.5, 604.5))
PARTS["front_panel"]["note"] += " | 문 구멍 둘레 솟은 턱을 고정 경첩 바닥 자리 (x510.5~515, z434~626) 에서 지움 (27인치 판은 턱과 경첩 사이가 26 mm 라 없던 일)"
PARTS["door_ring"]["shape"] = PARTS["door_ring"]["shape"].cut(box(513.0, 524.5, -28.0, -16.0, 493.0, 567.0))
PARTS["door_ring"]["note"] += " | 0102c 가운데 끝 3 mm 물림 ±37 (x513; 27인치 03:1x 덧고침: 높이 31 모서리~막이 끝 비스듬히 10.05 였음, 모든 방향 12 이상)"
for _za, _zb in ((452.3, 465.4), (594.6, 607.7)):
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(121.0, 125.6, -0.5, 5.0, _za, _zb))
PARTS["front_panel"]["note"] += " | 0102c 24인치 문 구멍 턱 (r190~191.2) 이 공통 마개 덮개 귀 (x121.5~125.1, z453~465·595~607) 와 겹쳐 턱을 그 자리만 따냄 (덮개 밑, 디자인 확인)"
PARTS["door_ring"]["shape"] = PARTS["door_ring"]["shape"].cut(box(513.0, 524.5, -28.0, -16.0, 488.0, 572.0))
PARTS["door_ring"]["note"] += " | 0102c 물림을 ±42 까지 (±37 끝 모서리 (518.3, −23.8, 493) ~ 막이 11.5 mm 로 12 미달, 모든 방향 거리로 잼)"
# ---- 56. 01-02 04:4x 물통 하우징 넘침 길 새 꼴 (인증 307-2, QA 어림, 생산기술 overflow_groove_0102.md 의 "앞쪽 출구, 앞으로 갈수록 깊게 = 부품 하나", 법률 102절 됨)
#   옛 골 (x19.5~23.5, 폭 4, 뒤로 1°, 출구 Ø5 y470) 은 한 줄 약 4 mL/s 이고 금형에서 안 빠짐 (뒤로 갈수록 깊음) -> 메움.
#   새 골 두 줄 G1 x19~34, G2 x37~52 (폭 15, 사이 살 3), 바닥 y360 z690 -> y66 z679 (앞으로 2.14° 내리막: 하우징 속 코어가 앞으로 빠짐), 살 2.
#   출구: 골 앞 끝 바닥에 Ø11 세로 구멍 둘 (26.5·44.5, y74), 바깥 꼭지 Ø14.5/11 z664~679 (밑 금형 판의 핀으로 뚫음, 비탈 바닥에서 맞닿음).
#   유량 어림 (매닝 n 0.011): 한 줄 22 mL/s 에서 골 물 깊이 약 4.3 (y300 에서 골 깊이 5.2); 출구 Ø11 하나로 22 mL/s 면 물 높이 7.6 (z686.6, 앞 턱 z694.5 보다 7.9 낮음), 둘이면 4.3.
#   두 출구는 PP 모음 관 (overflow_manifold, z657 안지름 12) 에서 합쳐 호스 하나 (Ø16/12) 로 하우징 밑을 뒤로 2° 내려가 (x22, 드럼 띠 x35 밖) 옛 길 (x10, y470) 로 섬프에.
#   물 전극은 두 줄 꼴이라 자리만 남김 (인증 307-2 ②): 골 앞 끝 사이 살 (35.5, 70) 밑.
_th = PARTS["tank_housing"]["shape"]
_th = _th.fuse(box(18.5, 24.5, 63.0, 562.0, 683.0, 693.0).cut(_th).intersect(box(18.0, 25.0, 62.0, 563.0, 683.0, 693.0)))
_th = _th.cut(box(18.0, 25.0, 62.0, 563.0, 660.0, 691.0).cut(box(16.0, 18.0, 62.0, 563.0, 660.0, 700.0))).fuse(box(18.0, 25.0, 63.0, 562.0, 691.0, 693.0))
def _gprism(x0, x1, dz, top):
    _pts = [(64.0, 679.0 - dz), (360.0, 690.0 - dz), (372.0, top), (64.0, top)]
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(_pts).close().extrude(x1 - x0).val()
# 04:47 생산기술 안으로 바꿈: 골은 따로 찍는 조각 (overflow_groove, PP, 하우징 바닥 구멍 x18.5~53.5 y58.6~372 에 밑에서 열판 접합; 접합선은 골 바닥 위 z691~693 둘레라 인증 307-2 ⑥ 맞음)
#   조각 = 세로 골 둘 + 앞 끝 가로 골 (y64~73, 폭 9, 바닥 z679; 세로 골 앞 끝의 두 출구로 바로 이어짐, 막다른 곳 없음) + 앞 벽 (y58.6~64) 윗면 z692.0 (바닥보다 1.0 낮음, 솟은 것 없음)
#   다른 시장 조각은 앞 벽 위 끝막이 턱 (x33~41, y62~64, z695.5; 190 mm 멈춤) 을 더함 (조각만 두 가지, 하우징 하나). 미국판 조각 = 턱 없음 + US 글자 (x33~41, y67~79 자리는 골이라 조각 앞 벽 윗면에).
_th = _th.cut(box(18.5, 53.5, 58.0, 372.0, 660.0, 696.0))
_og = _gprism(18.5, 53.5, 2.0, 693.0).fuse(box(18.5, 53.5, 61.8, 66.0, 677.0, 693.0)).fuse(box(18.5, 53.5, 58.6, 61.8, 689.6, 693.0))
# 출구 2 자리: 가로 골을 x20.5~32.5, y63.5~75 로 넓힌 주머니 (Ø11). 앞 칸막이 판 (y≤61, 구멍 아래 끝 z689) 과 드럼·펠트 (x≥40, z672 아래) 를 피해 두 출구를 모두 x26.5 에
_og = _og.fuse(box(19.0, 34.0, 61.8, 78.0, 677.0, 679.0).cut(_og))
for _x0, _x1 in ((19.0, 34.0), (37.0, 52.0)):
    _og = _og.cut(_gprism(_x0, _x1, 0.0, 694.0))
_og = _og.cut(box(19.0, 52.0, 64.0, 73.0, 679.0, 694.0)).cut(box(20.5, 32.5, 63.5, 76.5, 679.0, 694.0)).cut(box(18.0, 54.0, 58.0, 64.0, 692.0, 694.0))
for _y in (70.5, 85.0):
    _og = _og.fuse(_zt(14.5, 11.0, 664.0, 679.5, 26.5, _y).cut(_og)).cut(_zc(11.0, 660.0, 682.0, 26.5, _y))
_og = _og.fuse(box(33.0, 41.0, 62.0, 64.0, 692.0, 695.5))
PARTS["tank_housing"]["shape"] = max(_th.clean().Solids(), key=lambda q: q.Volume())
PARTS["tank_housing"]["check_shape"] = PARTS["tank_housing"]["shape"].cut(box(29.5, 42.5, 531.5, 543.0, 693.0, 695.6))
print("tank_housing solids", len(_th.clean().Solids()))
PARTS["tank_housing"]["note"] = PARTS["tank_housing"].get("note", "") + " | 01-02 넘침 골은 따로 찍는 조각 overflow_groove 로 (바닥 구멍 x18.5~53.5 y58.6~372, 밑에서 열판 접합). 옛 골 (폭 4, 뒤로 1°, Ø5) 과 그 자리 앞 턱·끝막이 턱은 조각으로 옮김. 바닥면은 조각 쪽으로 1° 낮춤 (모델은 평면)"
add("overflow_groove", max(_og.clean().Solids(), key=lambda q: q.Volume()), "PP (하우징과 같은 수지)", MOLD + " + 열판 접합 (생산기술 overflow_groove_0102.md: 슬라이드 없음, +0.25~0.35 $, 금형·지그 약 1.2만 $)", 19,
    note="01-02 넘침 골 조각: 세로 두 줄 (x19~34·37~52, 폭 15, 사이 살 3, 바닥 y360 z690 -> y76 z679.3 = 앞으로 2.14°) + 앞 가로 골 (y64~73, 폭 9 = 물통 발 평평한 길이 14 의 1/1.5 이하·QA 8 이상, 바닥 z679) + 출구 Ø11 둘 (x26.5: 가로 골 주머니 y70.5 + 세로 골 G1 y85, 꼭지 Ø14.5/11 z664~679.5). 앞 벽 윗면 z692.0 (바닥 z693 보다 1.0 낮음: 공차 ±0.2·평평함 ±0.3 넣어도 0.5 남음; 물통 뒤 발 z694 와 2.0 띄움). 어림: 한 줄 막혀도 22 mL/s 에서 출구 물 높이 z686.6 (앞 끝 모서리 z692.0 보다 5.4 낮음, 인증 307-4 기준 3 mm), 합 33 mL/s 에서 두 출구 약 4.3 위 z683.3. 끝막이 턱 (x33~41, y62~64, z695.5) 은 다른 시장 조각만; 미국판 조각은 턱 없음 + 앞 벽 윗면 US 글자. 물 오는 쪽 모서리 R1, 앞 벽 안쪽은 날카롭게 (도면)")
_mf = _pipe([(26.5, 70.5, 662.5), (26.5, 70.5, 656.5), (26.5, 85.0, 655.5)], 16.0, 12.0).fuse(_zt(16.0, 12.0, 640.0, 662.5, 26.5, 85.0))
PARTS.pop("tank_overflow_probe", None)
add("overflow_manifold", _mf, "PP", MOLD, 19, note="01-02 넘침 모음 관: 하우징 꼭지 둘 (Ø14.5/11, 아래 끝 z664) 과 0.5 띄워 실리콘 토막 (안 12) 으로 잇고, 왼쪽 끝에서 넘침 호스로. 안지름 12 (인증 307-3: 출구 11 뒤로 좁아지지 않게 11 이상, 권함 12). 이음 30 kPa 1분")
PARTS.pop("hose_overflow", None)
add("hose_overflow", _pipe([(26.5, 85.0, 640.0), (26.5, 85.0, 636.0), (22.0, 100.0, 634.0), (22.0, 430.0, 622.0), (11.0, 452.0, 607.0), (11.0, 452.0, 100.0), (11.0, 370.0, 100.0), (112.0, 370.0, 100.0), (112.0, 370.0, 88.0)], 16, 12),
    "실리콘 Ø16/12", "표준품", 20, kind="cots",
    note="01-02 넘침 귀환 호스 안지름 12 (인증 307-3: 출구 Ø11 뒤로 좁아지지 않게; 낮은 곳 없이 계속 내려감). 모음 관에서 하우징 밑을 뒤로 2° 내림 (x22, z634 -> 622; 드럼 띠·통은 x35 안쪽) -> 왼옆판 x10 으로 섬프 덮개 Ø20 구멍 위 z88 (평소 수면 위) (물봉 없음). 꺾임 없음, 전기함 (x20~132, y15~307, z151 이하) 위를 안 지남 (z100 가로 구간은 y370)")
for _k in range(3):
    _n = f"hose_overflow_clip_{_k + 1}"
    _z = (575.0, 400.0, 200.0)[_k]
    PARTS.pop(_n, None)
    add(_n, _zt(20, 16.8, _z - 8, _z, 11, 452).fuse(box(0.9, 2.9, 448, 456, _z - 8, _z)), "PA66", "표준품 호스 걸이 Ø16 (왼옆판 Ø6 구멍 y452 로 옮김 (y470 은 사이펀 관), 옆판 부분조립)", 12, kind="cots")
PARTS["sump_cover"]["shape"] = PARTS["sump_cover"]["shape"].cut(_zc(20.0, 78.0, 84.0, 112.0, 370.0))
# ---- 57. 01-02 04시 생산기술 0102c ①: hinge_tap_1 = 27인치 새 상자 (03:18, 앞 벽 전체 y5.8 한 평면, 탭 입구 C0.5) 를 폭만 줄여 (hinge10_24/tapbox24.py). 구멍 13 자리 옛 상자와 같음
PARTS["hinge_tap_1"]["shape"] = cq.importers.importStep(os.path.join(_H10, "v2", "hinge_tap_1_24.step")).val()
PARTS["hinge_tap_1"]["note"] += " | 01-02 04시: 27인치 03:18 상자를 x −72.5, x580~593.5 의 고른 단면 13.5 를 빼 폭 98 (앞 벽 y5.8 한 평면, 두께 하나)"
# ---- 58. 01-02 04시 디자인 손가락 ②③ + 생산기술 (dryer27/mfg/hinge10_0102.md 30절): 문 고리 뒤 경첩 쪽 틈 메움 살 (가운데 끝 1.3 더 물림은 거둠)
#   살 겉 윤곽 (디자인 값, 24·27 같음): 축 (525, −22) 기준 x −13.9~−10.6, y −24~−17.4, 높이 530 ± 58.5~85. 1.2 살 둘 + 사이 0.9 비움 (통살은 꺼짐), 두 끝은 이음 (뜬 끝 없음), 경첩판과 0.5 띄움
_hd = PARTS["hinge_door"]["shape"]
_rg = PARTS["door_ring"]["shape"]
for _s in (1, -1):
    _za, _zb = sorted((530.0 + _s * 58.5, 530.0 + _s * 85.0))
    _rib = box(511.1, 514.4, -24.0, -18.8, _za, _zb).cut(box(512.3, 513.2, -24.1, -20.0, _za + 1.2, _zb - 1.2))
    for _dx, _dy in ((0, 0), (0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5), (0.35, 0.35), (-0.35, 0.35), (0.35, -0.35), (-0.35, -0.35)):
        _rib = _rib.cut(_hd.translate(V(_dx, _dy, 0)))
    _rg = _rg.fuse(_rib)
# (가운데 끝 1.3 더 물림은 디자인 04:12 에 거둠: 틀어진 문에서 오히려 나빠짐 106 -> 318. ±42 x513 그대로)
PARTS["door_ring"]["shape"] = max(_rg.clean().Solids(), key=lambda q: q.Volume())
print("door_ring solids", len(_rg.clean().Solids()))
PARTS["door_ring"]["note"] += " | 01-02 04시: 경첩 쪽 틈 메움 살 (x511.1~514.4, y−24~−18.8 (27인치 05:0x: 뒷면 −17.4 에서 막이와 11.0 이라 얕힘), z471.5~445 / 588.5~615; 1.2 살 둘 사이 0.9, 끝 이음, 경첩판 0.5 띄움; 디자인 손가락 5.6 mm)"
# ---- 59. 01-02 04시: 52절에서 윗하우징·스펀지·막이 모양을 바꾼 뒤 check_shape 가 옛 모양으로 남아 검사가 새 입술을 못 봤음 (세척 가지 검사에서 찾음: 입술 ~ 막이 네모 너트 60 mm³ 둘)
#   -> 입술을 너트 자리 (x203·401, z229 둘레) 만 따내고 check_shape 를 새 모양에서 다시 만듦
_up = PARTS["hp_module_upper"]["shape"]
for _x in (203.0, 401.0):
    _up = _up.cut(box(_x - 4.0, _x + 4.0, 147.3, 149.7, 225.2, 234.0))
PARTS["hp_module_upper"]["shape"] = _up
PARTS["hp_module_upper"]["check_shape"] = _up.cut(PARTS["capillary_tube"]["shape"]).cut(PARTS["capillary_foam"]["shape"])
PARTS["hp_module_upper"]["note"] += " | 01-02 입술 따냄 x199~207·397~405 z225.2~234 (막이 M4 네모 너트 DIN 562 자리, 0.5 띄움; 세척 구멍 x206 물줄기는 z235.3 에 닿아 따낸 곳 위)"
PARTS["plinth_sponge"]["check_shape"] = PARTS["plinth_sponge"]["shape"].cut(PARTS["plinth_filter_cassette"]["shape"]).cut(PARTS["evap_guard"]["shape"])
PARTS["ts_R_gasket"]["check_shape"] = PARTS["ts_R_gasket"]["shape"].cut(PARTS["evap_guard"]["shape"])
print("upper solids", len(_up.clean().Solids()))
# ---- 60. 01-02 04시 디자인 2안 + 생산기술 overflow_dish_0102.md + 법률 101절: 물통 윗면 넘침 표시 골 (반달 x66~108, y281~337, 깊이 1.5, 벽 30도 아래 비탈, 가득 2.05 mL)
#   design/step_tank/dish_ref.step (깎는 덩어리) 를 몸통에서 빼고, 같은 덩어리를 윗살 두께 1.8 만큼 내려 붙임 (안팎을 함께 내림, 살 1.8 그대로). 물 구멍 둘레 r14 는 842 그대로. 센서·가장자리 홈·거름망 없음
_dref = cq.importers.importStep(os.path.join(_D2, "..", "step_tank", "dish_ref.step")).val()
_wt = PARTS["water_tank"]["shape"].Solids()
_wt[0] = _wt[0].cut(_dref).fuse(_dref.translate(V(0, 0, -1.8)).cut(_wt[0])).clean()
_wt[0] = max(_wt[0].Solids(), key=lambda q: q.Volume())
# 01-02 04:49 생산기술·법률 102-5: 물통 뒤 발 앞뒤 14 -> 18 (y537~555, 모서리 R1): 가로 골 폭 9 의 2.0배 (법률 1.5배 이상)
_ft = _wt[10]
_fb = _ft.BoundingBox()
_wt[10] = _ft.fuse(box(_fb.xmin, _fb.xmax, 537.0, _fb.ymin + 0.5, _fb.zmin, _fb.zmax)).clean()
try:
    _wt[10] = cq.Workplane().add(_wt[10]).edges("|X").edges("<Y").fillet(1.0).val()
except Exception:
    pass
PARTS["water_tank"]["shape"] = cq.Compound.makeCompound(_wt)
PARTS["water_tank"]["note"] += " | 01-02 윗면 넘침 표시 반달 골 (디자인 dish_ref.step, 깊이 1.5, 가득 2.05 mL; 윗살 1.8 그대로 안팎을 내림; 법률 101절: 센서·홈·거름망 없음)"
# ---- 61. 01-02 04시 검사 고침 (새 오목·상자 뒤)
#   (가) 마개 덮개 = 27인치 hinge10.cover (03:56, 새 오목 꼴: 옆면 10도·틈 0.5·비탈 벽 1.5) 를 24인치 base 덮개에 걸고 x −13.5 (hinge10_24/v2/blank_cover_24.step; 24·27 금형 하나)
PARTS["blank_cover"]["shape"] = cq.importers.importStep(os.path.join(_H10, "v2", "blank_cover_24.step")).val()
PARTS["blank_cover"]["note"] += " | 01-02 04시: 27인치 hinge10.cover 새 꼴 (새 오목 R278 ±160 에 맞춤)"
#   (나) 앞판 마개 덮개 갈고리 홈 (27인치 recess 와 같음, 문 방향 바꿈 거울 자리 둘 다): 새 상자의 혀 (x507~511, z445~448·612~615) 가 지나감
for _x, _z in ((509.0, 443.0), (509.0, 617.0), (91.0, 443.0), (91.0, 617.0)):
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(_x - 2.7, _x + 2.7, 3.0, 7.0, _z - 5.5, _z + 5.5))
#   (다) 문 밀봉재는 오목 안쪽 끝 비탈 위에 앉음 (27인치 build27 과 같게)
PARTS["door_seal_soft"]["shape"] = PARTS["door_seal_soft"]["shape"].cut(box(457.5, 497.5, 0.0, 9.0, 0.0, 1060.0).cut(_H10m.inner(1).translate(V(-72.5, 0, 0))))
#   (라) 막이 M4 나사 (203·401, z229) 가 윗하우징 입술을 지나는 길 Ø5
for _x in (203.0, 401.0):
    PARTS["hp_module_upper"]["shape"] = PARTS["hp_module_upper"]["shape"].cut(ycyl(5.0, 140.0, 152.0, _x, 229.0))
PARTS["hp_module_upper"]["check_shape"] = PARTS["hp_module_upper"]["shape"].cut(PARTS["capillary_tube"]["shape"]).cut(PARTS["capillary_foam"]["shape"])
# ---- 62. 01-02 05:1x 디자인 손끼임: 막이 가운데 (높이 ±31) 만 낮춘 꼴 (경사면 2, 코 끝 1) = design/hinge10_pinch/finger_guard27_s2n1.step 을 x −72.5 (24·27 한 부품)
PARTS["finger_guard"]["shape"] = cq.importers.importStep(os.path.join(_D2, "..", "hinge10_pinch", "finger_guard27_s2n1b.step")).val().translate(V(-72.5, 0, 0))
PARTS["finger_guard"]["note"] += " | 01-02 05:2x 디자인 s2n1b: 가운데 ±29.5 만 낮춤, 계단 비탈, 뒤 속 파기 (R0.5 는 도면) (틀어진 문 12 mm 손가락 106점 고침)"
PARTS["finger_guard"].pop("check_shape", None)
# ---- 63. 01-02 05:5x 디자인 물통 6i (6h 대신) (모든 시장 공통, QA 받음): 몸통 (받침 홈 x23.1~106, y1.8~38, 깊이 20; 윗면 반달 골 들어 있음) + 뒤 발 (x22~52.5, y537~555, R0.9)
_wt = PARTS["water_tank"]["shape"].Solids()
_wt[0] = cq.importers.importStep(os.path.join(_D2, "..", "step_tank", "tank_body_6n.step")).val()
_wt = _wt[:10]
PARTS["water_tank"]["shape"] = cq.Compound.makeCompound(_wt)
PARTS["water_tank"]["note"] += " | 01-02 05:5x 물통 6i (design/step_tank/tank_body_6i; 받침 홈 x23~106 y3.3~39 깊이 20, 뒤 발 몸통과 한 몸; 물 −63 mL; 미국판은 골 조각에 190 mm 턱 없음)"
#   막이 s2n1c (겉은 s2n1b 와 같음)
PARTS["finger_guard"]["shape"] = cq.importers.importStep(os.path.join(_D2, "..", "hinge10_pinch", "finger_guard27_s2n1d.step")).val().translate(V(-72.5, 0, 0))
PARTS["finger_guard"]["note"] += " | 05:5x s2n1d (뒤 속 더 팜)"
#   앞판 물통 구멍 아래 끝 (z693, x18~147.5) 을 뒤로 말아 R3 (QA: 밀어 넣을 때 마지막 14 mm 손끼임). 말린 끝 윗면 z693 그대로 (물통 바닥 z695 와 2)
_hem = cq.Solid.makeCylinder(3.8, 129.5, V(18.0, 3.8, 689.2), V(1, 0, 0)).cut(cq.Solid.makeCylinder(3.0, 131.5, V(17.0, 3.8, 689.2), V(1, 0, 0)))
_hem = _hem.intersect(box(18.0, 147.5, 0.0, 3.8, 689.2, 693.0)).cut(PARTS["blank_cover"]["shape"])
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(18.0, 147.5, -0.1, 0.9, 689.2, 693.1)).fuse(_hem)
PARTS["front_panel"]["note"] += " | 01-02 물통 구멍 아래 끝 뒤로 말아 R3 (바깥 R3.8, 0.8)"
# ---- 64. 01-02 05:5x 물받이 (27인치 제안 options_0102.md 15절, 24·27 공통 꼴; 법률: 솟은 턱 없음, 물통에 안 닿음)
#   앞판 구멍 (말린 끝 y0~3.8, 윗면 z693) 과 하우징 앞 끝 (y58.6) 사이 트인 곳 밑에 조작부 전선 (y22.5~30, z684~688) 이 지나감 -> 쏟은 물·넘친 물이 전선에 떨어짐.
#   물받이 판 (PP 1.5) x16~149, y3.9~58.6: 윗면 뒤로 0.66° (y58.6 에서 z692.0 = 골 조각 앞 벽 윗면), x53 오른쪽은 왼쪽으로 0.46° 더 (하우징 앞 턱 z694.5 쪽으로는 안 감)
#   평소: 골 조각 가로 골로 넘어감. 골이 막히면: 앞 끝 선 벽 윗면 z693.0 (말린 끝과 같은 높이, 가장 낮은 가장자리) 을 넘어 앞판 바깥으로만. 옆 벽 z694 (물통 x20~146.3 밖).
#   물통 바닥 (z695, 홈 자리 z715) 과 1.6 이상. 선 벽과 말린 끝 사이 실리콘 폼 띠. 하우징 앞 벽에 걸이 셋 (그림 없음).
def _tray_prof(x, dz):
    _zf, _zr = 692.0 + 0.0115 * (58.6 - 5.4) + dz, 692.0 + dz
    return cq.Workplane("YZ", origin=(x, 0, 0)).polyline([(5.4, _zf), (58.6, _zr), (58.6, _zr - 1.5), (5.4, _zf - 1.5)]).close()
_tA = _tray_prof(16.0, 0.0).extrude(37.0).val()
_tB = cq.Solid.makeLoft([_tray_prof(53.0, 0.0).wires().val(), _tray_prof(149.0, 0.0046 * 96.0).wires().val()], True)
_tray = _tA.fuse(_tB)
_tray = _tray.fuse(box(16.0, 149.0, 3.9, 5.4, 690.4, 693.0)).fuse(box(16.0, 17.5, 3.9, 58.6, 690.4, 694.0)).fuse(box(147.5, 149.0, 3.9, 58.6, 690.4, 694.0))
add("tank_drip_tray", _tray.cut(PARTS["front_panel"]["shape"]).clean(), "PP (하우징과 같은 수지)", MOLD, 19, note="01-02 물받이: 앞판 구멍~하우징 앞 끝 사이 쏟은 물을 받아 골 조각 가로 골로 (뒤로 0.66°). 골이 막히면 앞 선 벽 z693.0 을 넘어 앞판 바깥으로만 나옴. 밑의 조작부 전선 (z688 아래) 과 2.4. 솟은 턱 없음, 물통과 1.6 이상 (법률 102). 24·27 공통 꼴")
# ---- 65. 01-02 06시: 모음 관 양 끝은 실리콘 끼움 (꼭지 밑 0.5 띄움을 pipe 굽은 곳이 1 mm 안쪽 넘음, 호스는 모음 관 아래 꼭지에 씌움) -> 검사 모양에서만 서로 뺌
PARTS["overflow_manifold"]["check_shape"] = PARTS["overflow_manifold"]["shape"].cut(PARTS["overflow_groove"]["shape"])
PARTS["hose_overflow"]["check_shape"] = PARTS["hose_overflow"]["shape"].cut(PARTS["overflow_manifold"]["shape"])
# ---- 66. 01-02 06:5x 넘침 골 조각 고친 판 (생산기술 다섯 고침, QA y300 깊이, 27인치 물받이 꼴, 생산기술 호스 PP 관, 디자인 앞판 띠)
#   1) 접합 테: 하우징 옆벽 (x16.25~18.25, x53.75~55) 과 뒤 바닥 (y372~) 밑면 z691.5 에 붙는 폭 3 테 (z689.5~691.5), 하우징 옆벽 밑에 같은 폭 땅 (z691.5~692.5) 을 더해 닿는 면 폭 약 2.8; 골 조각 왼벽 1.8 (G1 x20.3~34)
#   2) 꼭지·모음 관 없앰: 골 바닥 Ø11 구멍 둘 밑에 위가 트인 깔때기 overflow_funnel (열판 접합, 꼭지 Ø14/12 하나, x26.5 y78)
#   3) 오른 골 G2 x37~48, x48~53.5 는 윗면 z693 평평한 레일 (물통 뒤 발 걸침)
#   4) 물받이 = 27인치 tank_drip_tray (z −140) + 뒤 끝 혀 x18.5~53.5 y58.6~63.0 (골 조각 앞 벽을 4.4 덮음, 밑면 z691.0, 물끊기 홈 y62.0~62.6 깊이 0.4) + x53.5~149 뒤 막이 y57.6~58.6 z693.6; 골 조각 앞 벽 윗면 z690.9
#   5) 190 mm 멈춤 혹 (미국 밖) 을 y63.2~65.5 로 (물받이 혀 뒤), 힘은 골 조각 귀 둘 (x12~18.5, x53.5~60, y63.1~65.1, z681~689) 이 하우징 앞 벽 (y61.5~63.0) 뒤에 걸려 받음
#   QA: 골 바닥 y64 z679 -> y360 z687.5 (앞으로 1.64°), y300 골 깊이 7.2 (옛 5.2)
def _gp2(x0, x1, dz, top, zr=687.5):
    _pts = [(64.0, 679.0 - dz), (360.0, zr - dz), (372.0, top), (64.0, top)]
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(_pts).close().extrude(x1 - x0).val()
_og = _gp2(18.5, 53.5, 2.0, 693.0).fuse(box(18.5, 53.5, 61.8, 66.0, 677.0, 693.0)).fuse(box(18.5, 53.5, 58.6, 61.8, 689.6, 693.0))
_og = _og.fuse(box(19.0, 34.0, 61.8, 78.0, 677.0, 679.0).cut(_og)).fuse(box(18.5, 53.5, 355.0, 372.0, 685.0, 693.0).cut(_og))
for _b in (box(15.5, 18.5, 63.1, 375.0, 689.2, 691.0), box(53.5, 56.5, 63.1, 375.0, 689.2, 691.0), box(15.5, 56.5, 366.0, 375.0, 689.2, 691.0), box(12.0, 18.5, 63.1, 65.1, 681.0, 689.2), box(53.5, 60.0, 63.1, 65.1, 681.0, 689.2)):
    _og = _og.fuse(_b.cut(_og))
for _x0, _x1, _zr in ((20.3, 32.5, 687.5), (35.0, 46.0, 687.0)):
    _og = _og.cut(_gp2(_x0, _x1, 0.0, 694.0, _zr))
_og = _og.cut(box(20.3, 46.0, 64.0, 73.0, 679.0, 694.0)).cut(box(20.5, 32.5, 63.5, 76.5, 679.0, 694.0)).cut(box(18.0, 54.0, 58.0, 64.0, 690.9, 694.0))
for _y in (70.5, 85.0):
    _og = _og.cut(_zc(11.0, 660.0, 682.0, 26.5, _y))
#   07:5x 멈춤 혹 (생산기술·QA·디자인): 두께 3.7 y61.8~65.5 (걸리는 뒷면 y65.5 그대로, 물통 6k), z693 아래 폭 16 x29~45, 위 폭 8 x33~41 윗면 z696.3, 앞 위 45° 비탈 y61.8~64.0, 좁아지는 모서리 R1.0 (도면). 미국판은 뿌리만 z692.5 까지
_bump = box(29.0, 45.0, 61.8, 65.5, 677.0, 693.0).fuse(cq.Workplane("YZ", origin=(33.0, 0, 0)).polyline([(61.8, 693.0), (61.8, 694.1), (64.0, 696.3), (65.5, 696.3), (65.5, 693.0)]).close().extrude(8.0).val())
_og = _og.fuse(_bump)
_ogs = _og.clean().Solids()
print("overflow_groove solids", len(_ogs), [round(s.Volume(), 1) for s in _ogs])
_og = max(_ogs, key=lambda q: q.Volume())
PARTS.pop("overflow_groove", None)
add("overflow_groove", _og, "PP (하우징과 같은 수지)", MOLD + " + 열판 접합 (테 폭 3)", 19,
    note="01-02 06:5x 고친 판: 세로 골 G1 x20.3~34 (왼벽 1.8), G2 x37~48, 레일 x48~53.5 z693, 바닥 y64 z679 -> y360 z687.5 (y300 깊이 7.2), 가로 골 y64~73, 출구 Ø11 둘 (26.5, 70.5·85), 앞 벽 윗면 z690.9 (물받이 혀가 덮음), 테 z689.5~691.5 폭 3, 귀 둘 (하우징 앞 벽 뒤), 190 mm 멈춤 혹 x33~41 y63.2~65.5 z695.5 (미국판은 없음, 조각 두 가지)")
_th = PARTS["tank_housing"]["shape"]
_thc = box(15.5, 18.5, 63.1, 376.0, 675.0, 691.0).fuse(box(53.5, 56.5, 63.1, 376.0, 675.0, 691.0)).fuse(box(15.5, 56.5, 366.0, 376.0, 675.0, 691.0)).clean()
try:
    _th = _th.clean().cut(_thc)
    _th.Solids()[0]
except Exception as _e:
    print("housing cut retry", _e)
    _th = PARTS["tank_housing"]["shape"].cut(_thc.translate(V(0, 0, 0.01)))
for _b in (box(15.5, 18.5, 63.1, 375.0, 691.0, 692.8), box(53.5, 56.5, 63.1, 375.0, 691.0, 692.8), box(15.5, 56.5, 372.0, 375.0, 691.0, 692.8)):
    try:
        _add = _b.cut(_th).cut(box(18.5, 53.5, 58.0, 372.0, 660.0, 696.0))
        if _add.Volume() > 0.01:
            _th = _th.fuse(_add)
    except Exception as _e:
        print("land skip", _e)
PARTS["tank_housing"]["shape"] = max(_th.clean().Solids(), key=lambda q: q.Volume())
PARTS["tank_housing"]["check_shape"] = PARTS["tank_housing"]["shape"].cut(box(29.5, 42.5, 531.5, 543.0, 693.0, 695.6))
_og = max(_og.cut(PARTS["tank_housing"]["shape"]).clean().Solids(), key=lambda q: q.Volume())
PARTS["overflow_groove"]["shape"] = _og
_fn = box(19.5, 33.5, 64.0, 92.0, 666.0, 678.5).cut(box(21.0, 32.0, 65.5, 90.5, 668.0, 679.0)).cut(_og)
_fn = _fn.fuse(_zt(14.0, 12.0, 650.0, 668.0, 26.5, 78.0).cut(_fn)).cut(_zc(12.0, 660.0, 669.0, 26.5, 78.0))
_fns = _fn.clean().Solids()
print("funnel solids", len(_fns), [round(s.Volume(), 1) for s in _fns])
for _n in ("overflow_manifold", "hose_overflow", "overflow_funnel"):
    PARTS.pop(_n, None)
add("overflow_funnel", max(_fns, key=lambda q: q.Volume()), "PP (하우징과 같은 수지)", MOLD + " + 열판 접합", 19,
    note="01-02 06:5x 넘침 깔때기: 골 조각 밑 출구 Ø11 둘 (y70.5·85) 을 받는 위가 트인 통 x19.5~33.5 y64~92, 꼭지 Ø14/12 하나 (26.5, 78, z650~668). 옛 모음 관·꼭지 둘 대신 (생산기술: 맞닿은 꼭지에 실리콘 토막 못 끼움, 속 굽은 관 한 번에 못 찍음)")
import numpy as _np
_hp = [(26.5, 78.0, 662.0), (26.5, 78.0, 640.0), (26.5, 85.0, 636.0), (21.0, 100.0, 634.0), (21.0, 430.0, 622.0), (10.0, 452.0, 607.0), (10.0, 452.0, 103.5), (10.0, 370.0, 101.3), (112.0, 370.0, 98.6), (112.0, 370.0, 88.0)]
def _along(a, b, L):
    a, b = _np.array(a), _np.array(b)
    return tuple(a + (b - a) / _np.linalg.norm(b - a) * L)
_bends = [_hp[0:4] + [_along(_hp[3], _hp[4], 20.0)],
    [_along(_hp[4], _hp[3], 20.0), _hp[4], _hp[5], _along(_hp[5], _hp[6], 20.0)],
    [_along(_hp[6], _hp[5], 20.0), _hp[6], _along(_hp[6], _hp[7], 20.0)],
    [_along(_hp[7], _hp[6], 20.0), _hp[7], _along(_hp[7], _hp[8], 20.0)],
    [_along(_hp[8], _hp[7], 20.0), _hp[8], _hp[9]]]
_pipes = [(_along(_hp[3], _hp[4], 8.0), _along(_hp[4], _hp[3], 8.0)), (_along(_hp[5], _hp[6], 8.0), _along(_hp[6], _hp[5], 8.0)),
    (_along(_hp[6], _hp[7], 8.0), _along(_hp[7], _hp[6], 8.0)), (_along(_hp[7], _hp[8], 8.0), _along(_hp[8], _hp[7], 8.0))]
for _k, _pts in enumerate(_bends):
    _n = f"hose_overflow_bend_{_k + 1}"
    PARTS.pop(_n, None)
    add(_n, (_pipe(_pts, 17.0, 13.4, bend_r=12.0) if _k < 4 else _pipe(_pts, 17.0, 13.4)), "실리콘 (모양 잡아 굳힌 토막) Ø17/13.4 ±0.15 (PP 관 Ø14 에 조임 0.6)", MOLD, 20,
        note="01-02 06:5x 넘침 길 굽은 토막 (생산기술: 긴 실리콘 호스는 배불러 드럼 쪽으로 감 -> 곧은 데 PP 관, 굽은 데만 실리콘). PP 관 Ø14 을 12 씌움, 안지름 14 > 관 안지름 12")
for _k, (_a, _b) in enumerate(_pipes):
    _n = f"hose_overflow_pipe_{_k + 1}"
    PARTS.pop(_n, None)
    add(_n, _pipe([_a, _b], 14.0, 12.0), "PP 관 Ø14/12 (살 1.0, 27인치와 같은 관)", "표준품 관 자름", 20, kind="cots",
        note="01-02 06:5x 넘침 귀환 곧은 관, 안지름 12 (인증 307-3), 양 끝은 실리콘 굽은 토막에 12 꽂음")
for _k in range(3):
    _n = f"hose_overflow_clip_{_k + 1}"
    _z = (575.0, 400.0, 200.0)[_k]
    PARTS[_n]["shape"] = _zt(17.0, 14.2, _z - 8, _z, 10.0, 452).fuse(box(0.9, 2.0, 448, 456, _z - 8, _z))
    PARTS[_n].pop("check_shape", None)
_fnS = PARTS["overflow_funnel"]["shape"]
PARTS["hose_overflow_bend_1"]["check_shape"] = PARTS["hose_overflow_bend_1"]["shape"].cut(_zc(14.2, 640.0, 668.5, 26.5, 78.0)).cut(_fnS)
for _k in range(4):
    _sh = PARTS[f"hose_overflow_pipe_{_k + 1}"]["shape"]
    for _j in (_k + 1, _k + 2):
        _sh = _sh.cut(PARTS[f"hose_overflow_bend_{_j}"]["shape"])
    PARTS[f"hose_overflow_pipe_{_k + 1}"]["check_shape"] = _sh
#   굽은 토막 ~ PP 관 조임 0.3 (반지름) 은 관 쪽 검사 모양에서 뺌 (토막은 그대로)
PARTS["hose_overflow_pipe_4"]["check_shape"] = PARTS["hose_overflow_pipe_4"]["shape"].cut(box(0.0, 30.5, 360.0, 380.0, 85.0, 115.0)).cut(box(91.5, 125.0, 360.0, 380.0, 80.0, 115.0))
_t27 = cq.importers.importStep(_H10 + "/v2/tank_drip_tray27_0643.step").val().translate(cq.Vector(0, 0, -140.0))
#   08:3x 인증 315-1·디자인 벽 높이: 옆 벽 z700, 뒤 막이 x60~149 z700, x53.5~55 z694 + x55~60 비탈 (막히면 여기로 넘쳐 골 조각으로), 혀를 x16.8~60 으로 넓혀 y58.6~61.4 틈을 막고 양 끝 벽 z700 이 하우징 앞 벽 (y61.5) 에 닿음
_t27 = _t27.fuse(box(18.5, 53.5, 58.0, 63.0, 691.0, 692.0)).fuse(box(16.8, 60.0, 58.0, 61.4, 691.0, 692.0))
_t27 = _t27.fuse(box(16.8, 18.3, 4.8, 61.4, 690.5, 700.0)).fuse(box(147.5, 149.0, 4.8, 58.6, 690.5, 700.0)).fuse(box(58.5, 60.0, 57.6, 61.4, 690.6, 700.0))
_t27 = _t27.fuse(box(60.0, 149.0, 57.6, 58.6, 690.6, 700.0)).fuse(box(53.5, 55.0, 57.6, 58.6, 690.6, 694.0))
_t27 = _t27.fuse(cq.Workplane("XZ", origin=(0, 58.6, 0)).polyline([(55.0, 690.6), (55.0, 694.0), (58.5, 700.0), (58.5, 690.6)]).close().extrude(1.0).val())
_t27 = _t27.cut(box(18.5, 53.5, 62.0, 62.6, 690.9, 691.4)).cut(box(28.5, 45.5, 61.5, 63.2, 690.0, 693.5))
PARTS["tank_drip_tray"]["shape"] = max(_t27.cut(PARTS["front_panel"]["shape"]).cut(PARTS["front_bulkhead"]["shape"]).cut(PARTS["tank_housing"]["shape"]).clean().Solids(), key=lambda q: q.Volume())
PARTS["tank_drip_tray"].pop("check_shape", None)
PARTS["tank_drip_tray"]["note"] = "01-02 06:5x 물받이 = 27인치 꼴 한 금형 (앞 벽 y4.8 폼 띠, 왼벽 x16.8, 앞 벽을 뒤로 돌려 이음; 24인치는 z −140) + 뒤 끝 혀 x18.5~53.5 y58.6~63.0 (골 조각 앞 벽 z690.9 위를 4.4 덮음, 밑면 물끊기 홈 y62.0~62.6 깊이 0.4) + x53.5~149 뒤 막이 z693.6 (물을 골 조각 쪽으로). 조작부 전선 커넥터는 물받이 밑에 두지 않음 (QA), 전선은 걸이로 높이를 잡고 물고리"
PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(box(18.0, 117.0, -0.1, 0.9, 693.05, 693.7))
if "check_shape" in PARTS["front_panel"]:
    PARTS["front_panel"]["check_shape"] = PARTS["front_panel"]["check_shape"].cut(box(18.0, 117.0, -0.1, 0.9, 693.05, 693.7))
print("front_panel solids", len(PARTS["front_panel"]["shape"].Solids()))
# ---- 70. 01-02 10:5x 넘침 아래 관 한 토막 (QA 10:43 받음, 인증 기울기 1.5 이상·안지름 12 이상)
#   옛: 굽은 토막 3 (G R12) + PP 관 3 (G~H) + 굽은 토막 4 (H R12) + PP 관 4 (H~I) + 굽은 토막 5 (I) -> 굳힌 실리콘 한 토막 (G R12, H R51, I 맞꺾음 꼴 안 단면 그대로)
#   이음: 세로 PP 관 2 아래 끝 1 + 섬프 꼭지 1 만 남음 (옛 6 -> 2). 걸이 하나 (G~H, y405, 옆판 x0.9~2).
for _n in ("hose_overflow_bend_3", "hose_overflow_bend_4", "hose_overflow_bend_5", "hose_overflow_pipe_3", "hose_overflow_pipe_4"):
    PARTS.pop(_n, None)
_G, _H, _I, _E = _hp[6], _hp[7], _hp[8], _hp[9]
_m1 = _along(_G, _H, 30.0)
_m2 = _along(_H, _I, 60.0)
_lo = _pipe([_along(_G, _hp[5], 20.0), _G, _m1], 17.0, 13.4, bend_r=12.0)
_lo = _lo.fuse(_pipe([_m1, _H, _m2], 17.0, 13.4, bend_r=51.0))
_lo = _lo.fuse(_pipe([_m2, _I, _E], 17.0, 13.4)).clean()
add("hose_overflow_lower", _lo, "실리콘 (모양 잡아 굳힌 한 토막) Ø17/13.4 ±0.15, 쇼어 A 60", MOLD, 20,
    note="01-02 10:5x QA·인증: 굽은 자리 흐름 단면 = 곧은 자리 안지름 13.4 (타원 0, 주름 0), 가장 얇은 벽 80 % 이상, 70 °C 500 h 뒤 줄어듦 20 % 이하, 33 mL/s·30 kPa 1분. 기울기 G~H 1.54°, H~I 1.52°. 위 끝은 PP 관 2 (Ø14) 에 12 씌움, 아래 끝은 섬프 덮개 구멍")
print("hose_lower solids", len(_lo.Solids()), round(_lo.Volume(), 1))
from core import xtube as _xt
_yc = 430.0
_zcl = _G[2] + (_H[2] - _G[2]) * (452.0 - _yc) / 82.0
_hc = ytube(20.6, 17.0, _yc - 4.0, _yc + 4.0, 10.0, _zcl).intersect(box(0.9, 25.0, _yc - 5.0, _yc + 5.0, _zcl - 15.0, _zcl + 15.0))
_hc = _hc.fuse(box(0.9, 2.0, _yc - 4.0, _yc + 4.0, _zcl - 8.0, _zcl + 8.0)).cut(ycyl(17.0, _yc - 5.0, _yc + 5.0, 10.0, _zcl)).clean()
PARTS.pop("hose_overflow_clip_4", None)
add("hose_overflow_clip_4", _hc, "PA66 (옆판 꽂음 혀)", "표준품 호스 걸이 (옆판 사각 구멍에 꽂음, 나머지 걸이 셋과 같은 꼴)", 20, kind="cots",
    note="01-02 11:3x QA: 실리콘 한 토막 곧은 자리 y430 (R51 굽힘 시작 y421 뒤, G 에서 22)")
PARTS["hose_overflow_pipe_2"]["check_shape"] = PARTS["hose_overflow_pipe_2"]["shape"].cut(PARTS["hose_overflow_bend_2"]["shape"]).cut(_lo)
_xc5 = 75.0
_zc5 = _H[2] + (_I[2] - _H[2]) * (_xc5 - _H[0]) / (_I[0] - _H[0])
_c5 = _xt(20.6, 17.0, _xc5 - 4.0, _xc5 + 4.0, 370.0, _zc5).fuse(box(_xc5 - 2.0, _xc5 + 2.0, 366.0, 374.0, 81.0, _zc5 - 9.0)).cut(xcyl(17.0, _xc5 - 5.0, _xc5 + 5.0, 370.0, _zc5)).clean()
PARTS.pop("hose_overflow_clip_5", None)
add("hose_overflow_clip_5", _c5, "PA66", "사출 걸이 (섬프 덮개 윗면 구멍에 딸깍 꽂는 발)", 20, kind="custom", nohole=True,
    note="01-02 11:3x QA 집게 사이 150 이하: z200 걸이 ~ y430 걸이 약 118, y430 ~ 이것 약 105, 이것 ~ 섬프 꼭지 약 47")
print("clip5 z", round(_zc5, 2))
_sock = box(70.0, 80.0, 363.0, 377.0, 81.0, 85.0).cut(box(72.0, 78.0, 365.0, 375.0, 80.0, 86.0))
PARTS["sump_cover"]["shape"] = PARTS["sump_cover"]["shape"].fuse(_sock.cut(PARTS["sump_cover"]["shape"])).clean()
PARTS["hose_overflow_clip_5"]["shape"] = PARTS["hose_overflow_clip_5"]["shape"].cut(PARTS["sump_cover"]["shape"]).clean()
PARTS["sump_cover"]["note"] = PARTS["sump_cover"].get("note", "") + " | 01-02 11:3x 넘침 실리콘 걸이 발 받이 (x70~80 y363~377 z81~85, 속 6x10, 걸이 발을 딸깍 꽂음)"
for _n in ("hose_overflow_clip_4", "hose_overflow_clip_5"):
    PARTS[_n]["check_shape"] = PARTS[_n]["shape"].cut(_lo)
# ---- 71. 01-02 11:1x 세탁기 5차·디자인: 앞판 경첩 오목 위아래 좁은 V 골 둘 (CAD 찌꺼기, x475~481, z690~697 과 z363~370, 깊이 5) -> 앞 살 0.8 로 메움 (손끼임 셈 높이 밖)
for _z0, _z1 in ((689.0, 698.0), (362.0, 371.0)):
    _pt = box(474.0, 482.5, 0.0, 0.8, _z0, _z1)
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].fuse(_pt).clean()
    if "check_shape" in PARTS["front_panel"]:
        PARTS["front_panel"]["check_shape"] = PARTS["front_panel"]["check_shape"].fuse(_pt).clean()
print("front_panel solids after groove fill", len(PARTS["front_panel"]["shape"].Solids()))
# ---- 72. 01-02 11:2x QA 토출관 모드 (QA 11:18: 모든 운전 점 1~4배에서 10 % -> 첫 모드 258 Hz 이상; 4집게 안 받음, 집게 강성 260 N/mm 급)
#   집게: A (555,130) 압축기 위 기둥 (압축기와 같이 움직임, 공급사 땜) / B y220 (옛 dis_pclip_1 y260 을 옮김, 받침판 세운 살을 y214 까지) / C y440 (drive_bracket 탭 위) / D (560,619) 뒤 칸막이 뒷면 ㄱ 받침
#   y480 두 관 겹 클립 (dis_pclip_2) 은 보조 관 때문에 그대로 둠 (토출관에는 다섯째 받침). 모든 P 클립에 M4 나사 (옛 판은 나사 없음 = 붙드는 것 없음)
from core import xtube as _xt
_LIN = "STS304 1.0 + EPDM 라이닝 0.5 (쇼어 A 70, 집게 강성 260 N/mm 급: QA 11:18)"
PARTS["dis_pclip_1"]["shape"] = PARTS["dis_pclip_1"]["shape"].translate(V(0, -40.0, 0))
PARTS["dis_pclip_1"]["material"] = _LIN + " (공급사 장착)"
PARTS["dis_pclip_1"]["note"] = PARTS["dis_pclip_1"].get("note", "") + " | 01-02 11:2x QA 모드: y260 -> y220 (4집게 안 B)"
PARTS["hp_pallet"]["shape"] = PARTS["hp_pallet"]["shape"].fuse(box(571.0, 584.0, 214.0, 256.0, 283.0, 290.0)).clean()
PARTS["dis_pclip_2"]["material"] = _LIN
PARTS.pop("dis_pclip_3", None)
add("dis_pclip_3", PARTS["dis_pclip_1"]["shape"].translate(V(0, 220.0, 0)), _LIN, "표준품 P 클립 Ø6.35 폭 6 (drive_bracket 탭 위, 4집게 안 C)", 10.5, kind="cots",
    note="01-02 11:2x QA 토출관 모드: y440")
_A = _xt(11.4, 6.35, 552.0, 558.0, 130.0, 300.0).fuse(box(553.5, 556.5, 124.0, 136.0, 249.0, 295.0)).fuse(box(549.0, 561.0, 124.0, 136.0, 248.0, 249.5)).cut(xcyl(6.35, 551.0, 559.0, 130.0, 300.0)).clean()
PARTS.pop("cmp_dis_post", None)
add("cmp_dis_post", _A, "SPCC 3.0 기둥 + STS304 P 고리 + EPDM 라이닝", "압축기 공급사: 윗 껍데기에 점용접한 기둥 (토출관 뿌리에서 약 85 mm, 압축기와 함께 움직여 관 정적 응력 없음)", 3, kind="custom", nohole=True,
    note="01-02 11:2x QA 토출관 모드 4집게 A (555, 130, 300). 기둥 3x12 높이 46: y 방향 강성 약 2,800 N/mm")
_D = box(552.0, 568.0, 586.0, 587.5, 318.0, 336.0).fuse(box(552.0, 568.0, 587.5, 613.0, 334.5, 336.0)).fuse(box(552.0, 568.0, 611.5, 613.0, 308.0, 336.0))
_D = _D.fuse(box(551.0, 552.0, 587.5, 613.0, 318.0, 336.0)).fuse(box(568.0, 569.0, 587.5, 613.0, 318.0, 336.0))
PARTS.pop("dis_clip_bkt_rear", None)
add("dis_clip_bkt_rear", _D, "SECC 1.5", "프레스 ㄷ 꼴 받침 (옆 날개 둘로 강성; 뒤 칸막이 뒷면에 M4 둘)", 14, kind="custom",
    note="01-02 11:2x QA 토출관 모드 4집게 D (560, 619, 300). 팔 25 mm, 옆 날개 높이 18")
_Dc = _xt(11.4, 6.35, 557.0, 563.0, 619.0, 300.0).fuse(box(557.0, 563.0, 613.0, 614.5, 300.0, 318.0)).cut(xcyl(6.35, 556.0, 564.0, 619.0, 300.0)).clean()
PARTS.pop("dis_pclip_4", None)
add("dis_pclip_4", _Dc, _LIN, "표준품 P 클립 Ø6.35 폭 6 (귀를 받침 앞면에 M4)", 14, kind="cots", note="01-02 11:2x QA 토출관 모드 4집게 D")
_nj0 = len(_J)
_J[:] = [j for j in _J if j["name"] != "scr_pclip_1"]
_nj0 = len(_J)
joint("scr_dis_pclip_1", "M4x6 버링 탭 (옛 scr_pclip_1 을 y260 -> y220, 01-02 11:2x, 위에서)", (576.0, 220.0, 291.2), (0, 0, -1), 4, 6, 10, thread_into="hp_pallet", clamps=["dis_pclip_1"])
joint("scr_dis_pclip_3", "M4x6 + drive_bracket 탭 클린치 너트 (01-02 11:2x, 위에서)", (576.0, 440.0, 291.2), (0, 0, -1), 4, 6, 10.5, thread_into="drive_bracket", clamps=["dis_pclip_3"])
joint("scr_dis_pclip_4", "M4x6 + 받침 클린치 너트 (01-02 11:2x, 뒤에서 앞으로)", (560.0, 614.5, 312.0), (0, -1, 0), 4, 6, 14, thread_into="dis_clip_bkt_rear", clamps=["dis_pclip_4"])
for _xx in (556.0, 564.0):
    joint(f"scr_dis_bkt_{int(_xx)}", "M4x8 + 뒤 칸막이 클린치 너트 (01-02 11:2x, 뒤에서 앞으로)", (_xx, 587.5, 327.0), (0, -1, 0), 4, 8, 14, thread_into="rear_bulkhead", clamps=["dis_clip_bkt_rear"])
_keep = list(_J); _J[:] = _keep[_nj0:]
for _pn in ("hp_pallet", "drive_bracket", "rear_bulkhead", "dis_pclip_1", "dis_pclip_2", "dis_pclip_3", "dis_pclip_4", "dis_clip_bkt_rear"):
    _sh = PARTS[_pn]["shape"]
    for (_a0, _a1, _dd) in _jh(_pn):
        _sh = _sh.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
    PARTS[_pn]["shape"] = _sh
    if "check_shape" in PARTS[_pn]:
        _cs = PARTS[_pn]["check_shape"]
        for (_a0, _a1, _dd) in _jh(_pn):
            _cs = _cs.cut(_cyla(_dd, _a0.toTuple(), _a1.toTuple()))
        PARTS[_pn]["check_shape"] = _cs
_J[:] = _keep
print("dis clips", [len(PARTS[_n]["shape"].Solids()) for _n in ("dis_pclip_1", "dis_pclip_3", "dis_pclip_4", "cmp_dis_post", "dis_clip_bkt_rear")])
# ---- 67. 빈 모양 찾기 (빌드 실패 막기)
for _n, _p in list(PARTS.items()):
    try:
        _p["shape"].BoundingBox()
    except Exception:
        print("EMPTY SHAPE", _n)
    if "check_shape" in _p:
        try:
            _p["check_shape"].BoundingBox()
        except Exception:
            print("EMPTY CHECK_SHAPE (dropped)", _n)
            _p.pop("check_shape")
# ---- 68. 01-02 10:1x 화재·출구 온도 센서 새 자리 = 27인치 확정 꼴 (dryer27/qa_inputs/sensor_split_0102, QA·인증 340·341·344 받음) 을 x −58 로 그대로 (24·27 한 부품)
#   옛 자리 (필터 집 오른벽 바깥 x450~464, z320~347) 는 벽에 구멍이 없어 바람에 안 닿았음. 새 자리 = 필터 집 앞벽, 필터 바닥 (z262) 과 모듈 덮개 (z252) 사이.
#   받침 둘 (인증 337): 화재 NTC 혼자 (Ø6.7, x412 z257.5) / 출구 NTC (x433.5) + 117 °C 퓨즈 (x426.5) (홈 14.4 x 6.8, x422.8~437.2). 머리 Ø5 끝 y78. 혀 없음, 곧게 넣고 위 PT4x10 (앞을 봄).
#   커넥터: 받침 쪽 핀은 받침과 한 몸, 배선 쪽 반쪽 (header) 은 벽 기둥에 PT3x8 + 꼭지 둘 (빼는 힘 3배), 받침이 3.0 물러나면 끊김 (QA 창 2.0~4.0). 코는 벽 안쪽 면보다 안 나옴.
#   필터 집 앞벽은 x395~452 만 27인치 꼴 (구멍·기둥·벽 두께 2.5, y61.5~64.0) 을 옮겨 씀 (나머지 벽은 y61.75~63.75, 0.25 단).
_SS = _H10 + "/v2/sensor_split27_1003/"
_M = V(-58.0, 0, 0)
_R = box(395.0, 452.0, 40.0, 64.3, 250.0, 280.0)
_l27 = cq.importers.importStep(_SS + "lint_housing.step").val().translate(_M)
_lh = PARTS["lint_housing"]["shape"].fuse(box(137.0, 157.0, 61.8, 67.0, 259.5, 262.0)).fuse(box(382.0, 395.0, 61.8, 67.0, 259.5, 262.0))
PARTS["lint_housing"]["shape"] = max(_lh.cut(_R).fuse(_l27.intersect(_R)).clean().Solids(), key=lambda q: q.Volume())
PARTS["lint_housing"]["check_shape"] = PARTS["lint_housing"]["shape"]
for _n in ("ntc_fire", "thermal_fuse", "ntc_air_out"):
    PARTS[_n]["shape"] = cq.importers.importStep(_SS + _n + ".step").val().translate(_M)
    PARTS[_n].pop("check_shape", None)
    PARTS[_n]["note"] = PARTS[_n].get("note", "") + " | 01-02 10:1x 새 자리: 필터 집 앞벽 z257.5, 머리 Ø5 끝 y78 (27인치 sensor_split_0102 x −58)"
for _n in ("fire_sense_holder", "fire_sense_foam", "fire_sense_holder_A", "fire_sense_holder_B", "fire_sense_foam_A", "fire_sense_foam_B", "fire_sense_conn_A", "fire_sense_conn_B",
           "out_sense_holder", "out_sense_foam", "fire_sense_header", "out_sense_header", "fire_sense_screw", "out_sense_screw", "fire_header_screw", "out_header_screw"):
    PARTS.pop(_n, None)
for _n, _mat, _pr, _k, _nt in (
    ("fire_sense_holder", "PBT GF30 V-0 (열변형 150 °C 이상)", MOLD, "part", "화재 NTC 혼자 받침, 받침 쪽 2핀 빨강 한 몸, 위 PT4x10 0.9 N·m (푸는 토크 0.3 이상), 아래 끝 z253.5"),
    ("out_sense_holder", "PBT GF30 V-0 (열변형 150 °C 이상)", MOLD, "part", "출구 NTC + 117 °C 퓨즈 받침, 받침 쪽 4핀 흰색 한 몸, 머리마다 제 껍질 (둘을 함께 덮는 가리개 없음, 법률 111)"),
    ("fire_sense_foam", "HF-1 폼 1.5 -> 1.0", "표준품 자름", "cots", "받침 ~ 벽 실"),
    ("out_sense_foam", "HF-1 폼 1.5 -> 1.0", "표준품 자름", "cots", "받침 ~ 벽 실"),
    ("fire_sense_header", "PA66 V-0", "표준품 서랍식 금도금 2핀 (빼는 힘 2~4 N)", "cots", "배선 쪽 반쪽, 벽 기둥에 PT3x8 + 꼭지 둘 (빼는 힘 3배 24/12 N)"),
    ("out_sense_header", "PA66 V-0", "표준품 서랍식 금도금 4핀 (빼는 힘 4~8 N)", "cots", "배선 쪽 반쪽, 벽 기둥에 PT3x8 + 꼭지 둘"),
    ("fire_sense_screw", "강 PT4x10", "표준품", "cots", "받침 나사"), ("out_sense_screw", "강 PT4x10", "표준품", "cots", "받침 나사"),
    ("fire_header_screw", "강 PT3x8", "표준품", "cots", "벽 커넥터 나사"), ("out_header_screw", "강 PT3x8", "표준품", "cots", "벽 커넥터 나사")):
    add(_n, cq.importers.importStep(_SS + _n + ".step").val().translate(_M), _mat, _pr, 19, kind=_k, note="01-02 10:1x 27인치 sensor_split_0102 x −58: " + _nt)
for _n in ("fire_sense_screw", "out_sense_screw", "fire_header_screw", "out_header_screw"):
    PARTS[_n]["check_shape"] = box(0, 0.01, 0, 0.01, 0, 0.01)
for _n in ("ntc_fire", "thermal_fuse", "ntc_air_out"):
    PARTS[_n]["check_shape"] = PARTS[_n]["shape"].cut(PARTS["fire_sense_holder"]["shape"]).cut(PARTS["out_sense_holder"]["shape"])
#   드럼 입구 NTC 벽 구멍은 이미 EPDM 그로밋 ntc_grommet (Ø12/6, y640~643) 이 막고 있음 (10:1x 확인; 09:4x 에 더한 그로밋은 겹쳐 지움)
PARTS.pop("ntc_air_in_grommet", None)
# ---- 69. 01-02 10:4x 바람통 (생산기술 duct_1pc README 1·2번, c07_epp_duct_0102.md 3번; 성능·QA: 목 밑 구멍은 꼭 막음)
#   1) 목 밑 왼쪽 x303~315, y591~640 (약 6 cm2) 이 열려 있던 것: 송풍기 뒤 집에 선반 x299~318 y587~643 z250~253 (생산기술 STEP 과 같은 자리)
#   2) 목 밑 끝과 송풍기 집이 맞대기 (폼 0): 바람통 밑 끝을 1.5 올리고 (z253 -> 254.5) 송풍기 집 윗면 둘레에 폼 띠 폭 3 (1.5 눌림)
#   3) 바람통 ~ 드럼 홀 받침 0.49 -> 3.0 (구멍 키움 + 폼 테로 틈 0), 바람통 안쪽 둥근 벽 ~ 베어링 잔 묶음 0.75 -> 3.0 (벽 r58~60.5 -> r60~62.5)
_fr = PARTS["fan_housing_rear"]["shape"]
_sh = box(299.0, 318.0, 587.0, 643.0, 250.0, 253.0)
for _n in ("rear_bulkhead", "rear_duct", "fan_housing_front", "rear_panel"):
    if _n in PARTS:
        _sh = _sh.cut(PARTS[_n]["shape"])
PARTS["fan_housing_rear"]["shape"] = _fr.fuse(_sh).clean()
_rd = PARTS["rear_duct"]["shape"].cut(box(280.0, 470.0, 585.0, 644.0, 250.0, 254.5))
_rd = _rd.cut(box(491.5, 523.5, 585.0, 589.0, 729.5, 761.5))
_rd = _rd.cut(ycyl(121.2, 588.0, 640.6, 300.0, 538.0)).fuse(ycyl(125.0, 588.0, 640.6, 300.0, 538.0).cut(ycyl(120.0, 587.0, 641.0, 300.0, 538.0)))
PARTS["rear_duct"]["shape"] = max(_rd.clean().Solids(), key=lambda q: q.Volume())
PARTS["rear_duct"].pop("check_shape", None)
PARTS["rear_duct"]["note"] = PARTS["rear_duct"].get("note", "") + " | 01-02 10:4x 생산기술: 목 밑 끝 z254.5 (폼 띠), 홀 받침 둘레 3.0 + 폼 테, 안쪽 둥근 벽 r60~62.5 (베어링 잔 묶음과 3.0)"
for _n in ("duct_neck_foam", "duct_hall_foam"):
    PARTS.pop(_n, None)
_nf = box(300.0, 445.0, 588.0, 643.0, 253.0, 254.5).cut(box(303.0, 442.0, 591.0, 640.0, 252.0, 256.0))
add("duct_neck_foam", _nf, "EPDM 폼 띠 3 (1.5 눌림)", "표준품 자름", 8, kind="cots", note="01-02 10:4x 바람통 목 밑 ~ 송풍기 집 윗면 둘레 실 (성능 누설 합 25 mm2 이하)")
_hf = box(491.5, 523.5, 586.0, 588.0, 729.5, 761.5).cut(PARTS["drum_hall_carrier"]["shape"]).cut(box(494.6, 520.4, 585.0, 590.0, 732.6, 758.4))
add("duct_hall_foam", _hf, "EPDM 폼 테 3", "표준품 자름", 14, kind="cots", note="01-02 10:4x 바람통 구멍 ~ 드럼 홀 받침 사이 3 mm 를 무른 폼으로 막음 (공차 흡수, 틈 0)")
