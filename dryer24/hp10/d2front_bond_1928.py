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
def _corner(left):
    mx = (lambda x: x) if left else (lambda x: 600.0 - x)
    def bx(x0, x1, y0, y1, z0, z1):
        a, b = sorted((mx(x0), mx(x1))); return box(a, b, y0, y1, z0, z1)
    arc = Point(8.0, 9.8).buffer(7.2, 128).difference(Point(8.0, 9.8).buffer(6.4, 128)).intersection(sbox(0.0, 2.6, 8.0, 9.8))   # 12-28 18:3x 생산기술: 앞 턱 y2.1 -> 2.6 (보강판 발 1.6 이 앞판과 턱 사이에 들어감)
    if not left:
        from shapely.affinity import scale as _sc
        arc = _sc(arc, xfact=-1, yfact=1, origin=(300, 0))
    ring = cq.Workplane("XY").polyline(list(arc.exterior.coords)[:-1]).close().extrude(847.4 - 52.0).val().translate(V(0, 0, 52.0))
    add_ = union(bx(0.8, 1.6, 9.8, 14.1, 40.5, 849.2), bx(0.0, 1.6, 13.3, 14.1, 40.5, 849.2), ring, bx(8.0, 15.8, 2.6, 3.4, 52.0, 847.4))
    # 12-28 17:4x 생산기술 (mfg/check/d2_1228 2절): 옛 걸이 탭 z713·770 지움 (앞뒤로 안 물림, 문 무게에 문 끝 약 5 mm 처짐)
    #   -> 앞 플랜지 안쪽 가장자리에 홈 (높이 18, 혀보다 10 위): 앞판을 10 mm 높게 대고 경첩판 혀를 홈으로 넣은 뒤 내림
    add_ = add_.cut(bx(14.9, 16.3, 2.4, 3.6, 775.0, 841.0))   # 19:2x 서비스: 조작 받침 끝 (x584.5) 이 앞판을 앞으로 뺄 때 턱에 0.3 걸림 -> 그 높이만 턱 안 가장자리 0.9 줄임 (x585.1, 받침과 0.6)
    for _z0 in (432.0, 588.0):   # 18:3x: 보강판 혀 높이 40 (z432~472, 588~628) -> 홈 높이 46, 10 위 (z439~485, 595~641)
        add_ = add_.cut(bx(7.5, 16.3, 2.4, 3.6, _z0 + 7.0, _z0 + 53.0))
    add_ = add_.fuse(bx(8.0, 18.0, 2.6, 3.4, 90.0, 110.0)).cut(ycyl(3.4, 1.0, 4.5, mx(12.0), 100.0))   # M4 자리 (플랜지 아래쪽 혀, 앞판 M4 구멍)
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
    add(_n, _d2({"hinge_fixed": "hinge_fixed_pins", "finger_guard": "finger_guard_ground"}.get(_n, _n)), _mat, _pr, _st, kind=_k, nohole=_n not in ("hinge_fixed", "hinge_tap_1"), note="12-28 D2 (design/step_d2_hp10)")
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
_sr = _stiff()
PARTS["hinge_tap_1"]["shape"] = _sr
PARTS["hinge_tap_2"]["shape"] = _sr.rotate(V(300, 0, 530), V(300, 1, 530), 180)
for _n in ("hinge_tap_1", "hinge_tap_2"):
    PARTS[_n]["note"] = "12-28 18:3x 경첩 보강판 SECC 1.6 항복 355 급 (생산기술 안, 디자인·서비스·인증 동의): 닫힌 상자 x506~597 z432~628 깊이 6.4, 앞판 뒤 둘레 접착 (x543~592 두께 0.3 이상), 혀 40 x2, 클린칭 접지 1 (경첩 오목 바닥 (518, 468), 튀어나온 쪽 뒤로), 경첩 자리잡이 구멍 Ø4.2 + 4.2x8. " + ("오른쪽 (경첩 쪽)" if _n == "hinge_tap_1" else "왼쪽 (180° 돌린 같은 부품, 문 방향 바꿀 때 경첩 쪽)")
for _x in (12.0, 588.0):   # 옛 앞판 걸이 구멍 (x12·588, z713·770) 메움
    for _z in (713.0, 770.0):
        PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].fuse(box(_x - 2.0, _x + 2.0, 0.0, 0.8, _z - 7.5, _z + 7.5))
for _x, _z in ((517.0, 448.0), (83.0, 612.0)):   # 경첩 자리잡이 둥근 구멍 (양쪽)
    PARTS["front_panel"]["shape"] = PARTS["front_panel"]["shape"].cut(ycyl(4.2, -1.0, 7.0, _x, _z))
for _x, _z in ((517.0, 612.0), (83.0, 448.0)):   # 세로 긴 구멍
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
add("top_panel", _tp, SECC + " 0.6", "프레스 + 분체도장 (12-28 D2: 앞 턱 z842.2 까지, 앞 R4, 세로 R8)", 29)
HX, HY = 525.0, -22.0   # 12-28 D2 경첩 축 (hinge_pin 가운데)
PARTS["top_panel"]["shape"] = PARTS["top_panel"]["shape"].cut(box(18.5, 146.5, -1.0, 1.6, 815.0, 846.5))   # 12-27 디자인 노치 (물통 서랍 통로) 를 D2 윗판에도
for _s in STEPS:
    if _s["no"] == 22: _s["title"] = "앞판 묶음 (D2: 평평한 앞판·경첩 고정 팔 M5 4개·조작부 띠·고무 턱·걸쇠·스위치)"
    if _s["no"] == 26: _s["title"] = "문 묶음 (D2: 문 테·평면 강화유리·안쪽 볼·가스켓·경첩 문 쪽 판). 공급사 완성품 납품"
    if _s["no"] == 27: _s["title"] = "경첩 핀 (위나 아래로) + 마개"

# ---- 8. 12-28 19:2x 수리성 (서비스·인증 63절·마케팅: 주 기판 9단계 이하): 윗판을 제품을 끌어내지 않고 뗌
#   옛 뒤 나사 2개 (scr_stf_top_247·353, 접지 겸함) 를 지우고 뒤 플랜지 걸이 2개 (윗판 뒤 플랜지에서 뒤로 굽힌 혀 + 끝을 아래로, 보강 채널 구멍에 끼움)
#   -> 떼기: 잠금 나사를 풀고 윗판을 앞으로 5 mm 당겨 걸이를 채널 구멍에서 뺀 뒤 들어 올림 (걸이는 들림만 막고, 앞뒤는 잠금 나사가 막음). 걸이는 접지로 안 셈 (인증)
#   잠금·접지 나사 1개: 물통을 뺀 자리 위 앞 왼쪽 (y30, z843.5) 에서 옆으로 (-x) 조이는 M4x8 T20 + 톱니 와셔 (맨 금속 마스킹, 녹에 강한 나사, 풀림 방지)
#   윗판 앞 왼쪽 아래로 굽힌 혀 (x16.8~17.6) 를 옆판 L 에 스폿용접한 받침 top_lock_bracket (SECC 1.2, 용접 너트 M4 나사산 3 이상) 에 조임
#   나사를 빠뜨리면 물통을 뺐을 때 빈 구멍이 바로 보임. 물통을 뺀 고객이 손으로 밀어도 T20 없이는 안 빠짐. 쌓기 키트는 옆판·바닥에 (윗판 아님)
_J[:] = [j for j in _J if not j["name"].startswith("scr_stf_top_")]
_tp = PARTS["top_panel"]["shape"]
for _x in (247.0, 353.0):
    _tp = _tp.fuse(union(box(_x - 5.0, _x + 5.0, 646.2, 650.4, 833.0, 833.8), box(_x - 5.0, _x + 5.0, 649.6, 650.4, 830.0, 833.8)))   # 걸이 (0.8, 뒤로 4.2 + 아래로 3.8)
_tp = _tp.fuse(box(16.8, 17.6, 22.0, 38.0, 838.0, 849.2)).cut(xcyl(4.6, 16.0, 18.0, 30.0, 843.5))   # 앞 왼쪽 혀 + 나사 구멍 (네모 3.6, 헐겁게)
PARTS["top_panel"]["shape"] = _tp.clean()
PARTS["top_panel"]["note"] = PARTS["top_panel"].get("note", "") + " | 12-28 수리성: 뒤 나사 2개 -> 뒤 플랜지 걸이 2개 (x247·353), 앞 왼쪽 아래 혀 (x16.8~17.6, y22~38, z838~849.2) 를 물통 자리에서 T20 1개로 잠금·접지"
_st = PARTS["rear_panel_stiffener"]["shape"].cut(box(241.0, 253.0, 646.0, 649.0, 829.5, 836.5)).cut(box(347.0, 359.0, 646.0, 649.0, 829.5, 836.5))   # 걸이 구멍 12 x 7
PARTS["rear_panel_stiffener"]["shape"] = _st.clean()
add("top_lock_bracket", union(box(0.8, 2.0, 20.0, 40.0, 834.0, 848.0), box(0.8, 16.8, 20.0, 40.0, 834.0, 835.2), box(15.6, 16.8, 20.0, 40.0, 834.0, 848.0),
                              xcyl(8.0, 12.6, 15.6, 30.0, 843.5)).cut(xcyl(3.4, 10.0, 17.0, 30.0, 843.5)),
    SECC + " 1.2", "레이저 + 굽힘 + 용접 너트 M4 (나사산 3 이상), 옆판 L 안쪽에 스폿용접 (옆판 묶음)", 29, nohole=True,
    note="12-28 수리성: 윗판 잠금·접지 나사 받침 (물통 자리 앞 왼쪽 위). 옆판 L 과 맨 금속 스폿 -> 접지")
joint("scr_top_lock", "M4x8 T20 + 톱니 와셔 (12-28: 윗판 잠금·접지 1개, 물통 자리에서 옆으로, 녹에 강한 나사 + 풀림 방지)", (17.6, 30.0, 843.5), (-1, 0, 0), 4, 8, 29,
      thread_into="top_lock_bracket", clamps=["top_panel"])
