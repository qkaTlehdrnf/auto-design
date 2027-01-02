"""24인치 히트펌프 건조기 hp2: 7개 모듈로 나눈 상세 부품 모델.

M1 외장·구조 / M2 드럼·구동 / M3 히트펌프 냉매 회로 / M4 송풍·공기 경로 / M5 물 관리 / M6 도어·조작부 / M7 전장·센서
실행: python3 build2.py -> out/parts/*.step|stl, out/parts.json, out/steps.json, out/fasteners.json, out/bom.csv
"""
import math, os, json, sys, csv
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *
from beltpath import loop
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union

def poly_xz(g):
    return [tuple(c) for c in g.exterior.coords][:-1]

def prism_yz(g, x0, x1):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(list(g.exterior.coords)[:-1]).close().extrude(x1 - x0).val()
def prism_xz(g, y0, y1):
    s = xz_prism(poly_xz(g), y0, y1)
    for h in g.interiors:
        s = s.cut(xz_prism([tuple(c) for c in h.coords][:-1], y0 - 1, y1 + 1))
    return s

# ====================================================================== M1 외장·구조
module("M1")
step(1, "바닥판 (압축기 보강판 스폿용접, 웰드너트)과 조절 다리", (0, 0, 1), 60)
bp = Sheet(598.4, 645.4, 1.2, (0.8, 0.8, 20), (1, 0, 0), (0, 0, 1))
for e in ("u0", "u1", "v0", "v1"):
    bp.flange(e, 20)
for (x, y) in FEET:
    bp.hole((x, y, 20), 10.5)
for (x, y) in [(60, 330), (560, 440)]:   # 12-26 생산기술: (60,290) 은 전기함 밑 -> (60,330)
    bp.hole((x, y, 20), 10)   # 12-25 생산기술: 라인 팔레트 위치 핀 구멍 Ø10 (핀 높이 z30 까지 빈 자리 확인됨)
def bead(x0, x1, y0, y1):
    """프레스 비드: 폭 12, 높이 3 (윗면 8 폭 사다리꼴)."""
    if (x1 - x0) > (y1 - y0):
        yc = (y0 + y1) / 2
        return yz_prism([(yc - 6, 21.2), (yc + 6, 21.2), (yc + 4, 24.2), (yc - 4, 24.2)], x0, x1)
    xc = (x0 + x1) / 2
    return xz_prism([(xc - 6, 21.2), (xc + 6, 21.2), (xc + 4, 24.2), (xc - 4, 24.2)], y0, y1)
BEADS = [(24, 36, 390, 620), (64, 76, 390, 620)] + [(468, 588, y - 6, y + 6) for y in (225, 265, 305, 345)]
bp_extra = [bead(*b) for b in BEADS]
# 서버 모달 (S8R 4 mm): 모듈 아래 왼쪽 뒤 패널 모드 46.1 Hz (압축기 48.3 Hz) -> 아래로 누른 비드 3줄 (모듈 바닥과 안 닿게)
# rev4 결과 49.0 Hz (피크가 비드 끝 x266 으로 옮겨감) -> x150~330 으로 늘리고 x300 에 세로 비드로 묶음
BEADS_DN = [(150, 330, y - 6, y + 6) for y in (450, 495, 540)]
bp_extra += [yz_prism([(((y0 + y1) / 2) - 6, 20.0), (((y0 + y1) / 2) + 6, 20.0), (((y0 + y1) / 2) + 4, 17.0), (((y0 + y1) / 2) - 4, 17.0)], x0, x1)
             for (x0, x1, y0, y1) in BEADS_DN]
bp_extra += [xz_prism([(294, 20.0), (306, 20.0), (304, 17.0), (296, 17.0)], 444, 546)]
# rev5: 왼쪽 앞 51.9 Hz (+7.5 %) -> 짧은 아래 비드 2줄로 ±15 % 밖으로
BEADS_DN2 = [(160, 230, y - 6, y + 6) for y in (80, 112)]
bp_extra += [yz_prism([(((y0 + y1) / 2) - 6, 20.0), (((y0 + y1) / 2) + 6, 20.0), (((y0 + y1) / 2) + 4, 17.0), (((y0 + y1) / 2) - 4, 17.0)], x0, x1)
             for (x0, x1, y0, y1) in BEADS_DN2]
# 12-27 옆 나사 눌림: 바닥판 옆 플랜지도 같은 자리에 눌림 (옆판 눌림이 그 안에 포개짐, 나사는 바닥판 눌림 바닥 x3.3~4.5 / 595.5~596.7 에 박힘)
for _y in (80, 320, 566):
    bp.fhole("u0", (1.4, _y, 30), 13.0); bp.fhole("u1", (598.6, _y, 30), 13.0)
_bp_cups = []
for _y in (80, 320, 566):
    _bp_cups.append(xtube(15.4, 3.44, 3.3, 4.5, _y, 30).fuse(xtube(15.4, 13.0, 2.0, 3.3, _y, 30)))
    _bp_cups.append(xtube(15.4, 3.44, 595.5, 596.7, _y, 30).fuse(xtube(15.4, 13.0, 596.7, 598.0, _y, 30)))
bp_extra += _bp_cups
add("base_pan", None, SECC + " 1.2", LASER + " + 비드 프레스 + 웰드너트", 1, sheet=bp,
    note="비드 6줄 위로 + 아래로 3줄(x150~330)·묶음 1줄 (12x3), 압축기 아래 2.0 · 드라이브 아래 1.5 보강판", fuse=bp_extra)
dx0, dx1, dy0, dy1 = CMP_DOUBLER
add("base_doubler_cmp", box(dx0, dx1, dy0, dy1, 18.0, 20.0).cut(zcyl(26, 10, 25, *FEET[1])), SPCC + " 2.0", "레이저 절단, 바닥판 밑에 스폿용접 8점", 1)
# 서버 3 g: 오른쪽 플랜지 (588.6, 351) 217~222 MPa -> 드라이브 브래킷 다리 아래 보강판
add("base_doubler_drv", box(560, 597.2, 300, 400, 18.5, 20.0).cut(zcyl(6, 10, 25, 570, 396)), SPCC + " 1.5", "레이저 절단, 바닥판 밑에 스폿용접 6점", 1)
for i, (x, y) in enumerate(FEET):
    add(f"leveling_foot_{i+1}", union(zcyl(40, 0, 8, x, y), zcyl(10, 8, 19.5, x, y)), "강 + 고무", "표준품 M10 조절발", 1, kind="cots")
    hexn = cq.Workplane("XY", origin=(x, y, 13.5)).polygon(6, 19.6).extrude(6.5).val().cut(zcyl(10, 13, 21, x, y))
    add(f"weldnut_M10_{i+1}", hexn, "강", "표준품 M10 웰드너트", 1, kind="cots")

def side_panel(left):
    if left:
        s = Sheet(645.4, 829.2, 0.8, (0, 0.8, 20), (0, 1, 0), (1, 0, 0))
    else:
        s = Sheet(645.4, 829.2, 0.8, (600, 646.2, 20), (0, -1, 0), (-1, 0, 0))
    s.flange("u0", 15.8, span=(32, 827.4)).flange("u1", 15.8, span=(32, 827.4)).flange("v1", 15.8)
    ua, ub = (550, 600) if left else (645.4 - 600, 645.4 - 550)
    s.frect("v1", ua, ub, -1, 17)
    s.frect("u0" if left else "u1", 221, 775 if left else 749, -1, 17)   # 12-27 생산기술·서비스: 왼쪽은 z795 까지 (앞 칸막이를 뺄 때 물통 가득 리드가 테에 걸림)
    # 12-27 생산기술: 옆 나사 24개는 낮은 둥근 머리 Ø10 x2.0 + 평평한 눌림 (바닥 Ø13, 깊이 2.5). CAD 는 눌림 자리를 Ø13 구멍으로 그림 (머리가 그 안)
    for (y_, z_) in SIDE_SCR:
        u_ = (y_ - 0.8) if left else (646.2 - y_)
        s.hole_uv(u_, z_ - 20, 13)
    return s
step(12, "왼쪽 옆판", (1, 0, 0), 150)
def _side_cups(left):
    out = []
    for (y_, z_) in SIDE_SCR:
        if left: out.append(xtube(13.0, 4.8, 2.5, 3.3, y_, z_).fuse(xtube(13.0, 11.4, 0.0, 2.5, y_, z_)))
        else: out.append(xtube(13.0, 4.8, 596.7, 597.5, y_, z_).fuse(xtube(13.0, 11.4, 597.5, 600.0, y_, z_)))
    return out
add("side_panel_L", None, SECC + " 0.8", LASER + " + 분체도장", 12, sheet=side_panel(True), fuse=_side_cups(True), note="QA 12-22: 아래 모서리 (들 때 손) 헴 접음, 앞판·윗판보다 0.3~0.4 mm 안쪽 (면 맞춤), 접지는 기존 바닥·칸막이 나사 (톱니 와셔, 맨 금속 자리)")
step(13, "오른쪽 옆판", (-1, 0, 0), 150)
add("side_panel_R", None, SECC + " 0.8", LASER + " + 분체도장", 13, sheet=side_panel(False), fuse=_side_cups(False), note="QA 12-22: 아래 모서리 (들 때 손) 헴 접음, 앞판·윗판보다 0.3~0.4 mm 안쪽 (면 맞춤), 접지는 기존 바닥·칸막이 나사 (톱니 와셔, 맨 금속 자리)")

step(14, "뒤 칸막이 묶음 (베어링 하우징·보강판·펠트, 위에서)", (0, 0, -1), 900, bench=True)
rb = Sheet(592.4, 593, 1.2, (3.8, 586, 255), (1, 0, 0), (0, -1, 0))   # 12-27 옆 나사 눌림 2.5 (597.4 -> 592.4)   # 12-25 생산기술: 폭 598.4 -> 597.4 (옆판과 한쪽 0.5, 넣을 때 도장 긁힘)
rb.flange("u0", 20).flange("u1", 20, span=(65, 593)).flange("v1", 20)
# 배관 노치: 안쪽 모서리 R12 (서버: 노치 모서리 (460, 318) 3 g 에서 211 MPa, 플랩 모드 44.5/49 Hz)
_nt = [(460 + 12 - 12 * math.cos(math.radians(a_)), 318 - 12 + 12 * math.sin(math.radians(a_))) for a_ in range(0, 91, 10)]
rb.poly([(598.7, 0, 254), (460, 0, 254)] + [(x_, 0, z_) for (x_, z_) in _nt] + [(598.7, 0, 318)])
rb.hole((CX, 0, CZ), 42)
rb.hole((45, 0, 800), 22)   # 12-27 물통 쪽 호스 (T) 고무 테 구멍
rb.hole((CX + 293 * math.cos(math.radians(45)), 0, CZ + 293 * math.sin(math.radians(45))), 21)   # 12-26 드럼 홀 센서 받침 구멍 (받침 Ø20, 플랜지 Ø26 이 덮음). 17:4x 서비스·생산기술: 축 r295 -> r293, 센서 폭 12 -> 5 라 받침째 빠짐
RB_HOLES = [(CX + 200 * math.cos(math.radians(a)), CZ + 200 * math.sin(math.radians(a))) for a in range(0, 360, 30)]
for (x, z) in RB_HOLES:
    rb.hole((x, 0, z), 56)
# 테두리 플랜지 + 버링 구멍. 50 Hz 모드를 올리려 모서리 리브(스웨이지)를 넣음
rb_ribs = []
for (x0, x1, z0, z1) in [(30, 570, 812, 822), (40, 560, 257, 265)]:
    rb_ribs.append(box(x0, x1, 582.3, 584.8, z0, z1))
for (x0, x1, z0, z1) in [(22, 32, 280, CZ + R_DR), (568, 578, 330, CZ + R_DR)]:
    rb_ribs.append(box(x0, x1, 582.3, 584.8, z0, z1))
for (x0, x1, z0, z1) in [(444, 452, 268, 338), (444, 566, 330, 338)]:     # 노치 둘레 리브
    rb_ribs.append(box(x0, x1, 582.3, 584.8, z0, z1))
# 서버 rev4: Ø56 구멍 열(r200) 사이 웹 47.1 Hz (압축기 48.3) -> 구멍 열 안·밖 링 비드 (r159~164, r236~241, 높이 2.5)
rb_ribs += [ytube(498, 488, 582.3, 584.8, CX, CZ), ytube(328, 318, 582.3, 584.8, CX, CZ)]
# 서버 9차: 허브 앞뒤 흔들림 12.9 Hz (드럼 뒤 절반 4.3 kg 이 1.2 판 가운데) -> 방사 비드 6개 (구멍 사이 15°+60k, r112~245)
for a_ in range(15, 360, 60):
    rb_ribs.append(box(CX + 112, CX + 245, 582.3, 584.8, CZ - 4, CZ + 4).rotate(V(CX, 0, CZ), V(CX, 1, CZ), a_))
add("rear_bulkhead", None, SECC + " 1.2", LASER + " + 리브 프레스", 14, sheet=rb, fuse=rb_ribs,
    note="1.0 -> 1.2 mm, 세 변 20 mm 플랜지, 둘레 리브 (높이 2.5)")
add("rear_bulkhead_leg", union(box(3, 23.5, 586.0, 587.5, 21.2, 300), box(3, 23.5, 586.0, 607, 21.2, 22.7), box(22.0, 23.5, 587.5, 607, 21.2, 300)), SPCC + " 1.5", LASER + " + 절곡 (L 단면 다리: 뒤로 20 mm 플랜지 전체 높이 (앞뒤 강성), 작업대에서 칸막이에 나사 2개 후 같이 내려 바닥판에 1개)", 14)
_rd = box(CX - 150, CX + 150, 586.0, 588.0, CZ - 150, CZ + 150).cut(ycyl(116, 585, 589, CX, CZ))
for (x_, z_) in RB_HOLES:
    _rd = _rd.cut(ycyl(60, 585, 589, x_, z_))
# 서버 rev11: 앞뒤 3 g 에서 칸막이 왼쪽 아래 플랜지 (40, 265) 270~283 MPa -> 모서리 보강판 (뒤면, 다리 옆, 스페이서 자리 구멍)
add("rb_corner_doubler", box(24.5, 90, 586.0, 587.2, 256, 340).cut(ycyl(13, 585, 588, 40, 300)), SPCC + " 1.2", "레이저 절단, 칸막이 뒤면에 스폿용접 6점 (왼쪽 아래 플랜지 모서리)", 14)
add("bearing_doubler_rear", _rd, SPCC + " 2.0", "레이저 절단, 칸막이 뒤면에 스폿용접 12점 (가운데는 베어링 하우징 자리 Ø116)", 14)
add("bearing_doubler", ytube(220, 42, 582.8, 584.8, CX, CZ), SPCC + " 2.0", "프레스, 뒤 칸막이에 스폿용접", 14)
bh_ribs = [box(CX - 1.5, CX + 1.5, 589, 602, CZ + 28.5, CZ + 54).rotate(V(CX, 0, CZ), V(CX, 1, CZ), a) for a in range(0, 360, 60)]
# 서버 9차 (d): 허브 앞뒤 강성 -> 하우징 뒤를 Ø114 통으로 뒤판까지 늘려 뒤판 나사 3개로 같이 잡음 (덕트 가운데 구멍 r60 안, 스냅링 접근은 통 안으로)
_bh = union(ycyl(58, 586, 610, CX, CZ), ycyl(110, 586, 589, CX, CZ), *bh_ribs, ytube(114, 106, 589, 645.4, CX, CZ))
for k in range(4):
    a_ = math.radians(45 + 90 * k)
    _bh = _bh.fuse(ycyl(14, 589, 597, CX + 47.5 * math.cos(a_), CZ + 47.5 * math.sin(a_)))
for k in range(3):
    a_ = math.radians(90 + 120 * k)
    _bh = _bh.fuse(ycyl(10, 633, 645.4, CX + 49 * math.cos(a_), CZ + 49 * math.sin(a_)))
# 12-25 생산기술: y584 턱 (6204 바깥륜 받침 Ø41 < Da max 42), 뒤에서 압입해 턱까지
add("bearing_housing", _bh.cut(ycyl(47, 594, 611, CX, CZ)).cut(ycyl(41, 587, 595, CX, CZ)).cut(ycyl(30, 585, 590, CX, CZ)),
    "ADC12", "다이캐스트 + 베어링 자리 가공 (H7), 뒤 통 일체 (뒤판까지)", 14)
add("bearing_6204", ytube(47, 20, 594, 608, CX, CZ), "-", "표준품 6204-2RS", 14, kind="cots")
add("rear_felt_foam", ytube(540, 510, 575.2, 582.2, CX, CZ), "펠트 예압 부재 (기본 STS 스프링, 대안 홈 PU 폼), 자유 약 16 / 설치 7 mm (12-28 무른 스프링 7 N)", "타발 링, 뒤 칸막이에 점착. 12-25 QA·생산기술: 실당 축력 3~15 N. 생산기술·QA 최종 (19:08): 실당 강성 1.5 N/mm, 기준 9.5 N, 눌림 6.3 mm (자유 13.3, 설치 7) -> 12-28 성능·QA 묶음 ② (약 −4 W): 무른 스프링 강성 0.8 N/mm, 기준 7 N, 눌림 8.75 (자유 약 16, 설치 7); 공차 넣어 앞 4.3~8.4 N, 뒤 4.6~7.8 N (기준 3~15 N 안). 공차 앞 ±1.4, 뒤 ±1.0, 흔들림 1, 마모 1 mm, 뜨거운 드럼 앞으로 +0.4 mm 넣어 앞 4.4~12.6 N, 뒤 5.0~12.2 N. CAD 는 설치 자리 (두께 7 mm 링) 만, 스프링 형상 없음. 펠트 뒤 공기 길은 0.3 mm 실리콘 치마로 막음 (붙이고 뗄 수 있게, 비교 시험용). 대안: 1~1.5 kPa 폴리에테르 PU 폼에 둘레 방향 홈 (닿는 면적 1/3, 폴리에스터 PU 금지). QA 누설 대 축력 시험에 두 안 함께. 기본안 (뒤, 온전한 링): 1회전 평선 웨이브 스프링 Ø515 (중심), STS 17-7PH 6 x 0.35 mm, 10 파, 강성 어림 1.5 N/mm (생산기술 6 x 0.4 mm 10 파 1.4 N/mm 어림은 제 식 (Smalley) 으로 2.2 N/mm 라 0.35 mm 로), 12.6 N 에서 응력 약 208 MPa. 닿는 점 간격 약 160 mm 라 0.5 mm STS 받침 링으로 고르게", 14)
add("rear_felt_seal", ytube(540, 510, 565.5, 575.2, CX, CZ), "내열 아라미드 펠트", "12-25 생산기술: 펠트 + 예압 스프링 띠 (뒤는 받침 링 포함) + 실리콘 치마를 공급사가 한 덩어리 링으로 붙여 옴 (라인은 한 번에 끼움, 0.2 mm 손가락 베임·휨 방지). 수입 검사: 링 평탄도, 스프링 힘 둘레 3곳. 띠 접착, 폼 받침 띠로 드럼 뒤 테에 축방향 예압 3 mm. 12-25 축력 사양 (성능 토크 상한 운전 1.2 N·m, 기동 2.0 N·m / 실, 평균 반지름 254.5 mm, 마찰 계수 운전 0.3·정지 0.4 가정): 3 mm 압축에서 실당 축력 15 N 이하 (약 0.6 kPa), 펠트 마모 2 mm 뒤에도 5 N 이상. 폼 후보: 폴리에테르 PU 10 mm, 폭 15 mm, CLD 30 % 0.5~0.6 kPa (EPDM 독립기포는 수십 kPa 라 탈락). 시제품: 빈 드럼 전류로 실 토크 확인. 누설 예산 펠트 합 1.2 %. PET 니들 펠트는 시제품 마모 시험에서 비교", 14)

step(19, "앞 칸막이 묶음 (롤러 브래킷·롤러·린트 하우징·물통 하우징·수분 전극)", (0, 1, 0), 300, bench=True)
TANK = sbox(20.0, 695.0, 145.5, 842.0).difference(Point(CX, CZ).buffer(293.0, 512))   # 12-27 물통 6e (디자인 design/step_tank): x20~145.5, z695~842, 드럼 쪽 r293
TH_IN = sbox(18.0, 693.0, 147.5, 845.5).difference(Point(CX, CZ).buffer(291.2, 512))    # 하우징 안쪽 (옆 2, 지붕 안 z845.5, 드럼 쪽 r291.2)
TH_OUT = sbox(16.0, 691.0, 149.5, 847.5).difference(Point(CX, CZ).buffer(289.2, 512))   # 하우징 바깥 (살 2.0, 지붕 바깥 z847.5)
def tp(buf):
    g = TANK.buffer(buf, join_style=2) if buf else TANK
    return [tuple(c) for c in g.exterior.coords][:-1]
fbk = Sheet(592.4, 505, 1.2, (3.8, 61, 255), (1, 0, 0), (0, -1, 0))   # 12-27 옆 나사 눌림 2.5 (597.4 -> 592.4)   # 12-25 생산기술: 폭 597.4
fbk.flange("u0", 20).flange("u1", 20).flange("v0", 20, span=[(1.9, 140.2), (452.2, 590.5)]).flange("v1", 20, span=(148.2, 590.5))
fbk.hole((CX, 0, DOOR_Z), 380).hole((540, 0, 380), 20).rect((LINT[0] - 2, 0, 254), (LINT[1] + 2, 0, 372))
fbk.poly([(x, 0, z) for (x, z) in list(TH_OUT.buffer(2, join_style=2).exterior.coords)[:-1]])
add("front_bulkhead", None, SECC + " 1.2", LASER, 19, sheet=fbk, note="1.0 -> 1.2 mm, 네 변 플랜지, 롤러는 따로 브래킷")

step(22, "앞판 묶음 (경첩 보강판·경첩·조작부·도어 캐치)", (0, 1, 0), 200, bench=True)
fp = Sheet(600, 809, 0.8, (0, 0.8, 20), (1, 0, 0), (0, -1, 0))
fp.hole((60, 0, 95), 20).hole((86, 0, 95), 12).hole((73, 0, 95), 3.4).hole((CX, 0, DOOR_Z), 380).rect((159, 0, 43), (441, 0, 244)).rect((230, 0, 772), (580, 0, 822))
_tkh = sbox(18.0, 693.0, 147.5, 830).difference(Point(CX, DOOR_Z).buffer(214, 256))   # 12-25 디자인 부서: 물통 구멍 문 쪽 모서리 R214 (문 반지름 210)
fp.poly([(x, 0, z) for (x, z) in list(_tkh.exterior.coords)[:-1]]).rect((MXR(506, 518)[0], 0, 522), (MXR(506, 518)[1], 0, 538))
# 12-26 마케팅·생산기술·QA: 문 좌우 바꿈 (공장 두 종류 + 기사 전환 키트). 안 쓰는 쪽에도 경첩 나사 구멍·걸쇠 구멍을 같은 자리에 미리 뚫고 마개로 막음
_UX = lambda x: 600.0 - MX(x)   # 안 쓰는 쪽 x
for _zc in HINGE_Z:
    for (_x, _dz) in [(58, -20), (92, -20), (58, 20), (92, 20)]:
        fp.hole((_UX(_x), 0, _zc + _dz), 5.5)
fp.rect((600.0 - MXR(506, 518)[1], 0, 522), (600.0 - MXR(506, 518)[0], 0, 538))
fp.rect((506, 0, 64), (554, 0, 92))   # 12-27 실내 NTC 주머니 앞 구멍 48x28 (도면 R4, 둘레 그로밋). 디자인 킥 덮개 슬롯 4 x 40x2.6 이 앞을 가림
add("front_panel", None, SECC + " 0.8", "펀칭·전단 (보이는 모서리) + 분체도장", 22, sheet=fp, fuse=[ytube(381.6, 380.0, 0.8, 4.8, CX, DOOR_Z)],
    note="QA 12-22 안전: 문 구멍 Ø380 안쪽 버링 4 mm (빨래 넣을 때 팔), 옆 모서리 2 x 809 헴, 옆판보다 +0.3 mm 돌출. 접지: 경첩 볼트 1개에 톱니 와셔 + 맨 금속 자리 (IEC 60335-1 27절, 0.1 Ω 이하 전수 시험)")

step(28, "뒤판", (0, -1, 0), 100)
rp = Sheet(600, 809, 0.8, (0, 647, 20), (1, 0, 0), (0, -1, 0))
for i in range(8):
    rp.rect((480, 0, 60 + 18 * i), (575, 0, 70 + 18 * i))
rp.hole((CX, 0, CZ), 60).hole((40, 0, 60), 14).hole((150, 0, 100), 16)
rp.hole((100, 0, 800), 20.5).hole((45, 0, 800), 16.5)   # 12-27 (2) 배수 이음 위 자리 P x100 · T x45 z800 (생산기술·QA·서비스)
for _gx, _gz in [(0, 0)] + [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for r, n in ((16, 6), (32, 12)) for a in range(0, 360, 360 // n)]:
    rp.hole((FX + _gx, 0, FZ + _gz), 8)   # 12-27 송풍기 모터 통풍 그릴 Ø8 x 19 (약 9.5 cm², 시험 손가락이 안 들어감)
for k, (x, z) in enumerate(RB_STANDOFF):
    add(f"rb_standoff_{k+1}", ytube(12, 4.6, 586.0, 646.2, x, z), "강 (아연도금)", "표준품 스페이서 Ø12/Ø4.6 x 60.2 (뒤판 조립 때 끼움)", 28, kind="cots")
add("rear_panel", None, SECC + " 0.8", LASER + " + 분체도장", 28, sheet=rp, note="12-25 인증: 냉매 \"R290\" 와 가연성 경고 기호 (ISO 7010 W021), 충전량 g 을 지워지지 않게 (패드 인쇄 + 분체 위 투명 보호, 문지름 시험 IEC 60335-1 7.14) 정격 표시 옆에. 보조 응축기 배기 그릴, 스냅링 점검 구멍, 전원선·배수 호스 구멍. 12-22 구매: 정격·에너지·경고 표시를 분체도장 뒤 패드 인쇄 (x60~230, z560~780, 그릴·구멍·보강 채널 피함), 라인에서는 일련번호 라벨 1장만. 포장: 아래 받침 + 위에서 덮는 트레이 + 골판지 슬리브, 상자에 정격·에너지 문구 미리 인쇄")
# 서버 rev10: 뒤판 가운데 면외 강성이 낮아 허브 앞뒤 모드 15.6 Hz -> 바깥에 세로 햇 채널 (x240~360, 높이 12, 1.2 mm), 뒤판에 스폿용접
# 서버 rev12: 위 묶음 후 28.1 Hz (<30) -> 두께 1.2 -> 1.6 (서버 추정 +10 %)
_hc = union(box(240, 253.4, 647, 648.6, 22, 848), box(346.6, 360, 647, 648.6, 22, 848),
            box(253.4, 255, 647, 659, 22, 848), box(345, 346.6, 647, 659, 22, 848), box(255, 345, 657.4, 659, 22, 848))
_hc = _hc.cut(ycyl(60, 646, 660, CX, CZ))
add("rear_panel_stiffener", _hc, SECC + " 1.6", "롤포밍 햇 채널 + 레이저, 뒤판에 스폿용접 16점 (뒤판 묶음), 뒤로 12 mm 튀어나옴", 28)
step(29, "윗판", (0, 0, -1), 100)
tpn = Sheet(600, 647, 0.8, (0, 0, 849.2), (1, 0, 0), (0, 0, 1))
tpn.flange("v0", 20.8, -1).flange("v1", 20.0, -1)   # 뒤 플랜지: 뒤판 보강 채널 위 끝을 묶는 자리
add("top_panel", None, SECC + " 0.8", "펀칭·전단 + 분체도장", 29, sheet=tpn,
    note="QA 12-22: 옆 모서리 2 x 640 헴, 옆판보다 +0.4 mm 돌출. 접지: 뒤 플랜지 나사 (scr_stf_top) 1개에 톱니 와셔 + 맨 금속 자리. 세탁기 위 설치는 적층 키트 필수 (넘어짐)")

add("top_panel_doubler", box(18.0, 160.0, 15.0, 45.0, 847.1, 849.2), SECC + " 2.0 (윗판 밑에 스폿 4점)", PROG, 29,
    note="12-27 생산기술: 앞 턱을 딴 자리 보강 (x18~160, y15~45, z847.1~849.2). 100 N 에 0.42 mm 눌림 (물통 윗면·플로트 날개 z844.6 과 2.5 mm)")
# ====================================================================== M3 히트펌프 (모듈 하우징)
module("M3")
step(2, "히트펌프 모듈 아래 하우징 (섬프 일체 사출)", (0, 0, -1), 300)
m = MOD; t = m["t"]
ML = box(m["x0"], m["x1"], m["y0"], m["y1"], m["z0"], m["z1"])
ML = ML.cut(box(m["x0"] + t, m["x1"] - t, m["y0"] - 1, m["y1"] - t, m["floor"], m["z1"] + 1))     # 안쪽 (앞 열림)
ML = ML.cut(box(m["x0"] + t, m["x1"] - t, m["y0"] - 1, m["y1"] - t, m["z0"] - 1, m["floor"] - 3))  # 바닥 아래 비움 (리브로 받침)
for x in (200, 300, 400):
    ML = ML.fuse(box(x - 0.9, x + 0.9, m["y0"] + 20, m["y1"] - t, m["z0"], m["floor"] - 3))      # 바닥 받침 리브 (1.8 = 0.6t, 싱크 방지)
for y in (60, 230, 400):
    ML = ML.fuse(box(m["x0"] + t, m["x1"] - t, y - 0.9, y + 0.9, m["z0"], m["floor"] - 3))
ML = ML.cut(ycyl(118, m["y1"] - t - 1, m["y1"] + 1, FX, FZ))                     # 송풍기 흡입구 (뒷벽)
for (y0, y1) in [(EVAP["y0"], EVAP["y0"] + 2), (EVAP["y0"] + EVAP["depth"] - 2, EVAP["y0"] + EVAP["depth"]),
                 (COND["y0"], COND["y0"] + 2), (COND["y0"] + COND["depth"] - 2, COND["y0"] + COND["depth"])]:
    ML = ML.fuse(box(FIN_X[0], FIN_X[1], y0, y1, m["floor"], COIL_Z[0]).cut(box(FIN_X[0] + 20, FIN_X[1] - 20, y0 - 1, y1 + 1, m["floor"], m["floor"] + 2.5)))   # 배수 슬롯 6 -> 2.5 mm (서버 CFD: 아래 바이패스 33 m³/h)
ML = ML.cut(box(m["x0"] + 0.5, m["x1"] - 0.5, 296.5, 299.5, m["floor"] - 2.0, m["z1"] + 1))   # 12-27 생산기술·QA: 응축기 뒤 칸막이는 따로 사출 (cond_rear_divider), 옆벽 홈 0.5·바닥 홈 2 mm 에 위에서 끼움   # 응축기 뒤 칸막이: 창 = 핀 면 (바이패스 막음, 서버 CFD 49 %)
# 증발기 옆 틈 막음 벽 (바이패스 42 %). 오른쪽은 흡입관 꺾임(y143)을 피해 L자: 앞 y137~139 + 관판 연장 x431.1~432.3
ML = ML.fuse(box(m["x0"] + t, FIN_X[0], EVAP["y0"] - 2.5, EVAP["y0"] - 0.5, m["floor"], m["z1"]))
ML = ML.fuse(box(438.0, m["x1"] - t, 137, 139, m["floor"], m["z1"]))   # 카세트 열팽창 여유 2 mm (shrink_fit)          # 카세트 오른벽(x436) 바깥
ML = ML.fuse(box(TS_X[1][1] - 2.5, TS_X[1][1], 140.5, EVAP["y0"] - 0.5, m["floor"], m["z1"]))   # 1.2 -> 2.5 (서버 휨 7.7 mm: 홀로 선 얇은 벽)
ML = ML.fuse(box(FIN_X[1], TS_X[1][0], EVAP["y0"] - 2.5, EVAP["y0"] - 0.5, m["floor"], m["z1"]))
ML = ML.cut(box(m["x1"] - t - 1, m["x1"] + 1, 139, 297, m["floor"] + 10.0, m["z1"] + 1)).cut(box(m["x1"] - t - 1, m["x1"] + 1, 280, 290, m["floor"] + 8.0, m["floor"] + 11))   # 12-27 인증·QA: 받이 턱 10 mm (약 54 mL), 넘침 턱 8 mm 는 뒤 y280~290   # 12-27 QA·인증: 아래 6 mm 는 남겨 칸 바닥 물받이 턱   # 12-27 오른벽 트기 (리턴 벤드 칸 = 캐비닛 공기)
ML = ML.fuse(box(422.0, 441.0, 153.0, 187.0, m["floor"] - 7.0, m["floor"] - 3.0)).cut(box(424.0, 439.0, 155.0, 185.0, m["floor"] - 4.0, m["floor"] - 1.0)).cut(box(424.0, 427.0, 155.0, 185.0, m["floor"] - 1.5, m["floor"] + 0.5)).cut(box(436.0, 439.0, 155.0, 185.0, m["floor"] - 1.5, m["floor"] + 0.5))   # 12-27 막이 주머니 (바닥 아래로 두껍게). 인증 14절: 막이 1 mm 내리고 가운데 x427~436 은 하우징 한 몸 1 mm 덮개, 양 끝 3 mm 만 열림
for (x, y) in MOD_BOSS:
    ML = ML.fuse(ztube(9, 3.3, 200, m["z1"], x, y))       # PT4 (파일럿 3.3, 벽 2.85). 사출 분석: 속 찬 보스 8.9 mm 기공 -> 코어 핀으로 속 비움
    if x < 200:
        ML = ML.fuse(box(m["x0"] + 1, x, y - 1.5, y + 1.5, 200, m["z1"]))
    elif x > 440:
        ML = ML.fuse(box(x, m["x1"] - 1, y - 1.5, y + 1.5, 200, m["z1"]))
    else:
        ML = ML.fuse(box(x - 1.5, x + 1.5, y, m["y1"] - 1, 200, m["z1"]))
for (x, y) in [(141, 25), (145, 270)]:   # 12-26 서비스: 뒤 귀는 끝을 x139 로 (전기함을 두고 모듈을 뺌), 나사 141 -> 145
    ML = ML.fuse(box(x - (6 if y > 100 else 8), m["x0"], y - 8, y + 8, m["z0"], m["z0"] + 3))
for (x, y) in [(464, 500)]:
    ML = ML.fuse(box(m["x1"], x + 8, y - 8, y + 8, m["z0"], m["z0"] + 3))
for (x, y) in [(464, 60), (464, 250)]:                 # 받침판 (2 mm) 위로 올린 귀
    ML = ML.fuse(box(m["x1"], x + 8, y - 8, y + 8, m["z0"] + 2, m["z0"] + 5))
sx0, sx1, sy0, sy1 = SUMP
sump = box(sx0, sx1, sy0, sy1, m["z0"] + 1, 80).cut(box(sx0 + 2.5, sx1 + 1, sy0 + 2.5, sy1 - 2.5, m["z0"] + 3.5, 81))
ML = ML.fuse(sump).cut(box(m["x0"] - 1, m["x0"] + t + 1, sy0 + 10, sy1 - 10, m["floor"], m["floor"] + 10))   # 섬프로 넘는 창
_sump_cover = box(sx0, sx1, sy0, sy1, 79, 82).cut(zcyl(42.6, 78, 84, 125, 340)).cut(zcyl(10, 78, 84, 112, 370)).cut(zcyl(14, 78, 84, 138, 310))   # 섬프 덮개 (펌프 자리, 둘째 플로트 자리 Ø14 (138,310)). 12-27 따로 사출 (아래)
# 12-27 생산기술·QA: 물받이를 뒤로 y380 -> 520 (x100~150). 늘린 바닥은 z30 (펌프 멈춤 수위) 에서 펌프 쪽으로 1° 내리막 (모델은 z30 평면, 뒤끝 z32.4), 덮개도 같이
ML = ML.fuse(box(sx0, sx1, sy1, 520.0, m["z0"] + 1, 80).cut(box(sx0 + 2.5, sx1 + 1, sy1 - 3, 517.5, m["z0"] + 3.5, 81)))
ML = ML.fuse(box(sx0 + 2.5, sx1, sy1 - 3, 517.5, m["z0"] + 3.5, 30.0))
_sump_cover = _sump_cover.fuse(box(sx0, sx1, sy1, 520.0, 79, 82))
# 12-27 왼쪽으로도 늘림 x72.5~100, y306~377.5 (바닥 z30), 사이 벽은 z30 위로 틈
ML = ML.fuse(box(70.0, sx0 + 2.5, sy0 + 4, sy1, m["z0"] + 1, 80).cut(box(72.5, sx0 + 3, sy0 + 6.5, sy1 - 2.5, 30.0, 81)))
ML = ML.cut(box(sx0 - 1, sx0 + 3, sy0 + 8, sy1 - 4.5, 30.0, 79))
_sump_cover = _sump_cover.fuse(box(70.0, sx0, sy0 + 4, sy1, 79, 82))
ML = ML.cut(box(m["x0"] - 1, m["x0"] + t + 1, sy1 + 10, 510.0, m["floor"], m["floor"] + 10))   # 늘린 물받이로 넘는 창 (뒤 방 y390~510)
# 12-27 생산기술: 물받이 창은 위로 z79 까지 터서 위아래 금형으로 빠지게, 덮개 혀가 z46~79 를 막음
ML = ML.cut(box(m["x0"] - 1, m["x0"] + t + 1, sy0 + 10, sy1 - 10, m["floor"] + 10, 79)).cut(box(m["x0"] - 1, m["x0"] + t + 1, sy1 + 10, 510.0, m["floor"] + 10, 79))
_sump_cover = _sump_cover.fuse(box(m["x0"] + 0.1, m["x0"] + t - 0.1, sy0 + 10.2, sy1 - 10.2, m["floor"] + 10.2, 79)).fuse(box(m["x0"] + 0.1, m["x0"] + t - 0.1, sy1 + 10.2, 509.8, m["floor"] + 10.2, 79))
_sump_cover = _sump_cover.fuse(box(m["x0"] - 1.0, m["x0"] + 0.2, sy0 + 10.2, sy1 - 10.2, 76.0, 79.05)).fuse(box(m["x0"] - 1.0, m["x0"] + 0.2, sy1 + 10.2, 509.8, 76.0, 79.05))   # 12-28: 혀가 덮개와 0.1 떨어져 따로 놀았음 -> 창 안쪽 (x149~150.2) 으로 잇는 목
ML = ML.cut(box(m["x0"] - 1, m["x1"] + 1, m["y0"] - 1, 30.0, m["z0"] - 1, 40.0)).fuse(box(m["x0"], m["x1"], 30.0, 31.5, m["z0"], 41.5)).fuse(box(m["x0"], m["x1"], m["y0"], 31.5, 40.0, 41.5))
for _x in (200.0, 400.0):
    ML = ML.fuse(box(_x - 3.5, _x + 3.5, 12.0, 17.0, 38.5, 40.0))   # 고압 덮개 나사 보스 (지붕 밑, 12-27 서비스: 나사는 모듈 쪽, 모듈과 같이 들림)   # 12-27 인증 25절 (나) + QA: 앞 끝 밑을 y30 까지 파냄 (공기 길·R290 벽 밖, 앞 방 바닥이 y31.5 까지 z41.5 로 솟음), 덮개 앞 물 떨어짐이 묶음에서 15 mm 이상 앞
for _x0 in (150.0, 452.0):   # 12-27 20:3x QA (메시 검사 뒤 최종): 고압선 가림 = 모듈 앞 벽 두 장 (x150~153, x452~455) 앞 끝 y12 -> y3, 끝 모서리 R1 (덮개 높은 벽 대신; 모듈 수지 V-0 또는 GWFI 850, 고압선 3 mm 안)
    ML = ML.fuse(cq.Workplane().add(box(_x0, _x0 + 3.0, 3.0, 12.5, 39.5, 245.0)).edges("|Z").edges("<Y").fillet(1.0).val())
ML = ML.fuse(box(m["x0"] + t, m["x1"] - t, 107.0, 109.5, m["floor"], 44.0))   # 앞 물막이 턱 z44 (앞 스펀지 실로 새지 않게, 필터 창 z45 부터)
ML = ML.fuse(prism_xz(Polygon([(m["x0"] + t, m["floor"]), (m["x1"] - t, m["floor"]), (m["x1"] - t, m["floor"] + 5.2)]), 299.0, m["y1"] - t))   # 뒤 방 바닥 물받이 쪽 1° (x153 z36 -> x452 z41.2)               # 섬프 덮개 (펌프 자리)
for _y in (90.0, 420.0):   # 12-25 생산기술: 15 kg 모듈 들 자리 (리프트 갈고리 귀, 밑면 z211), 리브 2장으로 받침
    ML = ML.fuse(box(m["x0"] - 12, m["x0"], _y - 12, _y + 12, 211, 214)).fuse(box(m["x0"] - 12, m["x0"], _y - 12, _y - 10.2, 214, 226)).fuse(box(m["x0"] - 12, m["x0"], _y + 10.2, _y + 12, 214, 226))
add("hp_module_lower", ML.clean(), PPT, MOLD + ", 두께 3, 빼기구배 1.5°, 섬프 일체", 2,
    note="바닥 z36 은 섬프 쪽으로 1° 경사 (모델은 평면). 아래는 리브 격자. QA 12-23 북미 화재 봉쇄: PP-T20 2.27 kg + 폼 0.56 kg 이 R290 코일 둘레 (100 °C 에서 약 39 bar) -> 북미 변형은 V-0 PP-T20, 또는 바닥 린트 구역과 모듈 사이 강판 차열판 (둘 중 원가 낮은 쪽, 화재 시험으로 확정)")
_dv = box(m["x0"] + 0.5, m["x1"] - 0.5, 297, 299, m["floor"] - 1.5, m["z1"]).cut(box(FIN_X[0], FIN_X[1], 296, 300, COIL_Z[0], COIL_Z[1]))
_dv = _dv.cut(box(155.0, 163.0, 296, 300, m["floor"] - 2, 42.0)).cut(box(195.0, 203.0, 296, 300, m["floor"] - 2, 42.0))   # 물 홈 2개 폭 8 (QA 확정, 막힘에 강한 쪽)
_dv = _dv.fuse(box(m["x0"] + t, 210.0, 299, 314, 43.0, 44.5)).fuse(box(m["x0"] + t, 210.0, 312.5, 314, 38.0, 43.0))   # 홈 뒤 물방울 지붕 (z43, 뒤로 15, 끝 5 mm 아래로)
add("cond_rear_divider", _dv.clean(), PPT, MOLD + " (12-27 생산기술·QA: 응축기 뒤 칸막이 따로 사출, 위에서 홈에 끼움, 위로 0.5 mm 놀 수 있음. 앞 방 응축수·자동 세척 물이 바닥 홈 2개 (x155~163, x195~203, z36~42) 로 뒤 방 -> 물받이. 물봉 없음 (모듈 밑 3.4 mm 라 12~20 mm 못 팜): 홈 바이패스는 성능 판정 대기)", 2)
add("sump_cover", _sump_cover.cut(ML).clean(), PPT, MOLD + " (12-27 생산기술: 물받이 덮개 따로 사출, 초음파 붙임 +3초. 혀 2개가 물받이 창 z46~79 를 막음. 둘째 플로트 자리 Ø14 (x138 y310) 남김, 지금은 마개)", 2)
add("overflow_probe", union(zcyl(8, 38.0, 60.0, 165.0, 470.0), zcyl(12, 60.0, 64.0, 165.0, 470.0)), "-",
    "표준품 넘침 2차 감지 전극 (스테인리스 두 핀, 수지 몸통, 머리 속 끝 저항 (물 밖, 공급사 몰딩: 선 끊김 = 무한대로 감지, 12-27 QA·생산기술·전장), 12-27 QA·전장: 1차 플로트와 다른 원리, 핀 끝 z38.5 = 높음 z35.5 위·넘침 턱 z44 아래, 칸막이 뒤 방에서 물받이 쪽 (바닥 z36.2) 끝). 젖으면 1초 뒤 E21 (31판). 모듈 위 하우징 리브에 끼움, 2핀 커넥터는 z150 위", 2, kind="cots")
add("module_seal_gasket", hollow_box(m["x0"], m["x1"], m["y0"], m["y1"], m["z1"], m["z1"] + 1.5, 3, open_faces=("z0", "z1", "y0")).cut(box(m["x1"] - 4, m["x1"] + 1, 139, 297, m["z1"] - 1, m["z1"] + 3)),   # 12-27 오른벽 튼 구간은 가스켓 없음 (관판 벽이 경계)

    "EPDM", "속 빈 D 프로파일 압출 가스켓, 모서리 접착 (자유 높이 4.0, 설치 1.5 = 압축 2.5 mm). 서버 rev12: 휨 0.77 mm 포함 압축 43~82 %. QA 12-22: 속 빈 D 는 약 70 % 에서 바닥 닿음 -> 공급사 하중-변위 곡선으로 82 % 에서 바닥 닿음 없음 확인 필수, 안 되면 설치 틈 2.0 + 자유 4.5 (38~73 %) 로 바꿈 (덮개 높이 +0.5)", 2)

# ----------------------------------------------------- 밀봉 히트펌프 모듈 받침판 (12-22)
step(1.7, "히트펌프 모듈 받침판 (공급사 작업대에서는 첫 부품. 라인에서는 1.9~10 단계 전체가 한 묶음으로 내려옴. 공급사 납품: 받침판 + 압축기 + 모듈 하우징·코일 + 보조 응축기, 위에서, M5 4개 + 보조 응축기 받침 M4 2개)", (0, 0, -1), 300)
pal = union(box(455.5, 597, 38, 192, 21.2, 23.2), box(455.5, 467.5, 192, 258, 21.2, 23.2),     # 압축기 자리 + 모듈 귀 받침 띠
            box(586, 587.5, 185, 593, 24.4, 75), box(586, 587.5, 185, 192, 23.2, 24.4), box(586, 587.5, 586, 593, 23.2, 24.4),                                             # 오른쪽 등뼈 (보조 응축기까지)
            box(586, 590, 185, 192, 21.2, 23.2), box(584.8, 590, 586, 612, 21.2, 23.2))       # 앞 연결, 뒤 발 (보조 응축기 받침 위)
_pd = -40.0   # 12-26 서비스: 기둥이 드럼 모터 나사 손 자리를 막음 -> 앞으로 40 mm (QA 토출관 모드 재해석 대상)
pal = pal.fuse(box(576, 587.5, 296 + _pd, 316 + _pd, 73.5, 75)).fuse(box(576, 577.5, 296 + _pd, 316 + _pd, 75, 289)).fuse(box(576, 584, 314.5 + _pd, 316 + _pd, 75, 289)).fuse(box(570, 584, 294 + _pd, 306 + _pd, 287.5, 289))   # 12-25 생산기술·QA: P 클립 1 (y300) 기둥 (L 단면 1.5, 등뼈에서 뻗음, 공급사가 클립까지 장착). 옆 강성 어림 300 N/mm 이상
pal = pal.fuse(zcyl(8, 23.2, 45, 589, 74)).cut(xcyl(11, 585, 589, 240, 60))   # 12-25 생산기술: 들 자리 (받침판 M8 스터드 (589, 74), 등뼈 구멍 Ø11 (y240, z60))
pal = pal.cut(box(594.7, 601.0, 0.0, 700.0, 0.0, 400.0))   # 12-27 서비스: 오른쪽 끝 x597 -> 594.7 (바닥판 눌림 안쪽 밑에 걸려 모듈이 곧게 안 올라옴)
add("hp_pallet", pal.clean(), SPCC + " 2.0 (등뼈 1.5)", LASER + " + 절곡 + 클린치 너트 M8 x3 (2.0 mm 판용, 토크 아웃·푸시 아웃 ≥ 체결 토크·3 g 하중 x1.5, 공급사 자료 첨부), M4 x3, 등뼈 스폿용접",
    1.7, note="공급사 조립 단위, 공급사 전수 운전 시험 (압축기 전력, 코일 ΔT, 일련번호 기록). 본체와 냉매 이음 0 (전선·배수·공기 경로만). 운송 중 보조 응축기 쪽은 등뼈로 고정")
# ----------------------------------------------------- 압축기
step(3, "압축기 (방진고무·슬리브 위, 볼트 3개)", (0, 0, -1), 300)
foot = unary_union([Point(x, y).buffer(14, 32) for (x, y) in GROM] + [Point(*CMP).buffer(46, 64)]).convex_hull
footp = xy_prism([tuple(c) for c in foot.exterior.coords][:-1], 33, 36)
for (x, y) in GROM:
    footp = footp.cut(zcyl(15, 32, 37, x, y))
shell = union(zcyl(100, 45, 230, *CMP), cq.Solid.makeSphere(50, V(CMP[0], CMP[1], 230)).intersect(box(0, 600, 0, 640, 229, 248)))
shell = shell.fuse(zcyl(92, 36, 45, *CMP))   # 아래 받침 (방진고무 반경 68 안쪽)
cmp_ = union(shell, footp,
             zcyl(45, 95, 225, CMP[0], 190), pipe([(CMP[0], 190, 95), (CMP[0], 190, 75), (CMP[0], 162, 75)], 9.52),
             xcyl(22, CMP[0] + 49, CMP[0] + 56, CMP[1], 160),                               # 퓨자이트 단자 자리
             pipe([(CMP[0] + 45, 96.0, 215.0), (CMP[0] + 45, 45.0, 215.0)], 6.35))
# 공정관 (01-01 인증 154-8절·생산기술 자리): 압축기 오른쪽 앞 x570 z215, y80 -> y45 (35 mm, 색 띠는 y80 에서 잼). CAD 의 어림 몸통은 x570 에서 앞면 y93 이라 y93~80 은 이음 관으로 그림 (실제 몸통 자리는 압축기 도면 확인). 띠: 몸통에서 8~18 빨강 (공급사 눌러 막고 땜), 20~30 파랑 (집게 밸브, "모듈을 떼고 바깥에서"). 압축기 공급사가 이 자리를 받는지 미확인 (못 받으면 윗면에서 띄우는 안)
# 공정관 (12-31 인증 108절·서비스: 곧은 길이 7.5 -> 35 mm, 앞으로 (−y) 눕힘. 앞쪽 끝 15 mm = 집게 밸브 자리, 뒤쪽 = 출하 때 눌러 막고 땜하는 자리, 강판·떨리는 부품에서 10 mm 이상)
add("compressor_R290", cmp_.clean(), "-", "표준품 R290 인버터 BLDC 로터리 약 7 cc (12-27 QA 공급사 도면 조건: 단자함 안 외장 과부하 보호기·서모 접점 없음, 보호는 인버터 전류·몸통 NTC 만. 어큐뮬레이터 일체, 같은 쉘·다리 자리). 사용자 12-23 결정: 전 세계 인버터 1종 (전압·주파수와 무관, 주 PCB DC 버스에서 구동). 운전 35~90 Hz, 에코 55 Hz (예전 8 cc 50 Hz 용량), 빠른 코스 66 Hz. 57~64 Hz 는 금지 대역 (뒤 조립체 가로 모드 60.2/60.4 Hz). 충전: 북미 외 140 g, 북미 114 g 이하 변형 (UL 3xLFL 보수 한도) -> 모세관은 성능 재정합. 북미 R290 판매 가능 여부 (EPA SNAP 건조기 용도) 는 확인 못 함 -> 인증 대행·UL 문의 필요. 구매 12-23: 압축기는 우리가 지정 구매해 모듈 공급사에 사급 (공급사 마진 제외, 대당 약 -6 $)", 3, kind="cots", mass_kg=8.0,
    note="후보: 가정용 건조기용 R290 8 cc 급 로터리. 중반 정상점 입력 약 0.48 kW (sim2 재정합)")
for i, (x, y) in enumerate(GROM):
    g = union(zcyl(26, 23.2, 33, x, y), zcyl(14.6, 33, 36, x, y), zcyl(26, 36, 42.5, x, y)).cut(zcyl(12, 20, 44, x, y))
    add(f"cmp_grommet_{i+1}", g, "NBR 50 Shore A", "표준품 방진고무 (아래 링 2 mm 낮춤: 받침판 위)", 3, kind="cots")
    add(f"cmp_sleeve_{i+1}", ztube(12, 8.4, 23.2, 42.5, x, y), "강", "표준품 슬리브 (고무 과압축 방지)", 3, kind="cots")
add("cmp_terminal_cover", box(CMP[0] + 50, CMP[0] + 70, CMP[1] - 22, CMP[1] + 22, 140, 185).cut(zcyl(101, 130, 200, *CMP)).cut(xcyl(23, CMP[0] + 45, CMP[0] + 58, CMP[1], 160)),
    "PBT V0", "단자 덮개만, PBT V-0 (12-26 전장·QA·구매: 인버터라 PTC 기동기·몸통 밖 OLP 없음, 몸통 밖 보호기는 R290 점화원이라 금지)", 3, kind="cots")

# 12-26 전장·QA·인증·구매·서비스: 압축기 몸통 NTC (독립 몸통 과열 하드웨어 차단 E49, 센서 고장 E51). 몸통 −x 면 (x475, y115), 높이 z176 (z150~180 안, 띠가 단자 z149~171 을 피함)
#   고정: 금속 띠 (SUS301 폭 8 x 0.5, 귀 조임) + 띠에 건 판 스프링 클립이 NTC 러그를 몸통에 누름 + 열전도 접착 (실리콘 1.5 W/mK, 두께 0.1~0.3). QA: 85 °C·85 % 500 h + 운전 진동 뒤 당김 30 N 에서 안 떨어짐
#   누름 힘: 클립 8~12 N (러그 10 x 14 면압 약 0.06~0.09 MPa, 공차 ±20 %, 인증 시료 값. 바꾸면 재시험), 띠 장력 60~90 N
#   단열 캡: 실리콘 스펀지 6 mm (러그·띠 다리 위, 바깥 바람이 센서를 식히지 않게)
#   배선: AWG24 2선 실리콘 피복, 몸통 둘레로 단자 쪽 (+x) 압축기 하네스까지 약 170 mm + 여유 30, 끝에 2핀 커넥터 (모듈 12핀 커넥터의 예비 2핀으로, NTC 만 따로 교체)
_NZ = 175.0   # NTC 높이 (z150~180 안). +x 쪽 단자 덮개 (z140~185) 때문에 띠는 그 위 z188~196 에 두고, 띠에 건 판 스프링 클립이 러그를 누름
add("comp_shell_ntc", box(471.0, 475.0, 108, 122, _NZ - 7, _NZ + 7), "-", "표준품 NTC 10k B3435 ±1 % 러그형 (구리 러그 10 x 14 x 4, 에폭시 봉지, 120 °C 연속·150 °C 단시간). 열전도 접착 + 판 스프링 클립으로 몸통 −x 면 (x475, y115, z175 ±3) 에 누름. 위치 공차 y ±3, z ±3 (인증 시료)", 3, kind="cots")
_band = ztube(101.6, 100.6, 188, 196, *CMP).cut(box(460, 476, 106, 124, 187, 197)).fuse(box(469.8, 470.4, 106, 124, 188, 196))
add("comp_ntc_band", _band, "SUS301 폭 8 x 0.5", "귀 조임 띠 z188~196 (단자 덮개 위, 공구로 한 번 조임, 장력 60~90 N). 클립 위만 바깥으로 넘어감 (모델은 띠 끊고 다리 판)", 3, kind="cots")
add("comp_ntc_clip", box(470.4, 471.0, 108, 122, _NZ - 5, 198), "SUS301 판 스프링 0.6 (경화)", "띠 밑에 끼우는 판 스프링: 아래 끝이 러그를 누름 8~12 N (공차 ±20 %, 인증 시료 값). 위 끝은 띠 위로 접어 걸어 빠지지 않음", 3, kind="cots")
add("comp_ntc_cap", box(464.0, 469.8, 104, 126, _NZ - 11, 200), "실리콘 스펀지 6 mm (UL 94 V-0)", "단열 캡: 러그·클립·띠 다리 위에 접착", 3, kind="cots")

# ----------------------------------------------------- 증발기·응축기 (관·핀·U벤드 각각)
step(4, "증발기·응축기 (모듈에 위에서 내려 꽂음)", (0, 0, -1), 300)
def coil_layout(c, reverse_rows=False, start_top=False):
    rows, nt = c["rows"], c["ntube"]
    py = c["depth"] / rows
    ys = [c["y0"] + py / 2 + py * i for i in range(rows)]
    zs = [COIL_Z[0] + c["pitch_z"] / 2 + c["pitch_z"] * j for j in range(nt)]
    order = list(range(rows))[::-1] if reverse_rows else list(range(rows))
    seq = []
    for k, ri in enumerate(order):
        js = list(range(nt))
        up = (k % 2 == 0) != start_top
        seq += [(ys[ri], zs[j]) for j in (js if up else js[::-1])]
    return ys, zs, seq, py

def make_coil(name, c, material, process, reverse_rows, start_top, stub_dirs, note=""):
    ys, zs, seq, py = coil_layout(c, reverse_rows, start_top)
    yA, yB = c["y0"], c["y0"] + c["depth"]
    tubes, bends = [], []
    Do, Di = c.get("Do", 7.0), c.get("Di", 6.5)
    for (y, z) in seq:
        tubes.append(xtube(Do, Di, COIL_X[0], COIL_X[1], y, z))
    ends = []
    ncir = c.get("circuits", 1); per = len(seq) // ncir
    for i in range(len(seq) - 1):
        if (i + 1) % per == 0:
            continue   # 회로 사이: 굽힘 없음 (각 회로 입출구가 오른쪽 끝, 분배기·헤더는 공기 길 밖)
        xe = COIL_X[0] if i % 2 == 0 else COIL_X[1]
        nrm = (-1, 0, 0) if i % 2 == 0 else (1, 0, 0)
        (y0, z0), (y1, z1) = seq[i], seq[i + 1]
        bends.append(torus_bend((xe, y0, z0), (xe, y1, z1), nrm, Do, Di))
    # 입출구: 오른쪽 끝
    stubs = []
    for (k, route) in stub_dirs:
        y, z = seq[k]
        stubs.append(pipe([(COIL_X[1], y, z)] + route(y, z), Do, Di))
    # 핀 (실제 간격)
    fin_pts = [(y, z) for (y, z) in seq]
    n_fin = int((FIN_X[1] - FIN_X[0]) / c["fin"])
    fin_plate = cq.Workplane("YZ").rect(yB - yA, COIL_Z[1] - COIL_Z[0], centered=False).extrude(0.11).val()
    fin_plate = fin_plate.translate(V(0, yA, COIL_Z[0]))
    holes = cq.Workplane("YZ").pushPoints(fin_pts).circle(Do / 2).extrude(0.11).val()
    fin_plate = fin_plate.cut(holes)
    fins = [fin_plate.translate(V(FIN_X[0] + k * c["fin"], 0, 0)) for k in range(n_fin)]
    # 관판 (끝판) 2장 + 모듈 받침 다리
    sheets = []
    for k_, (xa, xb) in enumerate(TS_X):
        if k_ == 1:   # 12-27 생산기술·QA·인증: 오른쪽 관판 = 공기 길과 리턴 벤드 칸 사이 칸막이 (PP 벽 대신). 증발기·응축기 판은 따로 (열), 사이·둘레는 납땜 뒤 가스켓
            ya, yb = (yA - 0.5, 209.4) if name == "evaporator" else (210.6, yB + 0.2)
            ts = box(xa, xb, ya, yb, MOD["floor"] + 1.0, MOD["z1"] - 1.0)
            ts = ts.cut(cq.Workplane("YZ", origin=(xa - 1, 0, 0)).pushPoints(fin_pts).circle(Do / 2).extrude(xb - xa + 2).val())
            col = cq.Workplane("YZ", origin=(xb, 0, 0)).pushPoints(fin_pts).circle(Do / 2 + 0.8).extrude(2.0).val()
            col = col.cut(cq.Workplane("YZ", origin=(xb - 1, 0, 0)).pushPoints(fin_pts).circle(Do / 2).extrude(4).val())
            ts = ts.fuse(col)
        else:
            ts = box(xa, xb, yA - 0.5, yB + 0.2, COIL_Z[0] - 4, COIL_Z[1] + 4)
            ts = ts.cut(cq.Workplane("YZ", origin=(xa - 1, 0, 0)).pushPoints(fin_pts).circle(Do / 2 + 0.1).extrude(xb - xa + 2).val())
        sheets.append(ts)
    allp = tubes + bends + stubs + sheets
    body = cq.Compound.makeCompound(allp + fins)
    add(name, body, material, process, 4, note=note + f" 관 {len(seq)}개, 핀 {n_fin}장, 굽힘 {len(bends)}개 (왼쪽 x{COIL_X[0]} 은 머리핀 = 이음 없음, 오른쪽 x{COIL_X[1]} 은 납땜 리턴 벤드 = 관판 벽 밖 캐비닛 쪽, 12-27 QA·법률·인증)")
    blk = box(FIN_X[0], FIN_X[0] + n_fin * c["fin"], yA, yB, COIL_Z[0], COIL_Z[1]).cut(
        cq.Workplane("YZ", origin=(FIN_X[0] - 1, 0, 0)).pushPoints(fin_pts).circle(Do / 2).extrude(FIN_X[1] - FIN_X[0] + 2).val())
    PARTS[name]["check_shape"] = cq.Compound.makeCompound(allp + [blk])
    return seq, ys, zs

ev_seq, ev_ys, ev_zs = make_coil("evaporator", EVAP, "Cu Ø5x0.2 내면홈관 (머리핀) + Al 친수 코팅 핀 0.11", "3열 8단 2회로, 핀 간격 2.54 mm",
    reverse_rows=False, start_top=False,
    stub_dirs=[(0, lambda y, z: [(STUB_X, y, z), (STUB_X, y - 16.8, z), (STUB_X, y - 16.8, 256)]),
               (11, lambda y, z: [(449.0, y, z), (449.0, y + 9.77, z), (449.0, y + 9.77, 256)]),
               (12, lambda y, z: [(453.0, y, z), (453.0, y - 9.77, z), (453.0, y - 9.77, 256)]),
               (23, lambda y, z: [(STUB_X, y, z), (STUB_X, y, 256)])],
    note="12-27: 2회로 (관 12개씩). 냉매: 회로 A 위 뒤(열2, 관 23) 들어와 열1 (관 12) 나감, 회로 B 열1 (관 11) 들어와 아래 앞(열0, 관 0) 나감. 분배기 (모세관 끝) 와 흡입 헤더는 모듈 위 공기 길 밖, 회로별 출구 온도는 시제품에서. 법률 묶음 한도: 증발기 관 26개 이하, 응축기 바깥 부피 170 cc 이하, 응축기 두께 > 증발기")
co_seq, co_ys, co_zs = make_coil("condenser", COND, "Cu Ø5x0.2 내면홈관 + Al 핀 0.11", "4열 7단, 핀 간격 1.81 mm",
    reverse_rows=True, start_top=True,
    stub_dirs=[(0, lambda y, z: [(STUB_X, y, z), (STUB_X, y, 256)]), (27, lambda y, z: [(STUB_X, y, z), (STUB_X, y, 256)])],
    note="냉매: 뒤 열 위로 들어와 앞 열 위로 나감 (대향류).")
EV_IN = (STUB_X, ev_seq[23][0]); EV_OUT = (STUB_X, ev_seq[0][0] - 16.8)
EV_IN2 = (449.0, ev_seq[11][0] + 9.77); EV_OUT2 = (453.0, ev_seq[12][0] - 9.77)   # 12-27 2회로: 두 번째 입출구 (분배기·헤더는 덮개 위)
CO_IN = (STUB_X, co_seq[0][0]); CO_OUT = (STUB_X, co_seq[27][0])

# 12-27 (2판) 생산기술·QA·인증: PP 벽 + TPE 막은 납땜 열 (이음이 벽에서 1.5 mm, PP 165 °C) 로 안 됨 -> 오른쪽 금속 관판을 칸막이로 키움
#   (evaporator·condenser 의 STS304 0.8 판, 깃 구멍 확관 억지 약 0.1 mm). 판 둘레·두 판 사이·카세트 앞 모서리 틈 (약 50 mm², 인증) 은 납땜·헬륨 시험 뒤 EPDM 스펀지 가스켓
_g = union(box(TS_X[1][0], TS_X[1][1], 140.0, 299.0, m["floor"], m["z1"] + 1.5),
           box(TS_X[1][0] - 2.5, 438.0, 137.0, 140.5, m["floor"], m["z1"] + 1.5))
for _n in ("evaporator", "condenser", "hp_module_lower", "plinth_filter_cassette", "plinth_sponge", "ntc_evap_in", "module_seal_gasket"):
    if _n in PARTS:
        _c = PARTS[_n].get("check_shape", PARTS[_n]["shape"]) if _n in ("evaporator", "condenser") else PARTS[_n]["shape"]
        _c = _c.intersect(box(TS_X[1][0] - 4, 440.0, 135.0, 301.0, m["floor"] - 2, m["z1"] + 4))
        _g = _g.cut(_c)
_g = cq.Compound.makeCompound([_s for _s in _g.Solids() if _s.Volume() > 0.5])
add("ts_R_gasket", _g, "EPDM 스펀지 (독립기포, 난연 UL94 HF-1, 압축 50 %)", "U 홈 압출 (판 끝 감쌈, 닿는 폭 4 mm 이상) + 틈 채움 다이컷, 모듈 하우징에 넣을 때. 판 둘레·두 판 사이·카세트 앞 모서리. HF-1 은 실제 두께 + 점착제 상태 성적. 관판 두 장 각각 접지까지 0.1 Ω 이하 (도면 주석). 벽 누설 0.29 m³/h 이하 (흡입압, 노화 뒤, 공급사 전수 유량)", 4)
# 칸 바닥 = 물받이 (홈 없음, 물은 말림). 넘침은 뒤쪽 낮은 턱 (y280~290) 으로만 -> 팔레트 바닥 (압축기·단자·커넥터에서 먼 뒤쪽)
step(4.5, "증발기 옆 틈 폼 블록 (위에서 눌러 끼움)", (0, 0, -1), 250)
for k, (xa, xb) in enumerate(((m["x0"] + t, TS_X[0][0]),)):   # 12-27: 오른쪽 칸은 이제 공기 길 밖 (폼 필요 없음)
    add(f"evap_side_foam_{k+1}", box(xa, xb, 202.8, 208.3, m["floor"], m["z1"]), "EPDM 독립기포 폼 (난연 UL94 HF-1)",
        "타발 블록, 마지막 열 뒤 관 없는 자리 (옆 바이패스 30 m³/h 막음)", 4.5, kind="cots")
add("evap_top_foam", box(FIN_X[0], FIN_X[1], EVAP["y0"], EVAP["y0"] + EVAP["depth"], COIL_Z[1], m["z1"] + 1.5)
    .cut(box(FIN_X[0] + 29.5, FIN_X[1] - 29.5, EVAP["y0"] + 9.5, EVAP["y0"] + 12.5, COIL_Z[1], m["z1"] + 2)),
    "EPDM 독립기포 폼 (난연 UL94 HF-1)", "타발 블록, 코일 윗면 전체 (덮개가 눌러 고정, 누름 리브 자리 홈)", 4.5, kind="cots")
add("cond_top_foam", box(FIN_X[0], FIN_X[1], COND["y0"], COND["y0"] + COND["depth"], COIL_Z[1], m["z1"] + 1.5)
    .cut(box(FIN_X[0] + 29.5, FIN_X[1] - 29.5, COND["y0"] + 9.5, COND["y0"] + 12.5, COIL_Z[1], m["z1"] + 2)),
    "EPDM 독립기포 폼 (내열 100 C, 난연 UL94 HF-1)", "타발 블록, 응축기 윗면 전체 (서버 CFD: 응축기 위 바이패스 16.5 m³/h)", 4.5, kind="cots")
step(5, "모듈 위 덮개 (배관 꼭지가 그로밋을 지나감)", (0, 0, -1), 300)
MU = box(m["x0"], m["x1"], m["y0"], m["y1"], m["z1"] + 1.5, m["z1"] + 4.5)
MU = MU.cut(box(LINT[0] + 10, LINT[1] - 10, 62, 90, m["z1"], m["z1"] + 6))
MU = MU.cut(box(TS_X[1][1] + 2.5, m["x1"] + 1, 139, 297, m["z1"], m["z1"] + 8))   # 12-27: 리턴 벤드 칸 위 덮개도 틈 (캐비닛 공기, 관 꼭지 그로밋 필요 없음)
MU = MU.fuse(hollow_box(LINT[0] + 7, LINT[1] - 7, 59, 93, m["z1"] + 4.5, m["z1"] + 7, 3, open_faces=("z0", "z1")))
for y in (EVAP["y0"] + 10, COND["y0"] + 10):
    MU = MU.fuse(box(FIN_X[0] + 30, FIN_X[1] - 30, y, y + 2, COIL_Z[1] + 2, m["z1"] + 1.5))   # 코일 누름 리브
MU = MU.fuse(box(FIN_X[0], TS_X[1][1] - 2.5, EVAP["y0"] - 3.5, EVAP["y0"] - 1.5, COIL_Z[1] - 0.5, m["z1"] + 1.5))   # 코일 위와 0.5 겹침 (위 1 mm 틈 막음)   # 증발기 위 틈 (26 mm) 막음 벽
MU = MU.cut(box(150, 456, BELT_Y[0] - 8, BELT_Y[1] + 8, 250, 257))   # 12-25 QA: 드럼 아래를 감는 벨트 (외곽 4 mm) 와 덮개 틈 1.4 -> 6 mm 벨트 홈
MU = MU.fuse(zcyl(8.0, 256.0 - 7.0, 256.0, 515.0, 320.0)).cut(zcyl(2.5, 256.0 - 6.0, 257.0, 515.0, 320.0))   # 12-31 생산기술·인증 91절: 모세관 덮개용 막힌 나사 자리 (밑이 막힘, 관에 닿을 수 없음)
add("hp_module_upper", MU.clean(), PPT, MOLD + ", 나사 8개 + 가스켓 (분해 수리 가능)", 5)

# ----------------------------------------------------- 보조 응축기 묶음
step(1.8, "보조 응축기 묶음 (브래킷·코일·팬·슈라우드, 작업대 조립 후 위에서. 밀봉 모듈: 받침판보다 먼저)", (0, 0, -1), 300, bench=True)
a_ = AUX
add("aux_bracket", union(box(440, 466, 603, 627, 21.2, 22.7), box(466, 584, 584, 634, 21.2, 22.7), box(584, 590, 595, 614, 23.2, 24.7), box(584, 584.6, 595, 614, 21.2, 23.2), box(466, 584, 584, 585.5, 22.7, 40)), SPCC + " 1.5", LASER + " (받침판 등뼈 발 자리)", 1.8)
aux_tubes = []
ay = [a_["fy0"] + 7, a_["fy0"] + 21]
az = [a_["z0"] + 10.6 + 21.25 * j for j in range(8)]
aseq = [(ay[0], z) for z in az] + [(ay[1], z) for z in az[::-1]]
AX = (AUX_TS[0][0] - 3, AUX_TS[1][1] + 3)
for (y, z) in aseq:
    aux_tubes.append(xtube(7.0, 6.5, AX[0], AX[1], y, z))
for i in range(len(aseq) - 1):
    xe = AX[0] if i % 2 == 1 else AX[1]
    nrm = (-1, 0, 0) if i % 2 == 1 else (1, 0, 0)
    (y0, z0), (y1, z1) = aseq[i], aseq[i + 1]
    aux_tubes.append(torus_bend((xe, y0, z0), (xe, y1, z1), nrm, 7.0, 6.5))
AUX_IN = (473.0, 619.0); AUX_OUT = (473.0, 605.0)
aux_tubes.append(pipe([(AX[0], aseq[0][0], aseq[0][1]), (AUX_OUT[0], AUX_OUT[1], aseq[0][1])], 7.0, 6.5))
aux_tubes.append(pipe([(AX[0], aseq[-1][0], aseq[-1][1]), (AUX_IN[0], aseq[-1][0], aseq[-1][1]), (AUX_IN[0], AUX_IN[1], 240)], 7.0, 6.5))
aux_tubes.append(pipe([(AUX_OUT[0], AUX_OUT[1], aseq[0][1]), (AUX_OUT[0], AUX_OUT[1], 240)], 7.0, 6.5))
afin = cq.Workplane("YZ").rect(a_["fy1"] - a_["fy0"], a_["z1"] - a_["z0"], centered=False).extrude(0.11).val().translate(V(0, a_["fy0"], a_["z0"]))
afin = afin.cut(cq.Workplane("YZ").pushPoints(aseq).circle(3.5).extrude(0.11).val())
afins = [afin.translate(V(a_["fx0"] + k * 2.0, 0, 0)) for k in range(int((a_["fx1"] - a_["fx0"]) / 2.0))]
ats = []
for (xa, xb) in AUX_TS:
    s_ = box(xa, xb, a_["fy0"] - 1, a_["fy1"] + 1, 22.7, a_["z1"] + 4).cut(
        cq.Workplane("YZ", origin=(xa - 1, 0, 0)).pushPoints(aseq).circle(3.6).extrude(3).val())
    s_ = s_.fuse(box(xa - 8, xb, a_["fy1"] - 3, 636, 22.7, 26.2) if xa < 500 else box(xa, xb + 8, a_["fy1"] - 3, 636, 22.7, 26.2))   # 뒤쪽 바닥 다리 (나사 자리, 위에서 공구 접근)
    ats.append(s_)
add("aux_condenser", cq.Compound.makeCompound(aux_tubes + afins + ats), "Cu Ø7 + Al 핀 2.0", "2열 8단, 넘치는 열 300~400 W 를 실내로", 1.8)
ablk = box(a_["fx0"], a_["fx1"], a_["fy0"], a_["fy1"], a_["z0"], a_["z1"]).cut(
    cq.Workplane("YZ", origin=(a_["fx0"] - 1, 0, 0)).pushPoints(aseq).circle(3.5).extrude(a_["fx1"] - a_["fx0"] + 2).val())
PARTS["aux_condenser"]["check_shape"] = cq.Compound.makeCompound([s for s in PARTS["aux_condenser"]["shape"].Solids() if s.BoundingBox().xlen > 1] + [ablk])
add("aux_fan_shroud", box(466, 584, 588, 590, 22.7, 230).cut(ycyl(112, 587, 591, 525, 135)), "PP", MOLD, 1.8)
af = box(465, 585, 563, 588, 75, 195).cut(ycyl(116, 562, 589, 525, 135)).fuse(ycyl(40, 568, 583, 525, 135))
for a in (90, 210, 330):
    af = af.fuse(box(-1.5, 1.5, 581, 583, 0, 60).rotate(V(0, 0, 0), V(0, 1, 0), a).translate(V(525, 0, 135)))
add("aux_fan_120", af, "-", "표준품 DC 24 V 120x25 축류팬, 고속형 (전장 12-24: 24 V 보조 전원 하나로 통일, 성능 12-22: 실내 35 °C 넘으면 고속). 12-28 법률 (EP2920353): 바람은 뒤로 (+y) 만, 팬 (y563~588) -> 보조 응축기 (y600~628) -> 뒤판 루버로 내보냄. 압축기 (x525 y115) 는 팬 앞 448 mm 빨아들이는 쪽이라 압축기에 바람을 보내지 않음. 거꾸로 달지 않게 팬 틀 화살표 + 나사 4개 비대칭 자리는 다음 판)", 1.8, kind="cots")

# ====================================================================== M2 드럼·구동
module("M2")
step(1.3, "드럼 모터 앞 받침판·뒤 받침 (위에서, 바닥판에 나사. 밀봉 모듈보다 먼저)", (0, 0, -1), 300)
_al = math.dist(PIV, IDL); _ux, _uz = (IDL[0] - PIV[0]) / _al, (IDL[1] - PIV[1]) / _al; _nx, _nz = -_uz, _ux
def _rot(p, th):   # 피벗 둘레 회전 (+ = 벨트 늘어남 쪽, xz 시계 방향)
    a = math.radians(th); dx, dz = p[0] - PIV[0], p[1] - PIV[1]
    return (PIV[0] + dx * math.cos(a) + dz * math.sin(a), PIV[1] - dx * math.sin(a) + dz * math.cos(a))
IDL_SLACK, IDL_STOP = -11.5, 16.0   # 벨트 걸기 자리 (-25 mm), 멈춤 턱 (+34 mm, 1.6 %)
_pin0 = (PIV[0] + _ux * 40, PIV[1] + _uz * 40)          # 팔의 고정 핀 구멍 (피벗에서 40)
PIN_SLACK = _rot(_pin0, IDL_SLACK)                     # 받침판 쪽 핀 구멍: 팔을 걸기 자리로 돌렸을 때 맞음
STUD0 = (PIV[0] + _ux * 30, PIV[1] + _uz * 30)   # 팔에 코킹한 멈춤 스터드 (피벗에서 30), 받침판 호 슬롯 끝이 멈춤 (-13° / +16°)
db = box(465, 580, DRV_Y[0], DRV_Y[1], 21.2, 290).cut(ycyl(26, DRV_Y[0] - 1, DRV_Y[1] + 1, *MOT))
db = db.cut(ycyl(6.2, DRV_Y[0] - 1, DRV_Y[1] + 1, *PIN_SLACK))   # 12-25 생산기술: 벨트 걸기 자리 고정 핀 구멍 (뒤에서 Ø6 핀)
for _t in [x * 0.5 for x in range(-26, 33)]:
    db = db.cut(ycyl(6.6, DRV_Y[0] - 1, DRV_Y[1] + 1, *_rot(STUD0, _t)))   # 멈춤 호 슬롯 (폭 6.6, -13°~+16°): 벨트 걸기 -11.5° 와 늘어남 1.6 % 에서 멈춤
db = db.fuse(box(465, 580, DRV_Y[1], DRV_Y[1] + 20, 21.2, 24.2)).fuse(box(465, 468, DRV_Y[0], DRV_Y[1] + 20, 21.2, 290))
db = db.cut(box(468, 580, DRV_Y[0] - 1, DRV_Y[1] + 21, 24.2, 60).cut(box(468, 580, DRV_Y[0] - 1, DRV_Y[1] + 1, 24.2, 60)))
db = db.fuse(box(570.0, 584.5, DRV_Y[1], 484.0, 287, 290)).fuse(box(570.0, 572.0, DRV_Y[1], 484.0, 272, 290))     # P 클립 2 받침 탭 (뒤로)   # QA 12-23: 토출관 P 클립 받침 탭 (뒤로 절곡)
add("drive_bracket", db.clean(), SPCC + " 3.0", LASER + " + 절곡 (모터 앞면 + 아이들러 피벗)", 1.3)
# 성능 부서 (12-20): 유도 100 W -> BLDC 75 W (순증 약 +3 달러, 가중 약 0.09 kWh/회 절감). 같은 앞면 나사 자리·축·풀리
mot = union(ycyl(100, 395, 480, *MOT), ycyl(80, DRV_Y[1], 395, *MOT), ycyl(8, 358, DRV_Y[1], *MOT),
            box(MOT[0] - 18, MOT[0] + 18, 420, 460, MOT[1] + 49, MOT[1] + 63), ycyl(6, 480, 485, *MOT))   # 12-27 뒤 축 끝 Ø6 x5 (접지 솔 자리, 공급사 사양)
step(1.4, "드럼 모터 (뒤에서 받침판 구멍으로 축을 넣고 앞에서 나사 4개. 보조 응축기가 들어오기 전)", (0, -1, 0), 120)
add("drum_motor", mot, "-", "표준품 내전형 BLDC 75 W 310 V DC (센서리스, 정역·속도 가변 600~1800 rpm, 회전자 균형 G6.3 이상: QA 12-22), 3상 커넥터 위. 구동은 메인 PCB 인버터 단 (IPM 1개). 12-25 성능: 공급사에 열 확인 요청 (76 W 40분 뒤 64 W 130분, 주위 60 °C, 권선 등급 여유). 실패하면 같은 프레임 90 W (70 W 부하 효율이 75 W 이상)", 1.4, kind="cots", mass_kg=2.1)
add("drum_motor_pulley", ycyl(15.2, 363, 377, *MOT).cut(ycyl(8, 362, 378, *MOT)), "Al", "4PJ 풀리 유효 Ø15, 축에 압입", 1.4, kind="cots")
mc = box(MOT[0] - 40, MOT[0] + 40, 488, 490, 21.2, MOT[1] - 30).cut(ycyl(112, 487, 491, *MOT))
mc = mc.fuse(box(MOT[0] - 40, MOT[0] + 40, 490, 506, 21.2, 23.2))
add("drum_motor_cradle", mc, SPCC + " 2.0", LASER + " + 절곡", 1.3)
# 12-27 인증·QA·전장: 벨트 정전기. 접점은 풀리 반대쪽 축 끝 가운데 (모터 뒤 축 끝 Ø6, 베어링에 기대지 않음). 받침은 모터 받침대 뒷면에 M4 하나
#   (접지 그래프: 축 -> 솔 -> 받침 -> 받침대 -> 바닥판 접지)
_meb = union(box(MOT[0] - 6, MOT[0] + 6, 486.0, 488.0, 88.0, MOT[1] + 7), box(MOT[0] - 6, MOT[0] + 6, 480.0, 488.0, 88.0, 98.0)).cut(ycyl(4.3, 479, 489, MOT[0], 93))   # 12-27 서비스: 모터 뒷면에 달려 모터와 같이 빠짐 (받침대 구멍 r56 안)
add("motor_earth_bracket", _meb, "인청동 C5191 2.0 (주석 도금)", "프레스. 모터 뒷면 M4 + 접지선 (패스톤 -> 받침대 접지점). 모터 공급사 부분조립", 1.4)
add("motor_earth_spring", ycyl(6, 485, 486.0, *MOT), "-",
    "표준품 축 끝 접지 스프링 접점 (인청동 판 스프링 + 은 접점 Ø6, 예압 1 N, 모터 뒤 축 끝 가운데: 미끄럼 속도 거의 0. 12-27 QA: 탄소 솔은 전도성 가루 때문에 버림). 합격: 한 바퀴 돌려 최고 1 MΩ 이하 (새것 10 kΩ 이하), 운전 중 풀리 전위 100 V 이하 (QA)", 1.4, kind="cots")

step(7, "아이들러 암 (피벗 어깨볼트, 비틀림 스프링)", (0, 1, 0), 30)
arm_len = math.dist(PIV, IDL)
ux, uz = (IDL[0] - PIV[0]) / arm_len, (IDL[1] - PIV[1]) / arm_len
nx_, nz_ = -uz, ux
pts = [(PIV[0] + nx_ * 11, PIV[1] + nz_ * 11), (IDL[0] + nx_ * 11, IDL[1] + nz_ * 11),
       (IDL[0] - nx_ * 11, IDL[1] - nz_ * 11), (PIV[0] - nx_ * 11, PIV[1] - nz_ * 11)]
arm = xz_prism(pts, 377.0, 379.5).fuse(ycyl(22, 377, 379.5, *PIV)).fuse(ycyl(22, 377, 379.5, *IDL))
arm = arm.fuse(ycyl(12, 364, 377, *IDL))
arm = arm.cut(ycyl(6.2, 376, 380.5, *_pin0)).cut(ycyl(5, 376, 380.5, *STUD0))   # 고정 핀 구멍, 스터드 코킹 구멍
add("idler_arm", arm.clean(), SPCC + " 2.5", "레이저 + 스터드 용접", 7)
add("idler_pulley", ycyl(50, 365, 376, *IDL).cut(ycyl(12, 364, 377, *IDL)), "PA66 대전 방지 등급 (표면 저항 10^6~10^9 Ω, 12-27 전장·QA) + 6001ZZ", "표준품 아이들러 Ø50 (대전 방지 PA66)", 7, kind="cots")
add("idler_stop_pin", union(ycyl(5, 377.5, 379.5, *STUD0), ycyl(6, 379.5, DRV_Y[1] + 1.5, *STUD0)), "강", "표준품 리벳 스터드 Ø6 (팔에 코킹), 받침판 호 슬롯 안에서 움직이고 슬롯 끝이 멈춤 턱 (늘어남 +16° = 벨트 1.6 %, 느슨 -13°)", 7, kind="cots")
add("idler_torsion_spring", ytube(26, 18, 379.5, DRV_Y[0], *PIV), "스프링강 Ø2", "비틀림 스프링 (벨트 장력 약 100 N)", 7, kind="cots")

step(16, "드럼 묶음 (앞에서 밀어 축을 베어링에)", (0, 1, 0), 620, bench=True)
add("drum_shell", ytube(2 * R_DR, 2 * R_DR - 1.2, DR_Y0 + 1, DR_Y1, CX, CZ), STS + " 0.6", "롤 벤딩 + 심 용접 (엠보)", 16)
add("drum_front_ring", union(ytube(2 * R_DR - 1.2, 2 * R_DR - 30, DR_Y0, DR_Y0 + 1, CX, CZ), ytube(2 * R_DR - 1.2, 2 * R_DR - 3.2, DR_Y0 + 1, DR_Y0 + 15, CX, CZ)), STS + " 1.0", "프레스", 16)
head = union(ycyl(2 * R_DR - 1.2, DR_Y1 - 1.5, DR_Y1, CX, CZ), ytube(2 * R_DR - 1.2, 2 * R_DR - 4.2, DR_Y1 - 14, DR_Y1 - 1.5, CX, CZ))
hp_ = []
for rr in DRUM_HOLE_R:   # r238 열은 피로 때문에 없앰 (서버 FEM), 대신 r120~210 에 촘촘히 (압력손실 136 -> 약 25 Pa)
    n = int(2 * math.pi * rr / DRUM_HOLE_P)
    hp_ += [(CX + rr * math.cos(2 * math.pi * i / n), CZ + rr * math.sin(2 * math.pi * i / n)) for i in range(n)]
head = head.cut(cq.Workplane("XZ", origin=(0, DR_Y1 + 1, 0)).pushPoints(hp_).circle(3).extrude(3).val())
add("drum_rear_head", head, STS + " 1.5", "천공 + 프레스", 16, note=f"1.0 -> 1.5 mm, 흡기 구멍 Ø6 x {len(hp_)} (r150~225, 스파이더 테두리에서 40 mm 띄움)")
spider = ytube(220, 24, DR_Y1, DR_Y1 + 3, CX, CZ)
for a in range(0, 360, 60):
    ar = math.radians(a)
    spider = spider.fuse(box(CX - 4, CX + 4, DR_Y1 + 3, DR_Y1 + 8, CZ + 30, CZ + 108).rotate(V(CX, 0, CZ), V(CX, 1, CZ), a))
add("drum_spider", spider.clean(), SPCC + " 3.0 (아연 니켈 도금)", "프레스 + 리브 6개, 뒷판에 프로젝션 용접 12점", 16,
    note="서버 피로 해석 지적 반영: 허브 하중을 Ø220 까지 퍼뜨림")
add("drum_hub", union(ycyl(60, DR_Y1 + 3, DR_Y1 + 10, CX, CZ), ycyl(24, DR_Y1 + 10, 594, CX, CZ), ycyl(20, 594, 616, CX, CZ)).cut(ytube(21, 19, 611, 612.2, CX, CZ)),
    "S45C", "선반 (축 Ø20 g6, 스냅링 홈, 12-25 생산기술: 축 끝 모따기 1.5 x 15° + 센터 구멍 A2 (베어링 압입 안내)), 스파이더에 용접", 16)
lif = None
for a in LIFT_A:
    prof = cq.Workplane("XZ", origin=(0, DR_Y0 + 20, 0)).polyline([(-18, 0), (18, 0), (6, 45), (-6, 45)]).close().extrude(-(DR_Y1 - DR_Y0 - 40)).val()
    core_ = cq.Workplane("XZ", origin=(0, DR_Y0 + 22.5, 0)).polyline([(-15.4, -1), (15.4, -1), (4.6, 42.5), (-4.6, 42.5)]).close().extrude(-(DR_Y1 - DR_Y0 - 45)).val()
    prof = prof.cut(core_)                                    # 속 빔 2.5 mm 살 (DFM: 꽉 찬 26 mm -> 2.5 mm)
    for y_ in LIFT_Y:
        prof = prof.fuse(cq.Workplane("XY", origin=(0, y_, 0)).circle(5.0).extrude(30).val())   # 나사 보스 Ø10
    for y_ in (DR_Y0 + 135, DR_Y0 + 335):
        prof = prof.fuse(box(-15, 15, y_ - 1, y_ + 1, 0, 42))   # 칸막이 리브
    l = prof.translate(V(0, 0, -(R_DR - 0.6))).rotate(V(0, 0, 0), V(0, -1, 0), a - 270).translate(V(CX, 0, CZ))
    lif = l if lif is None else lif.fuse(l)
lif = lif.cut(ytube(700, 2 * R_DR - 1.2, 0, 660, CX, CZ))
add("drum_lifters_x3", lif, "PP", MOLD + " (속 빈 리프터, 나사 보스)", 16, note="QA 12-23 북미 화재 봉쇄: PP 308 g 이 드럼 안 연료 -> 북미 변형 STS430 0.6 프레스 리프터 (같은 나사 자리) 검토, 원가 구매 확인")
for i, (x, z) in enumerate(ROLL):
    add(f"drum_roller_{i+1}", ytube(40, 8, 98, 108, x, z), "PA66 + 608ZZ", "표준품 드럼 롤러", 19, kind="cots")
    add(f"roller_spacer_f_{i+1}", ytube(14, 8.4, RBR_Y[1], 98, x, z), "강", "표준품 스페이서", 19, kind="cots")
    add(f"roller_spacer_r_{i+1}", ytube(14, 8.4, 108, RBR_Y[2], x, z), "강", "표준품 스페이서", 19, kind="cots")
    # 앞벽은 넓혀 칸막이 아래 끝까지 덮음 (FEA: 칸막이 1.2 아래 가장자리 응력 230 MPa -> 보강판 역할)
    wall = Polygon([roll_rt(i, r, t) for (r, t) in [(R_DR + 6, -44), (R_DR + 80, -44), (R_DR + 80, 44), (R_DR + 6, 44)]]).intersection(sbox(0, 257.5, 600, 900)).difference(sbox(LINT[0] - 3.0, 0, LINT[1] + 3.0, 900))
    # 서버 rev3: 칸막이 1.2 가 옆 나사로만 잡혀 비틀림 (축 7.0 mm). 앞벽을 옆판까지 늘리고 옆판에 탭으로 나사 2개 (하중 경로 짧게)
    wall = wall.union(sbox(5.8, 262, 90, 335) if i == 0 else sbox(510, 262, 594.2, 335))   # 12-27 옆 나사 눌림 2.5   # 12-25 생산기술: 옆판과 0.5
    gus = box(3.8, 5.8, RBR_Y[0], 95, 262, 335) if i == 0 else box(594.2, 596.2, RBR_Y[0], 95, 262, 335)
    wall_r = Polygon([roll_rt(i, r, t) for (r, t) in [(R_DR + 6, -26), (R_DR + 80, -26), (R_DR + 80, 26), (R_DR + 6, 26)]]).intersection(sbox(0, 257.5, 600, 900))
    web = Polygon([roll_rt(i, r, t) for (r, t) in [(R_DR + 78, -26), (R_DR + 80, -26), (R_DR + 80, 26), (R_DR + 78, 26)]]).intersection(sbox(0, 257.5, 600, 900))   # 굽힘선 = 앞벽 끝 (한 장 판으로 U 굽힘, 서버 지적 T 접합 없앰)
    brk = union(prism_xz(wall, RBR_Y[0], RBR_Y[1]), prism_xz(wall_r, RBR_Y[2], RBR_Y[3]), prism_xz(web, RBR_Y[1], RBR_Y[2]), gus)
    add(f"roller_bracket_{i+1}", brk, SPCC + " 2.0", PROG + " (U 굽힘, 버링 탭 M5)", 19,
        note="롤러 축 양쪽 지지 (기존 외팔보 42 mm 대체)")
add("front_lip_ring", union(ytube(380, 376, 40, FB_Y, CX, DOOR_Z), ytube(392, 380, FB_Y - 1, FB_Y, CX, DOOR_Z)), STS + " 0.8", "딥드로잉", 19)
add("front_felt_foam", ytube(2 * R_DR - 10, 2 * R_DR - 40, 61, 68, CX, CZ).cut(box(LINT[0] - 16, LINT[1] + 16, 60, 96, 250, 380)), "펠트 예압 부재 (기본 STS 스프링, 대안 홈 PU 폼), 자유 약 16 / 설치 7 mm (12-28 무른 스프링 7 N)", "타발 링, 앞 칸막이에 점착. 12-25 QA·생산기술: 실당 축력 3~15 N. 생산기술·QA 최종 (19:08): 실당 강성 1.5 N/mm, 기준 9.5 N, 눌림 6.3 mm (자유 13.3, 설치 7) -> 12-28 성능·QA 묶음 ② (약 −4 W): 무른 스프링 강성 0.8 N/mm, 기준 7 N, 눌림 8.75 (자유 약 16, 설치 7); 공차 넣어 앞 4.3~8.4 N, 뒤 4.6~7.8 N (기준 3~15 N 안). 공차 앞 ±1.4, 뒤 ±1.0, 흔들림 1, 마모 1 mm, 뜨거운 드럼 앞으로 +0.4 mm 넣어 앞 4.4~12.6 N, 뒤 5.0~12.2 N. CAD 는 설치 자리 (두께 7 mm 링) 만, 스프링 형상 없음. 펠트 뒤 공기 길은 0.3 mm 실리콘 치마로 막음 (붙이고 뗄 수 있게, 비교 시험용). 대안: 1~1.5 kPa 폴리에테르 PU 폼에 둘레 방향 홈 (닿는 면적 1/3, 폴리에스터 PU 금지). QA 누설 대 축력 시험에 두 안 함께. 앞 링 견적값: 282° 링 약 7 N (실당 약 1.1 N/mm), 다리 띠 2.6 N 과 합쳐 앞 실 약 9.6 N (공차 넣어 4.6~13.8 N). 기본안 (앞, 아래 78° 는 린트 하우징 다리 띠): 호 모양 STS 17-7PH 0.2 mm 띠 (282°) 에 손가락 10개 (폭 8, 길이 30, 간격 약 28°), 손가락당 0.114 N/mm, 최대 휨 응력 약 541 MPa (17-7PH 필요, 301 은 부족)", 19)
add("front_felt_seal", ytube(2 * R_DR - 10, 2 * R_DR - 40, 68, 94.5, CX, CZ).cut(box(LINT[0], LINT[1], 60, 96, 250, 380)).cut(box(LINT[1], LINT[1] + 16, 60, 80, 250, 380)), "내열 아라미드 펠트", "12-25 생산기술: 펠트 + 예압 스프링 띠 (뒤는 받침 링 포함) + 실리콘 치마를 공급사가 한 덩어리 링으로 붙여 옴 (라인은 한 번에 끼움, 0.2 mm 손가락 베임·휨 방지). 수입 검사: 링 평탄도, 스프링 힘 둘레 3곳. 띠 접착, 폼 받침 띠로 드럼 앞 테에 축방향 예압 3 mm. 12-25 축력 사양 (성능 토크 상한 운전 1.2 N·m, 기동 2.0 N·m / 실, 평균 반지름 257.5 mm, 마찰 계수 운전 0.3·정지 0.4 가정): 3 mm 압축에서 실당 축력 15 N 이하 (약 0.6 kPa), 펠트 마모 2 mm 뒤에도 5 N 이상. 폼 후보: 폴리에테르 PU 10 mm, 폭 15 mm, CLD 30 % 0.5~0.6 kPa (EPDM 독립기포는 수십 kPa 라 탈락). 시제품: 빈 드럼 전류로 실 토크 확인. 누설 예산 펠트 합 1.2 %. PET 니들 펠트는 시제품 마모 시험에서 비교", 19)

step(17, "축 뒤에 스냅링 (뒤 덕트 가운데 구멍으로, 플라이어)", (0, -1, 0), 80, allow=[("circlip_DIN471_20", "drum_hub")])
add("circlip_DIN471_20", ytube(27, 19, 611, 612.2, CX, CZ).cut(box(CX - 3, CX + 3, 605, 620, CZ - 15, CZ)), "스프링강", "표준품 DIN 471 Ø20", 17, kind="cots")
step(18, "벨트 걸기 (유연 부품, 경로 검사 제외)", (0, 0, 0), 0)
tb = 4.0   # 12-25 QA: 실제 4PJ 두께 약 4 mm (2.4 는 리브 없는 값)
bpts, blen, bwraps = loop([((CX, CZ), R_DR + tb / 2 + 0.15), (IDL, -(25 + tb / 2 + 0.15)), (MOT, 7.5 + tb / 2 + 0.15)], n_arc=240)
band = Polygon(bpts).exterior.buffer(tb / 2, join_style=2)
bw = cq.Workplane("XZ", origin=(0, BELT_Y[0], 0)).polyline(list(band.exterior.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0])).val()
for ii in band.interiors:
    bw = bw.cut(cq.Workplane("XZ", origin=(0, BELT_Y[0] - 1, 0)).polyline(list(ii.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0] + 2)).val())
add("drum_belt", bw, "EPDM 폴리V 대전 방지 (ISO 1813, 12-27 인증·QA)", f"표준품 4PJ {round(blen / 5) * 5} 대전 방지 (ISO 1813)", 18, kind="cots")

# ====================================================================== M3 냉매 배관
module("M3")
step(10, "냉매 배관 경납 (현장, 경로 검사 제외)", (0, 0, 0), 0)
TOPZ = 256.0
DIS0 = (CMP[0], CMP[1] + 15)
DIS_X = 585.0   # 12-25 생산기술·QA: 토출관 y 방향 구간을 x473 (아이들러→드럼 벨트 바로 옆) 에서 x585 (벨트 고리 바깥, 벨트에서 약 80 mm) 로
add("pipe_discharge", pipe([(DIS0[0], DIS0[1], 248.0), (DIS0[0], DIS0[1], 300), (DIS_X, DIS0[1], 300), (DIS_X, AUX_IN[1], 300), (AUX_IN[0], AUX_IN[1], 300), (AUX_IN[0], AUX_IN[1], 240)], 6.35, 4.75),
    "Cu Ø6.35x0.8", "토출관 (압축기 -> 보조 응축기 = 과열 제거기)", 10)
add("pipe_suction", pipe([(EV_OUT[0], EV_OUT[1], TOPZ), (EV_OUT[0], EV_OUT[1], 283), (CMP[0], EV_OUT[1], 283), (CMP[0], 190, 283), (CMP[0], 190, 225)], 9.52, 7.92),
    "Cu Ø9.52x0.8", "흡입관 (증발기 -> 어큐뮬레이터)", 10)
add("pipe_aux_out", pipe([(AUX_OUT[0], AUX_OUT[1], 240), (AUX_OUT[0], AUX_OUT[1], 268), (588, AUX_OUT[1], 268), (588, CO_IN[1], 268), (CO_IN[0], CO_IN[1], 268), (CO_IN[0], CO_IN[1], TOPZ)], 6.35, 4.75),
    "Cu Ø6.35x0.8", "보조 응축기 -> 응축기 뒤 열 (Ø5 꼭지에 축관 경납)", 10)
add("pipe_liquid", pipe([(CO_OUT[0], CO_OUT[1], TOPZ), (CO_OUT[0], CO_OUT[1], 276), (560, CO_OUT[1], 276), (560, CO_OUT[1], 296), (560, 247, 296)], 4.76, 3.26),
    "Cu Ø4.76x0.75", "액관 (응축기 -> 드라이어, 가는 관으로 냉매량 줄임)", 10)
add("filter_drier", cyl_axis(19, (560, 342, 296), (560, 247, 296)),   # 12-31: 5 mm 앞으로 (출구 쪽 모세관을 벨트 면 y365 에서 17 mm 띄움)
    "-", "표준품 필터 드라이어 15 g (분자체 XH-9, 앞쪽 y255 로 들어와 뒤쪽 y350 으로 나감)", 10, kind="cots")
# 12-31 성능 요청: 모세관 1.8 m 를 다 그림. 남는 약 1.52 m 는 드라이어 옆 빈 자리 (모듈 윗면 위, x515 y440) 에 가운데 지름 44 코일 11바퀴 (z266~300, 간격 3.1), PP 실패 capillary_spool 에 감아 묶음
# 12-31 서비스·인증 80절: 코일·다리를 벨트 면 (y365~375) 앞으로 옮김, 도면 거리 20 mm 이상 (드라이어 8 mm 앞으로). 흡입관 가로 구간 z286 -> 283, 모세관 앞 가로 z288 -> 284 (인증 83절: 도는 드럼과 3 mm + 처짐·흔들림) (뒤로 가는 다리가 벨트와 2.6 mm 였음). 성능: 코일 지름 44 보다 줄이지 말 것 (굽힘 마찰 +3 %, 과열 +0.3 K)
CAP_C = (515.0, 320.0); CAP_R = 23.5; CAP_Z = (266.0, 300.0); CAP_N = 10
_hx = cq.Wire.makeHelix(pitch=(CAP_Z[1] - CAP_Z[0]) / CAP_N, height=CAP_Z[1] - CAP_Z[0], radius=CAP_R, center=V(CAP_C[0], CAP_C[1], CAP_Z[0]))
_hxs = cq.Workplane("XY").add(cq.Solid.sweep(cq.Wire.makeCircle(1.0, V(CAP_C[0] + CAP_R, CAP_C[1], CAP_Z[0]), V(0, 1, 0)), [], _hx, isFrenet=True)).val()
_cap_in = pipe([(560, 342, 296), (560, 344, 296), (560, 344, 300), (CAP_C[0] + CAP_R, 344, 300), (CAP_C[0] + CAP_R, CAP_C[1], 300)], 2.0)   # 위에서 바로 코일 맨 위 끝으로 (생산기술: 내려오는 곧은 다리 없앰)
_cap_legs = _cap_in.fuse(pipe([(CAP_C[0] + CAP_R, CAP_C[1], CAP_Z[0]), (CAP_C[0] + CAP_R, CAP_C[1] - 24.0, CAP_Z[0]), (CAP_C[0] + CAP_R, CAP_C[1] - 24.0, CAP_Z[0] - 4.0), (455, CAP_C[1] - 24.0, CAP_Z[0] - 4.0), (455, CAP_C[1] - 24.0, 284), (455, EV_IN[1], 284), (EV_IN[0], EV_IN[1], 284), (EV_IN[0], EV_IN[1], TOPZ)], 2.0), tol=0.01)
add("capillary_tube", _cap_legs.fuse(_hxs, tol=0.01),
    "Cu Ø2.0/1.4", "모세관 안지름 1.4 x 1.8 m (12-24 7 cc 인버터 45/55 Hz 재정합, 과열도 6.9~11.9 K. 남는 길이는 코일로 감음)", 10)
add("capillary_cap", cq.importers.importStep(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mfg", "check", "drum", "capillary_cap_placed.step")).val(),
    "PP V-2 이상 (인증 91절)", "사출, 땜·식힘 뒤 위에서 내려 끼움, 기둥 속 나사 하나 (모듈 윗면 막힌 나사 자리)", 10, kind="custom", nohole=True,
    note="12-31 생산기술 mfg/check/drum/capillary_cap.step: 뒤집은 실패 (갓 Ø59 + 기둥 Ø40) + 벨트 쪽 100도 벽 (살 2.0) 한 몸, 19 g. 벽·갓 맨 위가 관보다 5 mm 높음. 묶음 끈 셋 (60·180·300도 홈). 조립: 감기, 땜, 식힘, 덮개")
joint("scr_cap_cover", "PT 나사 M3x10 (01-01 생산기술: 기둥 깊이 +1.5; 12-31: 모세관 덮개, 모듈 윗면 막힌 나사 자리 = 관에 닿을 수 없는 자리, 인증 91절)", (CAP_C[0], CAP_C[1], TOPZ + 3.5), (0, 0, -1), 3, 9.5, 10,
      thread_into="hp_module_upper", clamps=["capillary_cap"])
add("hp_switch", union(xcyl(20, DIS_X - 30, DIS_X - 3.2, 530, 300)), "-", "표준품 고압 스위치 26 bar 개방 (자동 복귀 아님), 밀폐형 접점 (IEC 60079-15 nC 인증품 필수, 성적서 첨부, R290 점화원 방지. 12-27 QA: 누설 칸에서 247 mm)", 10, kind="cots")
# 01-01 인증 135·154-8절: 슈레더 서비스 밸브는 뺌 (진공·충전·압력 시험·회수는 공정관, 회수는 모듈을 떼어 바깥에서). 같은 T 자리에 저압 스위치 후보 (인증 155절, 법률·구매 답 전)
add("lp_switch", pipe([(CMP[0], 172.0, 286.0), (CMP[0], 172.0, 297.0), (CMP[0], 202.0, 297.0)], 6.35).fuse(ycyl(20, 202.0, 222.0, CMP[0], 297.0)), "-", "후보: 밀폐형 저압 스위치 (게이지 0.3 ±0.1 bar 아래에서 열림), 흡입관 T 에 땜 (슈레더 자리와 같은 이음 수), 전선은 커넥터", 10, kind="cots",
    note="01-01 인증 161절: 압축기 흡입구에 가장 가까운 저압 쪽 = 흡입관 마지막 수평부 (x525, y172, z283 위, 내려가기 18 mm 앞), 01-01 생산기술: 땜 열 때문에 구리 이음 관 30 mm 를 뒤로 눕혀 몸통 y202~222, z297 (흡입관 7.6, 액관 13.5, 드럼 44.7; 이음 관 떨림은 관 떨림 모델에서). 문턱 게이지 0.3 ±0.1 bar, 커넥터에 저항 (닫힘 2.0~2.4 kΩ, 열림 11.5~13 kΩ)")
for k, (p, nm) in enumerate([((DIS0[0] + 3.2 + 3, DIS0[1], 257), "ntc_discharge"), ((CO_OUT[0] - 3.2 - 3, CO_OUT[1], 270), "ntc_cond_out"),
                              ((EV_IN[0] - 3.5 - 3, EV_IN[1], 258), "ntc_evap_in"), ((EV_OUT[0] - 4.76 - 3, EV_OUT[1], 270), "ntc_suction")]):
    add(nm, zcyl(6, p[2] - 8, p[2] + 8, p[0], p[1]), "-", "표준품 NTC 10k 파이프 클립형" + (". 12-25 서비스·QA: 응축기 출구 관 -> 응축기 중간 패스 (14번째 리턴 벤드 근처, 두 상 구간) 로 옮김, 공급사 도면에 위치 표시. CAD 위치는 아직 출구 관 자리. 출구 관보다 약 1.5~2 K 높게 읽음 (문턱 60/64/67 °C 그대로)" if nm == "ntc_cond_out" else ""), 10, kind="cots")

# ====================================================================== M4 송풍·공기 경로
# QA 12-23: 토출관 1차 모드 70.3 Hz (인버터 운전 대역 안) -> 가운데에 고무 라이닝 P 클립 1개로 194 Hz. 압축기 쪽 끝은 고정하지 않음 (정적 응력)
step(10.5, "토출관 P 클립 (밀봉 모듈 내려놓은 뒤 관에 감아 닫고 받침판 윗변에 나사 1개. 유연 부품이라 경로 검사 제외)", (0, 0, 0), 0)
PCLIP_Y = (260.0, 480.0)   # 12-26 서비스: 300 -> 260 (드럼 모터 손 자리).   # 12-25 QA 모달: 클립 2개 -> 1차 164.7 Hz (1배 35~55, 2배 70~110 Hz 모두 벗어남). 하나 (y420, 119 Hz) 는 2 x 55 Hz 위 8 % 뿐이라 QA 선호 2개
for k_, _yc in enumerate(PCLIP_Y):
    pc = union(ytube(11.4, 6.35, _yc - 3, _yc + 3, DIS_X, 300), box(DIS_X - 4.2, DIS_X - 2.5, _yc - 3, _yc + 3, 290, 297),
               box(DIS_X - 14, DIS_X - 2.5, _yc - 3, _yc + 3, 290, 291.2))   # 발은 안쪽 (-x): 바깥쪽은 밀봉 모듈 등뼈 (x586) 가 내려오는 길
    add(f"dis_pclip_{k_+1}", pc, "STS304 + EPDM 라이닝" + (" (공급사 장착)" if k_ == 0 else ""), "표준품 P 클립 Ø6.35 폭 6 (고무 라이닝 1 mm, 관 외경 압축 고정). 받침판에서 앞·뒤로 뻗은 탭 위 (QA: 클립 강성 약 130 N/mm 면 배관 2.5 N/mm 의 50배)", 10 if k_ == 0 else 10.5, kind="cots")

module("M4")
step(8, "송풍기 묶음 (앞판·임펠러·외장 로터 모터, 작업대 조립 후 위에서, 바닥 아래에서 나사)", (0, 0, -1), 320, bench=True)
spts = [(FX + r_sp(th) * math.cos(th), FZ + r_sp(th) * math.sin(th)) for th in [2 * math.pi * k / 180 for k in range(181)]]
AIR = unary_union([Polygon(spts), Polygon([(FAN_OUT[0], FZ), (FAN_OUT[1], FZ), (DIFF_TOP[1], DIFF_TOP[2]), (DIFF_TOP[0], DIFF_TOP[2])])]).buffer(0)
OUTER = AIR.buffer(3, join_style=2)
fr = prism_xz(OUTER, FY[1], FY[4]).cut(prism_xz(AIR, FY[1] - 1, FY[4] - 3))
fr = fr.cut(box(DIFF_TOP[0], DIFF_TOP[1], RISER[2] + 3, RISER[3] - 3, DIFF_TOP[2] - 1, DIFF_TOP[2] + 4))   # 세움관으로 나가는 창
for (x, z) in FAN_BOSS:
    fr = fr.fuse(ytube(10, 3.3, FY[1], FY[1] + 16, x, z))
for (x, y) in FAN_FEET:
    # 바닥 다리 보스: 하우징 바깥 아래에서 바닥판까지
    zt = FZ - math.sqrt(max((r_sp(math.radians(270 + (x - FX) / 2)) + 3) ** 2 - (x - FX) ** 2, 0)) + 2
    fr = fr.fuse(ztube(9, 3.3, 21.2, zt, x, y))          # 속 빈 다리 (PT4 파일럿 3.3 끝까지, 벽 2.85, 사출 분석: 속 찬 다리 8.5 mm 기공)
fr = fr.cut(box(0, 600, 0, 660, 0, 21.2))
fr = fr.cut(ycyl(104, FY[3], FY[4] + 1, FX, FZ))   # 12-27 모터 밖: 뒷벽 구멍 (프레임 Ø100 + 테 2 mm)
add("fan_housing_rear", fr.clean(), PPT, MOLD + " (로그 나선 스크롤 + 확산부, 두께 3)", 8,
    note=f"혀 반지름 {R_T:.0f}, 나선 계수 {K_SP:.4f} ({math.degrees(math.atan(K_SP)):.1f}°), 목 {FAN_OUT[1]-FAN_OUT[0]:.0f} x 80"
         " | 12-28 성능 묶음 ⑥: 바깥에 난연 PE 폼 3 mm (HF-1, 막힌 틈 금지) 를 붙여 덕트와 합쳐 2.9 -> 1.8~2.1 W/K (둘레 틈 3.2 mm 가 한도). 온도 센서·화재 센서 자리 25 mm 안은 비움. CAD 에는 폼 모양 아직 없음 (틈 검사는 다음 판)")
fpl = OUTER.union(unary_union([Point(x, z).buffer(7) for (x, z) in FAN_BOSS]))
ff = prism_xz(fpl, FY[0], FY[1]).cut(ycyl(118, FY[0] - 1, FY[1] + 1, FX, FZ)).fuse(ytube(134, 118, FY[1], FY[1] + 2.0, FX, FZ))
ff = ff.cut(box(0, 600, 0, 660, 0, 23.5))   # 바닥판과 2.3 mm (열팽창 여유)
add("fan_housing_front", ff.clean(), PPT, MOLD + " (흡입 벨마우스 일체)", 8)
# 12-27 QA·인증·성능·마케팅: 송풍기 모터를 공기 길 밖으로 (축만 미로 실로 넣음). 모터 몸통은 뒤판 그릴로 실내 공기에 열린 통 (막힌 주머니 아님),
#   임펠러는 앞 허브판으로 축에 물림 (외장 로터 -> 내전형). 축 틈은 임펠러 눈 (빨아들이는 쪽) 이라 도는 동안 캐비닛 공기가 루프로 들어감
imp = union(ytube(170, 122, FY[2], FY[2] + 2, FX, FZ), ytube(170, 112, FY[3] - 4.5, FY[3] - 3, FX, FZ), ytube(118, 112, FY[3] - 41, FY[3] - 3, FX, FZ),
            ycyl(118, FY[3] - 41, FY[3] - 38, FX, FZ), ytube(20, 8, FY[3] - 47, FY[3] - 38, FX, FZ))
for k in range(36):
    th = 2 * math.pi * k / 36
    bl = (cq.Workplane("XY").box(17, FY[3] - 4.5 - FY[2] - 2, 1.2).val()
          .rotate(V(0, 0, 0), V(0, 1, 0), -math.degrees(th) - 35)
          .translate(V(FX + 76.5 * math.cos(th), (FY[2] + 2 + FY[3] - 4.5) / 2, FZ + 76.5 * math.sin(th))))
    imp = imp.fuse(bl)
imp = imp.cut(ytube(300, 170, FY[2] - 1, FY[3] + 1, FX, FZ)).cut(ycyl(8, FY[3] - 50, FY[3] - 30, FX, FZ))
add("fan_impeller_FC170x80", imp.clean(), "PP-G20 대전 방지 등급 (표면 저항 10^9 Ω 이하, 인증·QA 12-27)", MOLD + ", 전곡형 36날 Ø170 x 80, 정적 밸런싱 G6.3. 앞 허브판 (y591~601) 에 황동 인서트로 축 Ø8 D컷 + 너트. 모터 공급사가 축에 끼우고 밸런싱까지 해서 묶음 납품", 8)
_mf = union(ycyl(100, FY[3] - 35, FY[4] - 3, FX, FZ), ytube(128, 100, FY[3] - 1.5, FY[3] + 1, FX, FZ), ycyl(8, FY[3] - 49, FY[3] - 35, FX, FZ), ytube(30, 9, FY[3] - 37, FY[3] - 35, FX, FZ))
add("fan_motor_inner", _mf, "-", "표준품 내전형 BLDC 310 V 120 W 프레임 Ø100 x 39 (12-27: 공기 길 밖). 뒤 끝 덮개는 통풍 구멍 (실내 공기, 뒤판 그릴과 마주봄), 앞 끝 덮개에 미로 실 (축 Ø8, 틈 0.3 mm, 3단, 약 8 mm², 10년 마모 뒤 0.5 mm 로 CFD), 모터 둘레는 하우징 뒷벽 구멍 Ø104 + EPDM 테 (프레임 플랜지 Ø128 이 안쪽에서 눌러 막음). "
    "권선 NTC 를 권선에 묻음 (강화 절연, 시간 상수 5 s 이하) + 140 °C 비교기 -> 송풍 15 V 차단 (E25), 전류 꼭지 1.7 A 이하 (전류 저항 0.33 Ω, 전장). 축 접지: 전도성 베어링 그리스 + 프레임 접지선 (브러시·접점 없음). 커넥터는 뒤 끝 바깥 (공기 길 밖): 모터 6칸 C 파랑, 권선 NTC 4칸 B 파랑", 8, kind="cots", mass_kg=1.0)
add("fan_inlet_gasket", ytube(134, 118, MOD["y1"], FY[0], FX, FZ), "EPDM 스펀지", "타발 링", 8)

step(15, "뒤 덕트 (환형 플레넘 + 세움관, 뒤에서)", (0, -1, 0), 120)
d_o = union(ytube(2 * R_DR - 34, 115.5, RISER[2], RISER[3], CX, CZ), box(RISER[0], RISER[1], RISER[2], RISER[3], DIFF_TOP[2] + 3, 330),
            ytube(2 * R_DR + 4, 2 * R_DR - 46, 586, RISER[2], CX, CZ))
d_i = union(ytube(2 * R_DR - 40, 121.5, 585, RISER[3] - 3, CX, CZ), box(RISER[0] + 3, RISER[1] - 3, RISER[2] + 3, RISER[3] - 3, DIFF_TOP[2], 330.5))
duct = d_o.cut(d_i).cut(ycyl(12, 627, 650, 420, 420))   # NTC 는 고무 그로밋으로 (덕트 열팽창 1.6 mm 흡수)
for k in range(2):   # 세움관 위 꺾임 안내 날개 2장 (K 0.9 -> 0.3)
    x0v = RISER[0] + 3 + (RISER[1] - RISER[0] - 6) * (k + 1) / 3
    duct = duct.fuse(box(x0v - 0.75, x0v + 0.75, RISER[2] + 3, RISER[3] - 3, 262, 300))
add("rear_duct", duct.clean(), PPT + " 내열 등급 (열팽창: PP 1.5e-4 -> 8e-5)", MOLD + " 2분할 + 진동 용착 (QA 12-23 북미: 드럼 인접 구역 V-0 등급 또는 금속 라이너), 뒤 칸막이에 EPDM 스펀지 가스켓 (공칭 압축 2.0 mm, 휨 1.06 mm 흡수)", 15,
    note=f"세움관 {RISER[1]-RISER[0]-6:.0f} x {RISER[3]-RISER[2]-6:.0f} mm")

# 12-24 성능·구매 합의: 뒤 덕트·세움관 5 mm 난연 PE 폼 (가중 −0.079 kWh, sim2 UA_duct 3 -> 1 W/K). 칸막이 쪽 (y578 앞면) 은 안 붙임.
foam = ytube(2 * R_DR - 22, 2 * R_DR - 32, RISER[2] + 2, RISER[3] - 2, CX, CZ).cut(box(RISER[0] - 6, RISER[1] + 6, RISER[2], RISER[3], 0, CZ))
foam = foam.fuse(box(RISER[0] - 6, RISER[0] - 1, RISER[2] + 2, RISER[3] - 2, DIFF_TOP[2] + 6, CZ - 0.0))
foam = foam.fuse(box(RISER[1] + 1, RISER[1] + 6, RISER[2] + 2, RISER[3] - 2, DIFF_TOP[2] + 6, CZ - 0.0))
foam = foam.cut(ycyl(2 * R_DR - 32, RISER[2], RISER[3], CX, CZ))
foam = foam.fuse(ytube(2 * R_DR - 34, 140, RISER[3], RISER[3] + 3.0, CX, CZ)).fuse(box(RISER[0], RISER[1], RISER[3], RISER[3] + 3.0, DIFF_TOP[2] + 6, CZ)).cut(ycyl(140, RISER[3], RISER[3] + 4, CX, CZ))   # 12-24 성능 의견: 뒤판 쪽 4 mm 틈에 3 mm 폼 (뒤판과 1 mm)
add("rear_duct_foam", foam.clean(), "난연 PE 폼 5 mm (UL 94 HF-1 이상, 사용 80 °C)", "타발 + 아크릴 점착, 덕트 공급사 선부착", 15,
    note="플레넘 둘레 + 세움관 양옆 5 mm, 뒤판 쪽 면은 3 mm (뒤판까지 틈 4 mm, 1 mm 남김, 베어링 하우징 둘레 Ø140 피함). sim2 덕트 공기 최고 47 °C. 구매 추정 약 1.0 $")

step(19.1, "린트 하우징 (앞 칸막이 묶음과 함께)", (0, 1, 0), 300, bench=True)
lh = hollow_box(LINT[0], LINT[1], 61.5, 91, 252, 352, 2.5, open_faces=("z0", "z1"))
# 12-25 L3 (성능 권고, QA 선호): 막힌 벽 드럼 쪽 면을 드럼 입 테와 같은 면 (y91) 으로, 벽 y87~91
#   입구 r246 (다리 띠 홈 안벽 r251 과 5 mm 살), 드럼 쪽 가장자리 R3 / 뒤 R0.8 은 벽판만 따로 둥글려 합침
_IN = box(LINT[0] + 2.5, LINT[1] - 2.5, 83.5, 91, 252, 352)
_wp = box(LINT[0] + 2.5, LINT[1] - 2.5, 87, 91, 252, 352).cut(box(LINT[0] + 7, LINT[1] - 7, 86, 92, 258, 345).intersect(ycyl(2 * R_DR - 48, 80, 100, CX, CZ)))
WIN_R = "R3 (드럼 쪽) / R0.8 (뒤) CAD 반영"
for _R, _yv in ((3.0, 91.0), (0.8, 87.0)):
    _es = [e for e in _wp.Edges() if abs(e.BoundingBox().ymin - _yv) < 0.01 and abs(e.BoundingBox().ymax - _yv) < 0.01 and e.BoundingBox().xmin > LINT[0] + 3 and e.BoundingBox().xmax < LINT[1] - 3 and e.BoundingBox().zmin > 253 and e.BoundingBox().zmax < 351]
    try:
        _wp = _wp.fillet(_R, _es)
    except Exception as _e:
        WIN_R = "R3 CAD 실패, 도면 지시"
print("window fillet:", WIN_R)
lh = lh.cut(box(LINT[0] + 2.5, LINT[1] - 2.5, 86.9, 91.1, 252, 352)).fuse(_wp)
_cone = cq.Solid.makeCone(242.5, 246.0, 3.5, cq.Vector(CX, 83.5, CZ), cq.Vector(0, 1, 0))   # 벽 뒤 홈 둘레: 45° (위 보는 턱 없음)
lh = lh.fuse(_IN.intersect(box(0, 600, 83.5, 87, 0, 999)).cut(_cone))
lh = lh.cut(ytube(2 * R_DR - 9, 2 * R_DR - 38, 85, 91.2, CX, CZ).intersect(box(LINT[0] + 2.5, LINT[1] - 2.5, 80, 92, 250, 380)))   # 다리 띠 예압 홈 r251~265.5, y85~91
for _xa, _xb in ((LINT[0] - 0.1, LINT[0] + 2.6), (LINT[1] - 2.6, LINT[1] + 0.1)):   # 12-25 생산기술: 옆벽 위 다리 띠 끝 자리도 y88 까지 낮춤 (드럼 2.4 mm 밀림 때 끝 걸림 방지, 열린 옆면은 치마가 덮음)
    lh = lh.cut(ytube(2 * R_DR - 9, 2 * R_DR - 38, 88, 91.2, CX, CZ).intersect(box(_xa, _xb, 80, 92, 250, 380)))
for (x, z) in LINT_SCR:
    lh = lh.fuse(box(min(x, LINT[0]) - 6 if x < CX else LINT[1], max(x, LINT[1]) + 6 if x > CX else LINT[0], 61.5, 64, z - 8, z + 8))
for _ye, _s in ((61.5, 1), (91.0, -1)):   # 12-25 생산기술: 모듈 덮개 위를 틈 0 으로 미끄러지는 아래 모서리 양끝에 유도 경사 1 x 8 mm (모든 합치기 뒤에 깎음)
    _w = cq.Workplane("YZ", origin=(LINT[0] - 1, 0, 0)).polyline([(_ye, 251.9), (_ye + _s * 8, 251.9), (_ye, 253.0)]).close().extrude(LINT[1] - LINT[0] + 2).val()
    lh = lh.cut(_w)
add("lint_bridge_spring", ytube(2 * R_DR - 11, 2 * R_DR - 36, 85.5, 91, CX, CZ).intersect(box(LINT[0] + 3, LINT[1] - 3, 80, 92, 250, 380)), "STS 17-7PH 0.2 mm 손가락 띠 (자리 표시)", "12-25 L2: 다리 띠 예압. 손가락 3~4개 (앞 링과 같은 폭 8 길이 30), 합 약 0.4 N/mm, 공칭 2.6 N, 눌림 6.3 mm. 앞 링 282° 는 약 7 N 으로 줄여 앞 실 합 약 9.6 N (가장 조일 때 15 N 아래). 다리 띠 + 스프링 + 치마는 린트 하우징 공급사 일체 부착", 19)
add("lint_felt_bridge", ytube(2 * R_DR - 10, 2 * R_DR - 37, 91, 94.5, CX, CZ).intersect(box(LINT[0], LINT[1], 90, 96, 250, 380)), "내열 아라미드 펠트", "12-25 L3: 하우징 홈 (r251~265.5, y85~91) 안, 띠 폭 r251.5~265 (앞 펠트보다 안쪽 1.5 mm 좁음) 손가락 띠 위에 떠서 움직임. 양 끝은 앞 펠트 끝 (x150, x450) 과 맞대기 (틈 0), 실리콘 치마가 두 이음매를 20 mm 이상 덮음 (앞 펠트·하우징 공급사가 달라 이음매는 조립 때 맞춰짐, 누설 시험에서 두 이음매 따로). 12-25 QA: 앞 펠트 링의 아래 78° (린트 하우징 자리) 를 잇는 다리 띠. 하우징 뒷벽 (r250~265 막힌 벽) 에 점착, 드럼 앞 테에 접촉. 끝은 앞 펠트 끝과 맞대기, 하우징 옆벽 바깥 16 mm 자리도 이제 앞 펠트가 채움 (오른쪽은 드럼 출구·화재 NTC 자리 y68~80 만 홈). 예압 없음 (닿기만). QA 시험: 다리 띠만의 누설을 50·150 Pa, 공칭과 가장 느슨한 틈 (+1.4 mm, 마모 +1 mm) 에서. 열리면 스프링 손가락이나 폼 패드로 가벼운 예압 추가", 19)
add("lint_hall_sensor", box(144.5, LINT[0], 72, 80, 290, 305), "-", "표준품 수지 봉지 홀 스위치 (12-27 QA·인증·전장: 공기 길 안 접점 0, 리드 스위치에서 바꿈, 약 +0.1 $). 필터를 끼우면 필터 틀의 자석이 센서 앞 (소자까지 6 mm 이하, 넘으면 소결 페라이트). 출력 열린 드레인 + 주 PCB 끌어올림: 자석 있음 = 낮음 = 필터 있음. 자석 빠짐·선 끊김·전원 끊김은 모두 높음 = 필터 없음 (안전 쪽). 3선 약 0.6 m 주 PCB 저압 쪽, 커넥터는 공기 길 밖. 신호선 단락은 문 닫힐 때 홀 전원 10 ms 끄기로 찾음 (전장 fw_patch22 door_power)", 19, kind="cots")
# 12-28 성능 묶음 (바람길): 필터 출구 뒷벽 안면을 z263 에서 아래로 벌림, 안쪽 19.5 -> 약 24, 벽 2.5 이상 (생산기술 qa_inputs/airpath_1227/lint_housing_flare)
_AP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa_inputs", "airpath_1227")
lh = lh.cut(cq.importers.importStep(os.path.join(_AP, "lint_housing_now.step")).val().cut(cq.importers.importStep(os.path.join(_AP, "lint_housing_flare.step")).val()))
add("lint_housing", lh.clean(), "PP", MOLD, 19, note="QA 12-23 북미 화재 봉쇄: 드럼 인접 구역 -> 북미 변형 PP V-0 등급 (린트 필터 프레임 포함). 12-25 L3 (패키지 20:1x UTC): 막힌 벽 드럼 쪽 면은 드럼 입 테와 같은 면 (y91, 단차 0), 입구 r246 (약 13,250 mm², 홈 안벽과 살 5 mm 남기려고 r249 에서 줄임), 창 가장자리 " + WIN_R + ", 벽 뒤 다리 띠 예압 홈 r251~265.5 y85~91 (펠트가 덮음), 홈 둘레 벽 뒤는 45° 원뿔, 필터 망면까지 퍼짐 공간 7.5 mm (창 안), 띠 아래는 4 mm. L2 (45° 원뿔 목) 는 목이 좁아 +0.005~0.007 kWh 라 버림")
add("moisture_bars", union(box(240, 280, 88.6, 90.6, 300, 306), box(320, 360, 88.6, 90.6, 300, 306)), "STS304", "프레스 (전극 2개)", 19)
step(23, "린트필터 (문 입구 가운데로 넣어 슬롯에 아래로)", (0, 0, -1), 200, pre=((0, 1, 0), 80))
lf = hollow_box(LINT[0] + 3.5, LINT[1] - 3.5, 64.5, 79.5, 262, 338, 2, open_faces=("z1",))   # 12-25 L3: 뒤 망면 y79.5 (벽 y87 까지 퍼짐 공간 7.5 mm), 깊이 15 mm, 속 부피 약 330 cm³
lf = lf.fuse(box(280, 320, 64.5, 79.5, 336, 350).cut(box(282, 318, 66.5, 77.5, 335, 347)))
_lip = cq.Workplane("YZ", origin=(LINT[0] + 3.5, 0, 0)).polyline([(79.5, 262), (83.2, 262), (83.2, 265.7)]).close().extrude(LINT[1] - LINT[0] - 7).val()
lf = lf.fuse(_lip)   # 아래 립 45°: 퍼짐 공간 아래를 막고, 내려온 린트를 망면 쪽으로 미끄러뜨려 필터와 같이 나옴
_lfm = box(153.7, 155.3, 72.5, 79.5, 291, 304)
lf = lf.cut(_lfm)
add("lint_filter_magnet", _lfm, "본드 페라이트 (Br 약 0.4 T 급) 1.6 x 7 x 13, 두께 방향 (x) 착자", "필터 틀에 오버몰드 (완전히 감쌈). 생산기술 12-27: 출하 풍량 측정용 필터에도 같은 자석. 홀 소자까지 약 4.5 mm (6 mm 이하, 전장), 넘으면 소결 페라이트로. 극 방향은 금형 인서트 핀으로 하나로만", 23, kind="cots")
add("lint_filter", lf, "PP + STS304 #80 망 (2겹, 경첩 프레임)", MOLD + " 인서트", 23, note="12-25 QA (나): 왼쪽 틀 (x153.5~155.5, y72~80, z290~305) 에 페라이트 자석 오버몰드 (완전히 감쌈, 열린 주머니 접착 금지, 네오디뮴 쓰지 않음). 70 °C 습열 노화 뒤 뽑힘 50 N 이상, 1 m 모서리 낙하 10회. 금형 수정 약 0.3만 $. L3 뒤 망면 y79.5, 깊이 15 mm")
step(25, "플린스 필터 카세트 (앞 아래)", (0, 1, 0), 150)
# QA 12-22 조건부 수락 (구매 한 부품 문양안): 앞벽 2.0 균일, 옆벽은 앞벽과 1.0 (0.5t) 로 접합 후 2.0, 앞면은 앞판 바깥면보다 1.5 mm 들어감 (면 맞춤 -1.5 ±1.0), 세로 틈 위아래 2.0
cas = union(box(161, 439, 1.5, 3.5, 45, 242),
            hollow_box(164, 436, 3.5, 8, 45, 242, 1.0, open_faces=("z1", "y1", "y0")),
            hollow_box(164, 436, 8, 140, 45, 242, 2, open_faces=("z1", "y1", "y0")))
grid = box(166, 434, 122, 124, 47, 240)
for x in range(180, 430, 22):
    for z in range(55, 235, 22):
        grid = grid.cut(box(x, x + 18, 121, 125, z, z + 18))
cas = cas.fuse(grid)
add("plinth_filter_cassette", cas.clean(), "PP-T20", MOLD + " (스펀지 받침 격자, 앞면 문양 깊이 0.025 mm, 옆벽 구배 1.5° 이상: 문양 0.025 mm 당 1.5°)", 25, note="QA 12-22 수락 (휨 62만 절점: ΔT 3 K 0.75 mm 합격, 10 K 2.48 불합격). 금형 사양: 캐비티/코어 ΔT 3 K 이하, 앞면 아래 코어 쪽 냉각 배플, 수축 1.1 % 금형 보정 (278 mm 에서 약 3 mm, 틈 2.0 유지). 첫 사출품 앞면 평탄도 1.0 mm 이하 측정. 면 맞춤 -1.5 ±1.0 mm. 별도 덮개 없음")
add("plinth_sponge", box(166, 434, 124, 140, 47, 242), "PU 스펀지 20 ppi", "표준품 재단 스펀지 (물세척, 소모품)", 25, kind="cots")
add("plinth_cassette_seal", box(MOD["x0"] + 3, MOD["x1"] - 3, 100, 106, MOD["floor"], MOD["z1"]).cut(box(164, 436, 99, 107, 45, 242)),
    "EPDM 스펀지", "타발 테두리 실 (모듈 안쪽에 접착, 카세트가 구멍으로 끼워짐, 둘레 바이패스 막음)", 2, kind="cots")

# ====================================================================== M5 물 관리
module("M5")
step(11, "응축수 펌프 (섬프 덮개 위)", (0, 0, -1), 200)
add("condensate_pump", union(zcyl(40, 30, 95, 125, 340), box(102, 148, 322, 358, 82, 84), zcyl(8, 95, 105, 125, 340)),
    "-", "표준품 응축수 펌프 DC 24 V 12 W 브러시 없는 (BLDC 또는 동기 모터, 정류자 불꽃 없음, 12-26 전장·QA R290) (전 세계 공통, 주 PCB 24 V 공급), 섬프 플로트는 수지 봉지 홀 센서형 (12-27 QA: 공기 길 안 접점 0, 서비스: 수지로 채운 품번). 물이 낮으면 플로트가 아래 멈춤에 얹혀 자석이 센서 앞, 바닥에서 10~12 mm 뜨면 '높음' (자석 빠짐·선 끊김도 '높음' -> 펌프 60 s 뒤 E21). 공급사 도면에 아래 멈춤턱과 뜨는 폭 12 mm 이상 명기, 양정 1.2 m. 흡입구 z30 (긴 흡입 몸통, 섬프 바닥과 틈 5.3 mm, 옆 슬롯 컵 거름망으로 린트·침전물 막힘 방지), 정지 수위 z34 (모듈 바닥 z36 아래라 증발기 밑에 물이 고이지 않음, QA 12-20)", 11, kind="cots")
step(20, "물 호스 (펌프 -> 물통 하우징, 넘침 -> 섬프, 경로 검사 제외)", (0, 0, 0), 0)
# 12-27 (2판) 배수 호스 이음 위 자리 (생산기술·QA·서비스): 펌프 -> hose_pump_out (뒤 칸막이 밑을 지나 왼쪽 뒤 모서리 x12 로 올라감, 맨 위 z812 에 사이펀 끊기)
#   -> 뒤판 P (x100 z800, 닫히는 꽂음식 실물 30 mm, 바깥은 아래로 향한 엘보) -> 바깥 고리 호스 (R25 U, y659 안 (뒤 나사 머리 y662 안)) -> T (x45) -> 뒤 칸막이 고무 테 -> 물통 하우징 뒤 급수구.
#   배수 호스 모드: 고리 호스를 P 엘보에서 빼고 배수 호스를 꽂음. 뺄 때 남은 물은 뒤판 바깥으로 떨어지고, 그 아래 전기 부품·전원선 출구는 z 740 아래 (x40 z60)
add("hose_pump_out", pipe([(125, 340, 105), (125, 340, 135), (60, 340, 137), (60, 615, 141), (12, 615, 142), (12, 615, 812), (12, 608, 812), (60, 608, 812), (60, 608, 838), (100, 608, 838), (100, 608, 800), (100, 614, 800)], 8, 5),
    "실리콘 Ø8/5 (굽힘 반지름 25 이상)", "펌프 -> 사이펀 끊기 -> 뒤판 배수 이음 P (CAD 길이 1.26 m, 속 물 약 24 mL; 옛 글 1.9 m 는 틀림. P 앞 U 여유 60 mm: 뒤판 붙인 뒤 호스 끝을 구멍 밖으로 빼서 이음을 꽂고 밀어 넣어 1/4 돌림). 아래 가로 구간은 펌프 쪽으로 내리막 (펌프 z135, 왼쪽 끝 z142), 세로 구간 물은 사이펀 끊기가 공기를 넣으면 펌프 쪽으로 빠짐. 펌프 출구 체크 밸브는 펌프와 한 몸 공급 (밸브 자리 물 빠짐 홈, 구멍 Ø0.4 상당: 멈춘 뒤 24 mL 가 3~5분에 물받이로, 도는 중 되돌림 5 % 이하). 재질 동결 성적 (-40 °C 24 h, 갇힌 물 그대로). 걸이 hose_clip 6개", 20, kind="cots")
add("siphon_vent", union(zcyl(12, 816, 828, 12, 615), zcyl(14, 828, 832, 12, 615), zcyl(6, 832, 836, 12, 615)), "-",
    "표준품 사이펀 끊기 밸브 (12-27 전장·서비스·QA: 열린 구멍 안 됨). 우산 고무: 호스 안이 음압 (펌프 멈춘 뒤 사이펀) 일 때만 공기가 들어가고, 양압 (펌프 도는 중, 호스 끝 1.0 m 까지 약 2 kPa, 바깥 물이 높을 때) 에서는 닫힘. 여는 압력 -0.5 kPa 이하 (음압 0.5 kPa 안에서 열림), 닫힘 0~15 kPa 새지 않음. 위 꼭지 (Ø6) 는 덜 닫혀 샌 물을 siphon_return 으로 넘침 호스·섬프에 되돌림", 20, kind="cots")
add("siphon_return", pipe([(12, 615, 836), (12, 615, 842), (5, 615, 842), (5, 600, 842), (5, 600, 310), (28, 600, 310), (28, 600, 240), (28, 470, 240), (17, 470, 240)], 6, 4), "실리콘 Ø6/4",
    "사이펀 끊기 위 꼭지 -> 왼옆판 따라 내려와 뒤 칸막이 다리 (x3~23.5, z300 아래) 를 돌아 칸막이 밑으로 -> 넘침 호스 세로 토막 Y 이음 (z240, 샌 물은 넘침 호스로 섬프에; 내내 내리막이라 고임 없음)", 20, kind="cots")
# overflow_tee: 표준품 Y 이음 (넘침 호스 x9 y470 z240 에 siphon_return 가지). CAD 생략 (두 호스 끝 사이 1 mm)
add("drain_port_P", union(ycyl(20, 616, 646.2, 100, 800), ycyl(24, 647, 649, 100, 800), ycyl(12, 649, 655, 100, 800), zcyl(12, 776, 806, 100, 655)), "-",
    "표준품 닫히는 꽂음식 이음 + 역류 막이 체크 밸브 한 몸 (12-27 인증·QA·서비스: 제품 안 하나, 고객이 다른 호스를 써도 빠지지 않음; 바깥 물 30 cm 1분 1방울 이하, 이음과 같이 뒤판 바깥에서 1/4 돌려 빼서 보풀 씻음) (꽂음 밸브 내장, 길이 30, 끝까지 꽂아 딸깍해야 열림, 덜 꽂힘 색 띠), 바깥 아래 엘보. 뒤판 바깥에서 1/4 돌려 빼는 베요넷으로 이음만 교체 (보수 부품). 꽂고 빼기 50회, 보풀 물 뒤 열림·닫힘 (QA·서비스)", 28, kind="cots")
add("drain_port_T", union(ycyl(14, 630, 646.2, 45, 800), ycyl(24, 647, 649, 45, 800), ycyl(10, 649, 655, 45, 800), zcyl(10, 778, 806, 45, 655)), "-", "표준품 호스 꼭지 (물통 쪽 되돌림, P 와 모양이 달라 잘못 꽂지 못함), 바깥 아래 엘보. P 처럼 뒤판 바깥에서 1/4 돌려 잠그는 베요넷 (생산기술 12-27)", 28, kind="cots")
add("drain_loop_hose", pipe([(100, 655, 776), (100, 655, 746), (45, 655, 746), (45, 655, 778)], 8, 5), "EPDM Ø8/5",
    "바깥 짧은 고리 호스 (R25 U, y659 안 (뒤 나사 머리 y662 안), 손으로 조이는 스프링 클립). 배수 호스 모드에서 뺌", 28, kind="cots")
add("rb_grommet_T", ytube(22, 8.4, 580.0, 590.0, 45, 800), "EPDM", "뒤 칸막이 고무 테 (물통 쪽 호스)", 14, kind="cots")
add("hose_fill", pipe([(45, 630, 800), (45, 612, 800), (45, 612, 770), (45, 600, 770), (45, 600, 800), (45, 576, 800), (45, 576, 842.5), (88.5, 576, 842.5), (88.5, 570.5, 842.5)], 8, 5),
    "실리콘 Ø8/5", "T 꼭지 -> 뒤 칸막이 고무 테 -> 하우징 뒤에서 위로 -> 하우징 뒤 꼭지 (x88.5 z842.5) -> 지붕 위 물길 -> 물 구멍 (x80 y308) 옆으로 떨어짐 (12-27: 지붕과 윗판 사이 1.7 mm 라 호스는 위로 못 감). 뒤판 안쪽 U 여유 60 mm, 고무 테 안에서 미끄러짐. 펌프 앞 거름망 눈 0.5 mm, 펌프와 같이 빠져 씻음", 20, kind="cots")
# 12-27 생산기술: 펌프 호스 걸이 6개 (바닥 2, 세로 3, 사이펀 끊기 바로 밑 1). 표준품 PA66 밀어 끼움 클립 (판금 Ø6 구멍)
for _k, (_c, _t) in enumerate([
        (ytube(12, 8.4, 470, 478, 60, 139.0), box(57, 63, 470, 478, 21.2, 134.0)),
        (ytube(12, 8.4, 590, 598, 60, 140.7), box(57, 63, 590, 598, 21.2, 135.7)),
        (ztube(12, 8.4, 330, 338, 12, 615), box(10.0, 14.0, 586.0, 609.2, 330, 338)),
        (ztube(12, 8.4, 500, 508, 12, 615), box(10.0, 14.0, 586.0, 609.2, 500, 508)),
        (ztube(12, 8.4, 700, 708, 12, 615), box(10.0, 14.0, 586.0, 609.2, 700, 708)),
        (ztube(12, 8.4, 796, 804, 12, 615), box(10.0, 14.0, 586.0, 609.2, 796, 804))]):
    add(f"hose_clip_{_k + 1}", union(_c, _t), "PA66", "표준품 호스 걸이 (밀어 끼움; 1·2 는 바닥판, 3~6 은 뒤 칸막이 뒷면 Ø6 구멍: 12-27 서비스, 옆판을 떼도 안 빠짐)", 20, kind="cots")
for _k, _z in enumerate((612.0, 400.0, 200.0)):   # 12-27 QA·생산기술: 넘침 호스 클립 3개, 왼옆판에 미리 꽂아 옴 (20번 순서에서 손이 안 닿음), 위 끝은 하우징 출구에 앞뒤로 꽂음
    add(f"hose_overflow_clip_{_k + 1}", union(ztube(12, 8.4, _z, _z + 8, 9, 470), box(1.0, 3.2, 466, 474, _z, _z + 8)), "PA66", "표준품 호스 걸이 (왼옆판 Ø6 구멍, 옆판 부분조립)", 12, kind="cots")
add("hose_overflow", pipe([(30, 470, 674), (30, 470, 669), (9, 470, 648), (9, 470, 100), (9, 370, 100), (112, 370, 100), (112, 370, 84)], 8, 5),
    "실리콘 Ø8/5", "넘침 귀환 호스 (끝은 섬프 물 위. 물봉은 섬프 흡입 압력 209~362 Pa 를 못 버텨 QA·성능·구매 합의로 뺌, 열린 호스 누설 0.18~0.24 %)", 20, kind="cots")
# 12-27 물통 하우징 새 판 (물통 6e 기준; 디자인·생산기술·QA): 지붕 안 z845.5 / 바깥 847.5, 두 옆벽 위 긴 턱 z848.6 (윗판 750 N 을 옆벽이 받음, 왼쪽 x17 안쪽),
#   입구 지붕 턱 두 줄 (플로트 통 덜 돌림 막음), 끝막이 턱 (190 mm 에서 섬), 홀 센서 돌기 (앞면 x23.0), 넘침 출구, 뒤 급수 꼭지 (물통 뒤벽 구멍과 맞물림)
th = prism_xz(TH_OUT, 62, 563.5).cut(prism_xz(TH_IN, 60, 561.5))
_fl = TH_IN.buffer(16, join_style=2).difference(sbox(0, 766, 16.5, 900)).difference(Point(CX, CZ).buffer(R_DR - 1, 256)).difference(sbox(0, 848.9, 700, 900))
th = th.fuse(prism_xz(_fl, 61, 63).cut(prism_xz(TH_IN, 60, 64)))
th = th.fuse(box(17.0, 18.0, 62, 561.5, 847.5, 848.6)).fuse(box(147.5, 149.5, 62, 561.5, 847.5, 848.6))      # 옆벽 긴 턱 z848.6 (윗판 안쪽 849.2 와 0.6)
th = th.fuse(box(50.0, 58.0, 62, 70, 843.2, 845.5))            # 입구 지붕 턱 (12-27 생산기술 안: x50~58 만 남김)
th = th.fuse(box(33.0, 41.0, 62, 64, 693.0, 695.5))                                                       # 끝막이 턱 높이 2.5 (물통 바닥 홈에 걸림)
th = th.fuse(box(18.0, 23.0, 305, 323, 811.5, 831.0)).cut(box(15.0, 22.2, 307, 321, 812.3, 830.5))          # 홀 센서 돌기 (12-28 QA·전장: 홀 둘 z825.2·817.2, 5 mm 뒤 (y314 가운데); 앞면 x23.0, 살 0.8, 밖에서 센서 꽂음; 물통 옆 홈 z810 까지)
# 12-28 QA 조건부 (걸쇠 없는 안, 생산기술): 뒤 멈춤 면 두 자리 = 센서 돌기와 같은 하우징 기준 -> 멈춤 면~센서 공차 ±0.4 -> ±0.2 (한 금형 안)
#   (디자인 6f 12-28: 멈춤 두 자리는 통 뒤벽 쪽 Ø10 (x31·x134, z801, 면 y561.5) -> 하우징 뒤벽 안면 y561.5 은 평평, 그 두 자리에만 닿음)
# 짧은 PP 혀 딸깍 (약 2 N, 0 $): 바닥 x30~42, 뿌리 y520, 끝 y541, 두께 1.8, 혹 0.8 (들어갈 때 20°, 뺄 때 약 50°) 이 통 뒤 발 (x24~48, y541~555, 밑 z694) 앞 끝을 잡음.
#   바닥 구멍 밑은 막힌 컵 (전기 쪽으로 물 0, 고임 약 1 mL -> QA 확인)
th = th.cut(box(29.0, 43.0, 521.0, 544.0, 690.0, 693.01))
th = th.fuse(box(27.5, 44.5, 519.5, 545.5, 686.5, 691.0).cut(box(29.0, 43.0, 521.0, 544.0, 688.0, 691.1)))
# 01-02 09시 QA: 물통 6l 발 앞끝 y542.6 -> 혀 끝 y542.6, 혹 위 z695.4 평면 y538.0~540.0 (09:39, 물통 6n), 앞 20° 뒤 50°, 혀 두께 2.0 (생산기술 08:55; 물림 1.4, 공차 ±0.4 에서 1.0; 휨 0.9 %, 미는 힘 약 2.5 N, 빼는 힘 약 3.3 N)
th = th.fuse(box(30.0, 42.0, 520.5, 542.6, 691.0, 693.0)).fuse(prism_yz(Polygon([(531.4, 693.0), (538.0, 695.4), (540.0, 695.4), (542.0, 693.0)]), 30.0, 42.0))
# 12-28 인증·QA (넘침 귀환 시험 전제): 바닥 물길 = 왼쪽 골 (x19.5~23.5) 이 앞 (y64, z692.9) 에서 1° 로 내려가 출구 (y470, z686) 로, 뒤 (y561) 에서도 출구 쪽으로. 밑은 용골 (살 2). 앞 턱 1.5 (y62~63.5)
th = th.fuse(prism_yz(Polygon([(62.0, 691.01), (62.0, 690.8), (470.0, 684.0), (561.5, 690.8), (561.5, 691.01)]), 17.5, 25.5)).fuse(box(17.5, 34.0, 464.0, 476.0, 684.0, 691.01))
th = th.cut(prism_yz(Polygon([(64.0, 693.01), (64.0, 692.9), (470.0, 686.0), (561.0, 692.9), (561.0, 693.01)]), 19.5, 23.5)).cut(box(19.5, 32.0, 466.0, 474.0, 686.0, 693.01))
th = th.fuse(box(18.0, 53.5, 62.0, 63.5, 693.0, 694.5))                                                    # 앞 턱 1.5 (물통 바닥 z695 와 0.5)
th = th.fuse(ztube(10, 5, 674, 686, 30, 470)).cut(zcyl(5, 673, 694, 30, 470))                              # 넘침 출구 (골 바닥, 넘침 호스)
# 12-27 급수 길: 지붕과 윗판 사이가 1.7 mm 라 호스는 못 들어옴 -> 지붕 위 물길 (윗면 z848.6 = 옆벽 턱과 같은 높이, 속 6.8 x 1.9) 이 뒤에서 물 구멍 (x80 y308) 옆 Ø3.5 (x86.5) 로
# 12-28 생산기술: 사방 막힌 물길은 금형에서 못 빠짐 -> 위가 트인 홈 (x84.5~102.5, 깊이 1.3, 밑살 1.0) + 0.8 덮개 (fill_channel_cover, 초음파 접합, 공급사 공기 누설 전수). 높이 그대로 z848.6. 물 떨어지는 구멍 x85.75 (물 구멍 Ø15 가장자리 x87.5 안)
th = th.fuse(box(83.5, 103.5, 300.0, 563.5, 847.5, 847.8)).cut(box(84.5, 102.5, 302.0, 565.0, 846.5, 848.0)).cut(zcyl(3.5, 844.0, 846.6, 85.75, 308.0))
th = th.fuse(box(83.0, 104.0, 563.5, 566.0, 838.0, 847.8)).cut(box(84.5, 102.5, 302.0, 565.0, 846.5, 848.0)).cut(zcyl(3.4, 841.0, 848.0, 88.5, 564.8))   # 뒤 오름 통로 (홈이 위로 이어짐)
th = th.fuse(ytube(6, 3.4, 566.0, 570.0, 88.5, 842.5)).cut(ycyl(3.4, 564.0, 571.0, 88.5, 842.5))                  # 뒤 꼭지 z842.5 (뒤 칸막이 윗 턱 z846.8 밑)
# 12-27 QA 확정 (생산기술 안 v2_rib, 비탈 40° 는 디자인 45° 와 맞추는 중): 물 구멍 x80 y308 의 접시 마개를 누르는 지붕 고정 갈비 x78.5~81.5, 끝 z843.0, 평평 y305.5~310.5; 지붕 안 홈 x76~84 깊이 0.8
th = th.cut(box(76.0, 84.0, 62.0, 561.5, 845.4, 846.3))
th = th.fuse(cq.importers.importStep(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "step_tank", "housing_rib.step")).val())   # 12-28 디자인 6f: 갈비 1.5 앞으로, 앞 45° 뒤 40°, 위 z846.7 이 홈 (z846.3) 지붕에 묻힘 (전 판은 갈비 위 845.6 이 홈 밑에 떠 따로 놀았음)
# 12-27 QA·디자인: 넘친 물 길 (가득 센서 고장 때 물 구멍 위로 넘친 물): 하우징 바닥이 뒤로 1° 내리막 (모델 평면) -> 바닥 넘침 출구 (x30 y470) -> 넘침 호스 -> 물받이. 오른쪽 (드럼·모터 쪽) 바닥 가장자리 턱 3 mm (전기 쪽 0)
# 12-28: 오른쪽 바닥 턱 (x140~147.5, z693~696) 삭제. 그 자리는 하우징 안이 아니라 공중 (바닥 z693 은 x53.5 까지, 그 오른쪽은 드럼 쪽 호 r291.2 가 오르막이라 물이 왼쪽 출구로 내려옴)
th = th.cut(ycyl(2 * (R_DR - 3), 60, 70, CX, CZ))   # 10 kg: 앞 펠트 예압 부재 (r273) 와 2 mm
th = th.fuse(box(80.0, 81.2, 297.0, 563.5, 847.5, 848.6)).fuse(box(105.8, 107.0, 297.0, 563.5, 847.5, 848.6)).fuse(box(80.0, 107.0, 297.0, 298.2, 847.5, 848.6))   # 12-28 인증·생산기술: 덮개가 새면 둘레 턱 (z848.6, 윗판과 0.6) 안에 갇힘
th = th.fuse(box(81.2, 83.5, 562.5, 563.5, 847.5, 848.6)).fuse(box(103.5, 105.8, 562.5, 563.5, 847.5, 848.6))   # 뒤 끝: 덮개 옆 틈을 막는 짧은 턱 둘
for _y in (320.0, 500.0):
    th = th.cut(box(104.0, 105.6, _y - 6.0, _y + 6.0, 844.0, 848.0))   # 하우징 속으로 내려가는 홈 1.6 x 12 두 개 -> 바닥 골 -> 넘침 길
# 12-28 생산기술·인증 확정: 지붕 물길 둘레 (턱 두께 1.2 x75.5~76.7·x111~112.2·앞 y295.8~297, 윗면 z848.6, 뒤 끝은 덮개 양옆 틈 0.1), 하우징 속으로 가는 구멍 5 x 14 R1.5 셋 (오른 x104.8~109.8 y325·y540, 왼 뒤 x77.8~82.8 y540),
#   오름 통로 7 x 1.9 (x86.5~93.5, y562.9~564.8; 뒤 살 1.2), 급수 홈은 y556 뒤 x86.5~93.5 로 좁힘 -> mfg/check/tank/dock/housing_roof_dam.step 의 지붕 자리를 그대로 옮김
_RD = cq.importers.importStep(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mfg", "check", "tank", "dock", "housing_roof_dam.step")).val()
_RR = box(73.0, 114.0, 293.0, 571.0, 836.0, 850.0)
th = th.cut(_RR).fuse(_RD.intersect(_RR))
add("fill_channel_cover", box(83.5, 103.5, 300.0, 566.0, 847.8, 848.6), "PP (하우징과 같은 수지, 0.8 에서 HB40 이상은 인증 확인)", MOLD + " (12-28 생산기술: 급수 홈 덮개, 둘레 초음파 접합, 공급사 공기 누설 전수 검사)", 19)
th = th.cut(box(0.0, 200.0, 55.0, 70.0, 848.6, 850.0))   # 12-28 인증 55절: 앞 테 (y61~63) 윗면 z848.9 -> 848.6, 윗판 틈 0.3 -> 0.6 (다른 곳과 같게)
add("tank_housing", th.clean(), "PP V-0 (북미) / PP-T20", MOLD + " (12-27 물통 6e 판: 옆벽 살 2.0 + 바깥 골 (좌굴은 qa_inputs/tank_housing_1727.md), 지붕 처짐 계산 같은 곳)", 19)
PARTS["tank_housing"]["check_shape"] = PARTS["tank_housing"]["shape"].cut(box(29.5, 42.5, 531.5, 543.0, 693.0, 695.6))   # 12-28: 딸깍 혀 혹 (0.8, 휘는 부분) 은 빼기 검사에서 뺌 (정밀 계산: 4 mm 당김에서 혹과 발 겹침 26.7 mm³ = 의도한 걸림)
step(24, "물통 서랍 (앞에서)", (0, 1, 0), 506)
# 12-27 물통은 디자인 6e STEP 을 그대로 씀 (몸통·씻는 뚜껑·뚜껑 실·손잡이 안 판·플로트 묶음·뒤 발). 서랍 앞판·검은 띠는 D2 앞면을 넣을 때 같이.
_TD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "step_tank")
_tk = [cq.importers.importStep(os.path.join(_TD, _n + ".step")).val() for _n in   # 12-28 디자인 6f (옆 홈 z810, 뒤 멈춤 두 자리)
       ("tank_body", "tank_lid", "tank_lid_gasket", "tank_grip_liner", "tank_float_capsule", "tank_float_disc", "tank_float_gasket", "tank_float_insert", "tank_float_magnet", "tank_float_bottom", "tank_foot")]
add("tank_full_hall", box(16.2, 22.2, 307.2, 320.8, 812.5, 830.3), "-", "밀봉 홀 센서 막대 (12-28 QA·전장: 한 기판에 홀 둘 z825.2 (가득)·z817.2, 자석보다 5 mm 뒤, 하우징 왼벽 돌기 안, 자석 면까지 8.8 mm). 자석 빠짐·선 끊김 = 가득", 19, kind="cots")
add("water_tank", cq.Compound.makeCompound(_tk), "PP 옅은 먹색 반투명 (사용자 선택)", "디자인 6e (design/step_tank, 부품 11개 묶음: 몸통 가스 사출 손잡이, 씻는 뚜껑, 플로트 통 225° 걸림)", 24)

# ====================================================================== M6 도어·조작부
HX0 = 75.0   # 왼쪽 경첩 기준 축 x (MX 로 거울)
module("M6")
for h, zc in enumerate(HINGE_Z):
    add(f"hinge_reinf_{h+1}", box(*MXR(40, 110), 0.8, 3.3, zc - 40, zc + 40), SPCC + " 2.5", PROG + " + 클린치 너트 M5 x4, 앞판에 스폿용접", 22)
    add(f"hinge_reinf_spare_{h+1}", box(600.0 - MXR(40, 110)[1], 600.0 - MXR(40, 110)[0], 0.8, 3.3, zc - 40, zc + (37.5 if h == 1 else 40)), SPCC + " 2.5", PROG + " + 클린치 너트 M5 x4, 앞판에 스폿용접 (12-26 생산기술: 좌우 모두 미리 붙임, 기사 전환 때 앞판을 떼지 않고 경첩만 옮김)", 22)
    fl = union(box(*MXR(52, 98), -2.5, 0, zc - 30, zc + 30),
               ztube(14, 8.2, zc + 10, zc + 30, HX, HY), ztube(14, 8.2, zc - 30, zc - 10, HX, HY),
               box(HX - 6, HX + 6, HY, -2.5, zc + 10, zc + 30).cut(zcyl(8.2, zc, zc + 31, HX, HY)),
               box(HX - 6, HX + 6, HY, -2.5, zc - 30, zc - 10).cut(zcyl(8.2, zc - 31, zc, HX, HY)))
    add(f"hinge_frame_leaf_{h+1}", fl.clean(), SPCC + " 2.5 (아연 니켈 도금)", PROG + " (관절은 판에서 이어진 컬링 + 브리지)", 22,
        note="서버 해석 지적 반영: 관절-판 연결, 경첩 2개로 모멘트를 짝힘으로. 12-26 디자인·QA: 관절 안 끝 멈춤 105° (부품 오차로 113° 에서 문 테·팔 닿음) + 멈춤 자리 100° (볼 디텐트, 필터 빼는 자리), 끝 멈춤 시험 15 kg 걸기·1.5 m/s 1,000번. 아래 경첩에 회전 오일 댐퍼 자리 (마지막 15° 문 끝 0.3 m/s 이하, 2만 회, 오일이 빨래에 안 닿는 관절 안). 형상은 D2 앞면 (디자인 step_d2) 과 함께")
_plugs = []
for _zc in HINGE_Z:
    for (_x, _dz) in [(58, -20), (92, -20), (58, 20), (92, 20)]:
        _plugs.append(union(ycyl(8.0, -0.3, 0, _UX(_x), _zc + _dz), ycyl(5.3, 0, 0.8, _UX(_x), _zc + _dz)))
_lx0, _lx1 = 600.0 - MXR(506, 518)[1], 600.0 - MXR(506, 518)[0]
_plugs.append(union(box(_lx0 - 0.5 if _lx0 > 300 else _lx0 - 1.5, _lx1 + 1.5 if _lx0 > 300 else _lx1 + 0.5, -0.3, 0, 520.5, 539.5), box(_lx0 + 0.2, _lx1 - 0.2, 0, 0.8, 522.2, 537.8)))
add("spare_side_plugs", cq.Compound.makeCompound(_plugs), "PA66 흰색 (앞판 색)", MOLD + " 스냅 마개 8 + 걸쇠 구멍 마개 1 (걸쇠 마개 머리는 문 쪽으로 0.5 mm 만: 가스켓 r205. 12-26 QA: 앞면 단차 0.3 mm, 시험 손가락·5.6 mm 탐침이 안 들어감, 공구 없이 빠지지 않는 스냅). 기사 전환 키트에 반대쪽용 같은 마개", 22)
add("door_catch", box(*MXR(495, 560), 0.8, 22, 500, 560).cut(box(*MXR(498, 557), 3.8, 23, 503, 557)).cut(box(*MXR(504, 520), 0, 4, 520, 540)), "PA66", MOLD + " (볼 디텐트: 밖에서 25~40 N, 안에서 60 N 이하로 열림, 어린이 갇힘 70 N 기준. 문 열림 감지 1 s 안에 드럼 BLDC 제동 정지)", 22)
import math as _m
# 12-26 서비스·전장·생산기술: 드럼 회전 홀 센서 2판. 자석 2개 (180°, 무게 균형, 20 rpm 에서도 정상 판정) 를 드럼 몸통 바깥 뒤 끝에,
# 센서는 반지름 방향으로 마주 보게 오른쪽 위 모서리 (45°) 에 둠. 센서는 뒤 칸막이 구멍으로 뒤에서 꽂는 받침 (돌려 끼움) 에 들어 있어
# 뒤판만 열면 커넥터를 빼고 받침째 바꿀 수 있음 (드럼·덕트·문 홀 센서 선 안 건드림). 반지름 방향 감지라 드럼 앞뒤 공차 ±1 mm 영향 없음.
_DH_A = 45.0; _DH_YM = 555.0          # 센서 각도, 자석 가운데 y
def _rot(s, a): return s.rotate(V(CX, 0, CZ), V(CX, 1, CZ), -a)      # +y 축 둘레, a 는 +x 에서 +z 쪽 각도
def _rad(r0, r1, w, y0, y1): return box(CX + r0, CX + r1, y0, y1, CZ - w / 2, CZ + w / 2)
for _k, _a in enumerate((_DH_A, _DH_A + 180.0)):
    _hb = ytube(561.2, 556.2, 548, 562, CX, CZ).intersect(_rad(270, 290, 16, 540, 570))
    try: _hb = _hb.chamfer(1.0, None, [e for e in _hb.Edges()])   # 12-26 생산기술: 모서리 1 mm 경사 (벨트 고리 여유)
    except Exception as _e: print("자석함 경사 실패", _e)
    add(f"drum_hall_mag_holder_{_k+1}", _rot(_hb.cut(_rad(277.0, 281.6, 8.2, 551, 559)), _a), "PA66 GF30 (내열 150 °C)",
        MOLD + " 안장 (자석 오버몰드, 두 개 같은 부품. QA 12-26 최종: 극 구분 없음). 양면 고정 + 리벳 1 (드럼 공급사 장착). 12-26 생산기술: 높이 5 -> 2.5 mm (r278.1~280.6, 송풍기 하우징과 틈 2.4 -> 약 4.8 mm). 앞으로 옮기는 안은 모듈 윗면 (드럼 틈 2.0) 과 겹쳐 버림", 14)
    add(f"drum_hall_magnet_{_k+1}", _rot(box(CX + 278.1, CX + 280.1, 551, 559, CZ - 4, CZ + 4), _a), "NdFeB N35SH 8 x 8 x 2 니켈 도금 (150 °C, 반지름 방향 자화, 안장에 오버몰드)",
        f"12-26 QA·전장 필수: 드럼 회전 자석 {_k+1}/2 (180° 마주, 한 바퀴 2 펄스)", 14, kind="cots")
_crr = 293.0   # 17:4x: 센서 모서리가 받침 안 (축에서 8.5 mm < 10)
_cx, _cz = CX + _crr * math.cos(math.radians(_DH_A)), CZ + _crr * math.sin(math.radians(_DH_A))
add("drum_hall_carrier", union(ycyl(20, 548, 586, _cx, _cz).intersect(_rot(_rad(284.6, 320, 40, 540, 600), _DH_A)), ycyl(26, 586, 589, _cx + 0.35, _cz + 0.35)).cut(_rot(_rad(284.6, 294.5, 6, 550, 560), _DH_A)), "PA66 GF30 V-0",
    MOLD + " 센서 받침: 뒤 칸막이 구멍 Ø21 (축 r293) 에 뒤에서 꽂아 1/8 돌려 잠금. 드럼 쪽 면은 r284.6 에서 평평하게 자름 (자석함과 틈 4.0) (스냅 2), 플랜지 Ø26 (바깥쪽으로 0.5 치우침, 뒤 덕트와 틈 약 2.5 mm, 구멍 테 겹침 2 mm 이상) 가 칸막이 뒤. 공구 없이 교체", 14)
add("drum_hall_sensor", _rot(_rad(284.9, 292.4, 5, 550.5, 559.5), _DH_A), "-",
    "폭 5 mm 작은 기판에 올린 표준품 홀 센서 (17:4x 서비스·생산기술: 받침째 구멍 통과, 모서리가 받침 축에서 8.5 mm) (문 둘째 채널과 같은 부품, RL78 핀 42/58), 받침에 묻힘. 늘 읽는 형 3.5 mT 급 (전장). 판정은 간격 검사 (QA 12-26 최종: 1배 ±35 % 정상, 2배 ±30 % 자석 하나 빠짐 기록, 그 밖 신호 없음). 자석과 틈 4.8 mm (자석 면 r280.1 -> 센서 면 r284.9, 드럼 흔들림 ±1 포함 3.8~5.8, 전장 범위): 운전 중 드럼 회전 3 s 안 보이면 압축기 끔 + 식힘 뒤 E22/E23 (hp_main.c)", 14, kind="cots")
add("drum_hall_conn", _rot(_rad(291.0, 303.0, 10, 589, 602), _DH_A), "PA66 (2핀 + 래치)",
    "센서 꼬리선 커넥터 (받침 뒤, 뒤판만 열면 닿음). 본체 쪽 선은 드럼 홀 전용 가지 (문 홀 센서 가지와 따로, 다른 키 모양)", 28, kind="cots")
# 12-26 인증 표시 자리 (IEC 60335-2-11:2024, 기호 높이 15 mm 이상). 폴리에스터 라벨 0.2 mm, UL 969 (105 °C) 지워지지 않음
add("label_rating", box(453.0, 497.0, 1.4, 1.6, 64.0, 156.0)   # 12-28 인증 57절: 원본 (정격·일련번호·인증 마크·가연성 기호) 44 x 92 (18:3x, 아래 14 비움: 앞판 10 올릴 때 창 아래 가장자리가 안 지나감; 운전 시험 합격 뒤 창으로 붙임), 갈지 않는 바닥판 턱 (y1.6) 에 붙임, 앞판 뒤와 0.6, 앞판 창 x450~500 z50~160 으로 보임, kick_flap 뒤. 시장별 4장 (design/labels_rating)
    , "PET 라벨 0.2 (UL 969)", "정격 라벨 + 모델명 + W021 가연성 냉매 기호 20 mm (정격 옆). 인증은 문 안쪽 테두리를 원했으나 가스켓 바깥 테두리 폭이 7 mm (r204~211) 라 15 mm 기호가 안 들어감 -> 앞면 오른쪽 아래 (플린스 필터 옆) 로 둠, 인증·디자인 확인 필요", 22, kind="cots")
add("label_manual", box(325.5, 341.5, -14.2, -14.0, 831.0, 847.0), "PET 라벨 0.2 (UL 969)", "설명서 읽기 기호 ISO 7000-0790 높이 18 mm, 문을 닫은 채 보이는 앞면, E50 서비스 마개 (60,95)·(86,95) 옆", 22, kind="cots")
add("label_w021_rear", box(468, 498, 645.9, 646.2, 248, 276), "PET 라벨 0.2 (UL 969)", "W021 가연성 냉매 기호 24 mm (압축기 쪽 뒤판 안쪽, 뒤판을 열면 보임) + R290 충전량 g", 28, kind="cots")
add("door_hall", box(*MXR(522, 545), 8, 20, 590, 602), "-", "표준품 홀 센서 (문 둘째 채널, 12-26 전장·QA: 걸쇠 스위치와 하드웨어 직렬 + RL78 이 따로 읽음). 문 안쪽 자석과 짝", 22, kind="cots")
add("door_switch", box(*MXR(522, 545), 8, 20, 522, 538), "-", "표준품 도어 스위치 (마이크로 스위치 16 A)", 22, kind="cots")
def _fil(s, r):
    e = [x for x in s.Edges() if abs(x.Center().y - s.BoundingBox().ymin) < 1e-6]
    return s.fillet(r, e)
fas = union(box(226, 584, -12, 0, 766, 826).cut(box(228.2, 581.8, -9.9, 1, 768.2, 823.8)))   # QA 12-22: 벽 2.5 -> 2.1~2.2 균일 (A면 싱크 비 1.3)   # 옆벽 4 -> 2.5, 앞판 3 -> 2.5 (싱크 4.4 mm 모서리 없앰)
for x in (300, 500):
    fas = fas.fuse(ytube(6, 2.5, -9.9, 0, x, 772))   # QA 12-22: z768 -> 772, 보스가 아래벽 (z766~768.2) 과 겹쳐 앞면 뒤 두께 비 1.6 -> 분리
for (x, z) in [(250, 780), (560, 780), (250, 812), (560, 812)]:
    fas = fas.fuse(ytube(5, 2.05, -9.9, -8, x, z))
fas = fas.cut(ycyl(8, -13, -8, 300, 797))
BTN = [(380, 805), (420, 805), (460, 805), (380, 785)]
for (x, z) in BTN:
    fas = fas.cut(box(x - 7, x + 7, -13, -8, z - 5, z + 5))
fas = fas.cut(box(470, 548, -13, -8, 778, 816))
add("control_fascia", fas.clean(), "ABS (UV 안정)", MOLD + " + 인쇄", 22)
add("fire_buzzer", ycyl(12, -6.4, -1.6, 300, 797), "-", "표준품 압전 부저 Ø12 (12-26 QA: 화재 E50 전용 경보, 소리 끄기 설정과 무관, 조작 기판에 실장)", 22, kind="cots")
add("controller_pcb", box(245, 565, -8, -6.4, 776, 818), "FR4 1.6", "표시부 (LCD 드라이버·버튼·로터리 엔코더, 주 PCB 의 RL78/G23 과 UART). 전장 12-24: ESP32-S3 는 화면·Wi-Fi 전용 (안전 기능 없음), 주 PCB 의 RL78/G23 과 UART (강화 절연 옵토 2개). 건조 제어 hp_ctrl.c 는 RL78/G23 에서 실행 (아래 변 774 -> 776: 조작 패널 나사 보스 z772 와 틈 1 mm)", 22)
import math as _m
_t = _m.tan(_m.radians(0.6))
_kout = cq.Solid.makeCone(21 - 18 * _t, 21, 18, cq.Vector(300, -30, 797), cq.Vector(0, 1, 0))
_kin = cq.Solid.makeCone(18.8, 18.8 + 16.1 * _t, 16.1, cq.Vector(300, -27.9, 797), cq.Vector(0, 1, 0))
add("knob", union(_fil(_kout, 1.5).cut(_kin), ytube(9.7, 6.1, -27.9, -13.2, 300, 797)), "ABS + 비전도 금속풍 도장 (12-27 디자인·QA R18: 크롬 도금 폐기, 떠 있는 금속 금지)", MOLD + " (윗판·치마 벽 2.1~2.2 균일, 바깥 모서리 R1.5, 치마 안팎 구배 0.6° (QA 12-22: 구배 0 이면 취출 자국이 크롬에 보임), 허브 관 벽 1.8: QA 12-22 크롬 A면 싱크 비 1.3 이하, 축 구멍 Ø6.1 D컷)", 22)
for i, (x, z) in enumerate(BTN):
    add(f"button_cap_{i+1}", box(x - 6.5, x + 6.5, -13, -8, z - 4.5, z + 4.5).cut(box(x - 5, x + 5, -11.5, -7.9, z - 3, z + 3)), "PC", MOLD + " (속 빈 캡, 벽 1.5)", 22)
add("display_lens", box(470, 548, -12.5, -9, 778, 816), "PMMA", MOLD + " (하드코팅)", 22)

step(26, "문 묶음 (바깥 커버·안쪽 볼·가스켓·경첩 날개). 12-22 구매: 공급사 완성품 납품 (금형 우리 소유, 문 외판 색 ΔE 1.0 이하 공급사 책임), 라인은 앞에서 걸고 경첩 핀만", (0, 1, 0), 150, bench=True)
do = union(ycyl(420, -30, -27.2, CX, DOOR_Z), ytube(420, 414.4, -27.2, -8, CX, DOOR_Z))   # QA 12-22 A면 비 1.3: 판·테두리 벽 3.0 -> 2.8 균일 (1.42 는 45° 방향 복셀 계단 효과가 섞인 값, 실제 3.0/2.8 = 1.07)
for zc in HINGE_Z:
    do = do.cut(box(*MXR(98, 132), -24.5, -21, zc - 10.5, zc + 10.5))
    for x in (130, 150):
        do = do.fuse(ytube(8.0, 3.3, -27.2, -24, MX(x), zc))
for k in range(8):
    a = math.radians(45 * k)
    do = do.fuse(ytube(7.5, 2.9, -27.2, -8, CX + 183 * math.cos(a), DOOR_Z + 183 * math.sin(a)))   # 속 빈 보스 (7.6 mm 기공 -> 벽 2.3, M3.5 파일럿 2.9)
do = do.fuse(box(*MXR(508.5, 512), -10, 12, 526, 534))      # 래치 훅 (8 -> 3.5 mm, 기공 방지; 굽힘은 해석 대상)
add("door_outer", do.clean(), "ABS + 도장 (래치 훅 일체)", MOLD, 26)
add("door_magnet", ycyl(8, -6, -3, 66.5, 596), "페라이트 (오버몰드)", "문 쪽 자석 Ø8 x 3 (홀 센서 door_hall 짝, 문 외판 안쪽 보스에 압입)", 26, kind="cots")
bowl = union(ytube(350, 346, -8, 36, CX, DOOR_Z), ycyl(350, 33, 36, CX, DOOR_Z), ytube(414, 346, -8, -5, CX, DOOR_Z))
add("door_inner_bowl", bowl.clean(), "PC 투명", MOLD, 26, sub=1, note="QA 12-23 북미 UL 2158 화재 봉쇄: PC 는 약 145 °C 에서 물러 문이 열릴 수 있음 -> 북미 변형은 강화유리 안쪽 문 (같은 바깥 치수, 원가 구매 확인), 화재 시험으로 확정")
add("door_gasket", ytube(410, 384, -4, 0, CX, DOOR_Z), "실리콘", "압출 속 빈 벌브 링 (자유 6, 공칭 압축 2.5 mm: 서버 휨 문 볼 플랜지 0.69 mm 흡수)", 26, sub=1)
for h, zc in enumerate(HINGE_Z):
    dl = union(ztube(14, 8.2, zc - 9.5, zc + 9.5, HX, HY),
               box(HX - 6, HX + 6, -24, HY, zc - 9.5, zc + 9.5).cut(zcyl(8.2, zc - 10, zc + 10, HX, HY)),
               box(*MXR(HX0 - 6, 160), -24, -21.5, zc - 9.5, zc + 9.5))
    add(f"hinge_door_leaf_{h+1}", dl.clean(), SPCC + " 2.5 (아연 니켈 도금)", PROG, 26)
step(27, "경첩 핀 (위에서) + E링", (0, 0, -1), 70)
for h, zc in enumerate(HINGE_Z):
    add(f"hinge_pin_{h+1}", union(zcyl(8, zc - 32, zc + 30, HX, HY), zcyl(12, zc + 30, zc + 33, HX, HY)), "STS304", "헤딩 핀 Ø8 + E링 홈", 27, kind="cots")

# ====================================================================== M7 전장·센서
module("M7")
step(11.5, "전기함 묶음 (주 PCB·EMI 필터, 작업대 후 위에서)", (0, 0, -1), 300, bench=True)
x0, x1, y0, y1, z0, z1 = EBOX
_EDX = EBOX_DX   # 12-26 전장·생산기술: 전기함 폭 -3.5 (왼쪽 벽 x20 그대로, 오른쪽 벽 x132.5), 안 부품은 왼쪽으로 1.75
_ex = lambda sh: sh.translate(cq.Vector(_EDX, 0, 0))
add("ebox", hollow_box(x0, x1, y0, y1, z0, z1, 1.0, open_faces=("z1",)).cut(box(24, 28, 42, 62, z0 - 1, z0 + 2)).cut(box(124, 128, 42, 62, z0 - 1, z0 + 2)).cut(ycyl(14, y0 - 1, y0 + 2, 60, 95)).cut(ycyl(8, y0 - 1, y0 + 2, 86, 95)).cut(ycyl(10, y0 - 1, y0 + 2, 86, 95)).cut(ycyl(20, y0 - 1, y0 + 2, 114, 128)).cut(ycyl(20, y0 - 1, y0 + 2, 36, 128)).cut(_ex(union(*[box(28, 128, y0 - 1, y0 + 2, 46 + 5.5 * k, 50 + 5.5 * k) for k in range(5)]))).cut(ycyl(16, y1 - 2, y1 + 1, 40, 60)).fuse(union(*[box(x - 7, x + 7, (15 if y < 100 else 290), (40 if y < 100 else 307), 21.2, 22.2) for (x, y) in EBOX_SCR])),   # 12-26: 모듈 아래 발 (x133~136, y262~278) 자리 따냄
    SECC + " 1.0", LASER + " + 모서리 스폿용접 (전선 구멍 부싱)", 11.5)
# 12-26 전장·생산기술 34번·QA: 전기함은 뚜껑을 닫은 채 밖에서 꽂음. 앞벽 위 Ø20 두 곳 (고압 x114 / 저압 x36, z128) + 뒤 전원 Ø16 (x40, z60) 은 그대로.
#   옛 구멍 (뚜껑 조작부 Ø14 (30,50), 앞벽 아래 Ø12 (100, z37.5)) 막음. 구멍은 앞 (y-) 을 봄: 모듈은 오른쪽 (x133~) 과 뒤 (y290~) 라 QA (나) 맞음
for _gx, _gn in ((114, "hv"), (36, "lv")):
    add(f"ebox_grommet_{_gn}", union(ytube(20, 11, 40, 41, _gx, 128), ytube(27, 11, 36.5, 40, _gx, 128), ytube(24, 11, 41, 43, _gx, 128)), "EPDM 60 쇼어 A (UL 94 HB 이상, 불꽃 시험 대상)",
        "표준품 막힌 그로밋 + 칼집 (전선 지름에 맞춰 뚫음, 구멍 둘레 밀봉 IPX4). 바깥 쪽 혀에 케이블 타이로 묶어 당김 100 N 이 안쪽 커넥터에 안 감 (QA 12-26). 밖 전선은 구멍보다 아래로 처졌다 올라오는 물빼기 고리", 11.5, kind="cots")
add("ebox_strain_clamp", union(box(26, 46, 41, 44, 112, 116), box(104, 124, 41, 44, 112, 116)), "PA66 V-0", "안쪽 전선 고정 (그로밋 아래 12 mm, 걸쇠 커넥터 앞). 앞벽 안면에 반쯤 박는 클립 2개", 11.5, kind="cots")
add("ebox_hood", _ex(box(26, 130, 31, 40, 43, 77).cut(box(27, 129, 32, 40.5, 42, 76))), "PP V-0", MOLD + ". 12-26 인증·QA IPX4: 방열판 출구 루버 앞 아래로 열린 갓 (위·앞 물 튐이 루버로 바로 못 들어감). 바람 3 CFM 이상 유지 (전장 확인)", 11.5)
add("ebox_drip_lip", _ex(box(24, 128, 41, 43.5, 40, 41.5)), "SECC 1.0", "전기함 안 루버 아래 물받이 턱 (17:4x 서비스: 기판 앞을 덮던 2 mm 를 줄여 y43.5 까지, 기판 y44 와 0.5 틈 -> 기판이 위로 바로 빠짐. 기판 앞 가장자리 앞, 들어온 물을 옆 벽으로 -> 바닥 물 빠짐 긴 구멍 20 x 4 x2 (x24~28·124~128, y42~62, 꺾은 혀는 판금 공정, 모델은 구멍만))", 11.5)
add("serial_port", box(53, 67, 33, 40, 89, 101), "-", "표준품 매립형 4핀 시리얼 단자 (12-26 생산기술·전장 serial_port.md): 절연된 안전 저압 쪽, 버스와 강화 절연. 완성품 시험·예열 금지 풀기·E50 기록 읽기", 11.5, kind="cots")
add("serial_sleeve", union(ytube(24, 21, 6.5, 33, 60, 95), ytube(16, 13, 6.5, 33, 86, 95))   # 12-28: 앞 끝 6 -> 6.5 (마개 나사 M4x4 끝과 0.5)
    , "PP V-0", MOLD + ". 앞판 구멍 Ø20·Ø12 에서 단자·버튼까지 안쪽 막이 (시험 손가락 12 mm 가 다른 회로·날카로운 모서리에 안 닿음). 아래로 2° 기울여 물 빠짐 (모델은 수평)", 11.5)
# 12-26 QA·인증: E50 해제 버튼 = 자석 누름식 홀 버튼 (접점 없음, R290 바닥 자리). 마개를 닫은 채로는 바깥 자석이 못 읽히는 깊이
#   센서면 y40.5 (마개 바깥면 y−1.6 에서 42 mm): Ø10x5 N52 원판을 마개 위에 대도 약 0.9 mT, 쉬는 자리 버튼 자석 (Ø3x2) 약 5.6 mT, 누르면 (5 mm) 약 88 mT.
#   홀 스위치 문턱 Bop 20 mT 급 (Brp > 8 mT) -> 쉬는 자리와 바깥 자석은 모두 문턱의 1/3 아래. 자석은 플런저에 오버몰드, 플런저 턱이 안내통 입술에 걸려 안 빠짐
add("e50_plunger", union(ycyl(10, 22, 34, 86, 95), ycyl(12.4, 34, 35, 86, 95)), "PA66 V-0 + NdFeB Ø3x2 오버몰드 (y32~34)", MOLD + ". 누름 5 mm, 손가락은 서비스 마개를 연 뒤 소매 (Ø13) 안으로", 11.5)
add("e50_guide", union(ytube(13, 10.4, 33, 34, 86, 95), ytube(13, 12.8, 34, 40, 86, 95)), "PA66 V-0", MOLD + ". 소매 뒤 안내통, 앞 입술 Ø10.4 가 플런저 턱 (Ø12.4) 을 잡음", 11.5)
add("e50_spring", ytube(9, 7.6, 35.2, 40.3, 86, 95), "SUS304 0.7 선", "되돌림 스프링 2~3 N (바깥 자석 힘 mN 급보다 1000 배)", 11.5, kind="cots")
add("e50_hall_cup", union(ycyl(9.8, 40.3, 44, 86, 95), ycyl(14, 41.2, 42.2, 86, 95)), "PA66 V-0 + 홀 스위치 (Bop 20 mT 급, SOT-23) 수지 봉지", "전기함 앞벽 Ø10 구멍에 안에서 끼움 (턱 Ø14, O링 밀봉 IPX4). 센서면 y40.5. 3선 주 기판 저압 쪽", 11.5, kind="cots")
add("service_cap", union(box(46, 100, -1.6, 0, 83, 107), ycyl(19.6, 0, 4, 60, 95), ycyl(11.6, 0, 4, 86, 95)).cut(ycyl(4.5, -2, 1, 73, 95)), "PC/ABS 흰색", MOLD + " + EPDM 패킹. T20 나사 1개로 고정 (22.11 고정력 시험 대상), 앞판과 단차 0.3 mm 이하 (D2 에서는 아래 여닫이 판 뒤)", 22)
step(11.6, "전기함 덮개", (0, 0, -1), 100)
add("ebox_lid", union(box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, z1, z1 + 1), box(x0 - 1, x0, y0 - 1, y1 + 1, 130, z1 + 1), box(x1, x1 + 1, y0 - 1, y1 + 1, 130, z1 + 1)).cut(zcyl(4, z1 - 1, z1 + 2, 92, 218)).cut(zcyl(4, z1 - 1, z1 + 2, 116, 218)).cut(zcyl(4, z1 - 1, z1 + 2, 104, 242)).cut(box(100, 108, 224, 232, z1 - 1, z1 + 2)),
    SECC + " 1.0", LASER + ". 12-26 전장·QA: 버스 측정 구멍 Ø4 x2 (손가락 안 닿음, 덮개 위에서 프로브) + 표시등 창 8x12 (LED 2개). 바깥에 경고 문구 '고전압: 표시등이 꺼진 뒤 측정 단자로 60 V 아래 확인' (라벨). 뒤판만 열어서는 밀봉 모듈 뒤라 안 보임 -> 윗판을 열고 위에서 (QA 확인 요청)", 11.6)
add("bus_test_points", (union(ztube(7, 4.2, 32.8, 50, 92, 218), ztube(7, 4.2, 32.8, 50, 116, 218), ztube(7, 4.2, 32.8, 50, 104, 242), box(101, 107, 225, 231, 32.8, 36))), "PA66 GF V-0",
    "표준품 덮개형 측정 소켓 2개 (Ø2 프로브, 손가락 탐침 막음) + LED 2개 받침 (전장 discharge.md, 기판 x84~124·y212~224, BUS+ (92,218), BUS− (116,218), 중간 (104,242), 위쪽 Ø12 비움 (전장 12-26), 방전 칩은 방열판에서 떨어뜨림, 배치 때 확정)", 11.5, kind="cots")
add("pcb_standoffs", cq.Compound.makeCompound([zcyl(6, 22.2, 31.2, x, y) for (x, y) in PCB_SO]),
    "PA66 V-0 x5 + 황동 x1", "표준품 M3 육각 스탠드오프 9 mm x6. 12-26 인증·QA·전장: 접지 1개 (30.25, 52) 만 황동, 나머지 5개 PA66 V-0 (나사 둘레 8 mm 안에는 다른 전위 구리 없음, 기판 도면 주석). 나사도 같은 재질 짝", 11.5, kind="cots")
# 전장·QA 12-24: 폭 100 (x) x 길이 60 (y, 공기 흐름) x 핀 25, 핀 24장 1.0 t / 틈 3.1 (보풀 3 mm 이상), 720 cm2, 3 CFM 0.68 K/W, dp 1.7 Pa
IPM_TOP = 32.8 + 12.0   # 12-26 전장: 방열판 밑면 = IPM 윗면 (기판 윗면 + 12 mm, SDIP2B-26L 몸통 3.5 + 다리 받침 높이 잠정, 데이터시트 도면으로 확정, 차이는 방열 패드 0.5~1 mm)
hs = box(28, 128, 70, 130, IPM_TOP, IPM_TOP + 3)
for _k in range(24):
    _x = 28.4 + _k * (99.2 / 23.0) - 0.5
    hs = hs.fuse(box(_x, _x + 1.0, 70, 130, IPM_TOP + 3, IPM_TOP + 28))
add("ipm_heatsink", _ex(hs), "AL6063", "압출 핀 방열판 100x60x28 (핀 24장 1.0 t, 틈 3.1 mm 이상: 보풀). IPM 윗면을 방열 그리스로 붙이고 IPM 핀은 PCB 에 납땜, 방열판은 PCB 에 M3 스탠드오프 2개 (작업대 PCB 묶음). QA 12-24 재해석: 열 부하 41 W (98 V / 750 W), 방열판 통과 3 CFM 에서 0.68 K/W (목표 0.74), IPM 케이스 캐비닛 45 °C 에서 약 86 °C (QA 12-24: 바닥 열 퍼짐 0.15~0.19 K/W 포함, 스카이빙 24 x 1.0 은 0.72 K/W). 압출 대안은 22 x 1.3 + 4 CFM 또는 20 x 1.5 + 5 CFM 일 때만 허용. 시제품: 팬 곡선 동작점, 팬 고장, 보풀·먼지 노출, 35 °C 열전대 시험", 11.5, kind="cots")
# 40 mm 팬 (축 y) -> 40x40 에서 100x25 로 넓어지는 짧은 덕트 -> 방열판 입구 (y130), 출구 y70 -> 전기함 앞벽 루버
_dz = IPM_TOP - 60.0
fd = union(box(26, 130, 130, 152, 58 + _dz, 90 + _dz).cut(box(28, 128, 129, 153, 60 + _dz, 88 + _dz)))
# 12-28 19:5x 서비스·전장 (주 기판 8단계 여유): 방열팬·덕트를 전기함 덮개 ebox_lid 에 고무 받침으로 달아 덮개와 한 묶음으로 위로 뗌 (CAD: 120 mm 들어도 닿는 것 0)
#   덕트 입술이 방열판 끝 (y130) 의 위와 양옆을 3 mm 덮음 (y127~130), 위는 난연 폼 띠 0.5 로 눌림 (틈 0.5 이하; 주 기판 바꿀 때 새것). 전선 약 150 mm 는 덮개 안쪽에 클립 2개 (버스 측정 구멍 x92~116 y218~242 쪽으로 안 처지게),
#   덮개를 조금 들면 팬 커넥터가 바로 보이게 덮개 앞쪽 (y39~60) 에 둠, 덮개는 전기함 왼 벽에 세워 걸칠 턱 (서비스)
fd = fd.fuse(union(box(24.2, 128.2, 127.0, 130.0, 73.3, 74.8), box(24.2, 25.6, 127.0, 130.0, 44.8, 74.8), box(126.8, 128.2, 127.0, 130.0, 44.8, 74.8)).translate(cq.Vector(-_EDX, 0, 0)))   # (좌표는 내보낸 자리)
add("ipm_fan_duct", _ex(fd), "PP V-0 (12-26 전장)", MOLD + " (팬 40x40 -> 방열판 입구 100x25 확산 덕트, 모델은 직선 상자; 12-28 입술 3 mm, 덮개에 고무 받침으로 달림)", 11.5)
add("ipm_duct_foam", box(26.1, 126.3, 127.0, 130.0, 72.8, 73.3), "난연 폼 띠 (UL 94 HF-1) 0.5, 한쪽 떼는 테이프", "-", 11.5, kind="cots", note="12-28: 덕트 입술과 방열판 위 사이, 주 기판 교체 때 바꾸는 부품")
add("ipm_fan", _ex(box(58, 98, 152, 162, 54 + _dz, 94 + _dz).cut(ycyl(36, 151, 163, 78, 74 + _dz)).fuse(ycyl(14, 152, 162, 78, 74 + _dz))), "-", "표준품 DC 24 V 40x40x10 볼 베어링 PWM 속도 조절 팬 (4선), 50 °C L10 40,000 h. 방열판 통과 3 CFM 이상 (덕트·방열판 압력 손실 포함 동작점 확인). 속도 규칙 (칩 12-24, QA 값 역산 추정): 입력 198 V 이상이고 IPM 케이스 75 °C 미만이면 감속 (1.5 CFM 아래로는 안 내림, 약 0.6 W), 75 °C 이상이거나 198 V 미만이면 전속 3 CFM. 0.6 W 에서 1.5 CFM 이상 통과는 공급사 팬 곡선으로 확인. 원가 절감 후보 (12-24 기록만): 압출 22 x 1.3 + 40x20 팬 4 CFM, 대당 약 -0.45 $, 팬 1.5 W 이하·QA 소음·수명 인정 조건. 흡입은 전기함 덮개 통풍구 (캐비닛 앞 왼쪽 위 공기, 린트 필터·문 쪽 아님)", 11.5, kind="cots")
add("main_pcb", _ex(box(25.75, 130.25, 44, 286, 31.2, 32.8)), "FR4 1.6", "주 제어 (전장 12-24: RL78/G23 은 건조 제어·안전 (hp_ctrl.c), RX26T 는 압축기·송풍기·드럼 모터 3개 구동, 모터 DC 버스 380 V (전장 12-26: 385 V 는 리플 포함 약 402 V 라 400 V 경계를 넘어 낮춤). 연면·공간 거리는 500 V 급으로 설계 (QA 필수): 기판 가장자리와 전기함 금속 벽 사이 공기 틈 3.0 mm (앞뒤좌우), 버스 구리는 기판 가장자리에서 5 mm 이상, 금속 받침 나사 (PCB_SO) 둘레 5.5 mm 금지 구역 (IEC 60335-1 표 17, 오염도 2, IIIa, 500 V 기본 절연 5.0 mm + 여유). 전장이 3 mm 공기 틈을 모자라다고 보면 벽에 PC 절연 필름 0.4 mm. 하드웨어 차단 (12-26 전장 안전 회로 2판, electronics/safety/safety_circuit.md): 두 갈래. 문·시작 래치·화재 비교기는 모터 셋 (압축기·송풍기·드럼) 의 구동 15 V 를 끊고, 26 bar 고압 스위치는 압축기 IPM 15 V 만 끊음 (E35 뒤 식힘 송풍 유지). 고압 스위치 상태는 문 줄과 따로 읽음. 시작 전 자체 점검 (15 V 차단 확인 E44, 화재 비교기 자가 시험 E45, 운전 중 15 V 상실 E46, hp_safety.c). 예비: PTC 히터 밀폐 릴레이 2개 자리·6.3 mm 단자 2개 (6~8 cm²), 버스 콘덴서 능동 방전·버스 전압 표시등·측정 단자 (치수 전장 확정 대기). 소프트웨어 무관, IEC 60335-1 부속서 R 대응. 전 세계 공통: 입력 100~240 V 50/60 Hz, PFC + DC 버스 → 드럼 BLDC 드라이버·24 V 보조 전원 (펌프·보조 팬·센서). 북미 115 V 변형 (12-23 구매 권장 출시안 115 V 60 Hz + 220 V 60 Hz): 압축기와 드럼 모터 기동을 3 s 어긋나게 (115 V 압축기 기동 전류 약 25~30 A 가정과 드럼 기동이 겹치지 않게, 15 A 회로), 접지 누설 0.5 mA 이하 (UL 코드 연결 기기 기준, GFCI 콘센트 오동작 방지) 가 되도록 EMI Y 커패시터 합계 제한, 운전 약 650 W 6 A. 화재 규칙 (QA 12-23, 전 세계 공통): 드럼 출구 온도 90 °C 초과 시 송풍기·드럼·압축기·보조 팬 전부 정지하고 재기동 잠금 (서비스 리셋). 98 V (115 V 의 85 %) 에서 기동 보증. 조작 잠금 (어린이) 기능. 제어 규칙 (성능 12-22): 소프트웨어 고압 제한 24 bar (응축 약 67 °C) 넘으면 압축기 정지, 압력 내려가면 3분 뒤 자동 재기동 (26 bar 수동 복귀 스위치는 마지막 안전장치), 정격 실내 5~35 °C. 압축기 인버터 (IPM 600 V 15 A, 센서리스 FOC, 방열판 전체 열 (IPM·정류·PFC) 98 V 입력에서 최대 약 41 W 를 핀 방열판 + 40 mm 팬으로 강제 공랭 (전기함 오른쪽 벽 루버로 배출)) 로 압축기 릴레이 삭제 (R290 점화원 접점 하나 줄어듦). 기동은 소프트 스타트라 기동 전류 문제 없음. 드럼 역회전 릴레이 삭제 (BLDC 가 전자식으로 역회전))", 11.5)
add("pcb_components", _ex(union(box(45, 85, 88, 112, 32.8, IPM_TOP),                 # 압축기 IPM (윗면이 방열판에 닿음), 송풍·드럼 IPM 2개도 방열판 밑 (낮은 부품)
                            box(33, 77, 172, 216, 32.8, 66), box(84, 124, 172, 214, 32.8, 80),   # PFC 인덕터 약 42x42, 버스 콘덴서 Ø35 x2
                            box(33, 73, 224, 252, 32.8, 58), box(84, 124, 222, 254, 32.8, 50),   # 보조 전원 변압기, 커넥터·절연 띠
                            box(38, 118, 256, 284, 32.8, 62))).cut(union(*[zcyl(12, 30, 100, _x - _EDX, _y) for (_x, _y) in ((92, 218), (116, 218), (104, 242))] + [box(99 - _EDX, 109 - _EDX, 223, 233, 30, 100)])),                                 # 기판 위 EMI 필터 (초크·X/Y 콘덴서, 12-26 전장·구매: 별도 모듈 3.1 $ -> 기판, −1.0~1.5 $)
    "-", "IPM·PFC·전해 콘덴서·EMI (부피 표현, 압축기 릴레이 없음, IPM 방열은 ipm_heatsink). 12-26 전장: 기판 108 x 242 = 261 cm² (필요 약 180~210 + EMI 30~40)", 11.5, kind="cots")
# 12-26: EMI 필터 별도 모듈 삭제 -> 주 기판 위 (pcb_components)
step(21, "전선 다발·전원선 (유연 부품, 경로 검사 제외)", (0, 0, 0), 0)
add("harness_ui", pipe([(36, 36, 128), (36, 26, 128), (36, 26, 108), (14, 26, 108), (14, 26, 684), (156, 26, 684), (156, 26, 838), (250, 26, 838), (250, 26, 800), (250, -6, 800)], 10),
    "-", "조작부 하네스 (8선 + 도어 스위치 2선). 12-26: 전기함 앞벽 저압 그로밋 (36, z128) 에서 나와 z108 까지 처졌다 (물빼기 고리) 왼쪽 벽으로", 21, kind="cots")
add("harness_drive", pipe([(114, 36, 128), (114, 26, 128), (114, 26, 108), (128, 26, 108), (128, 22.5, 108), (128, 22.5, 32), (591.5, 22.5, 32), (591.5, 22.5, 84), (591.5, 600, 84)], 8),
    "-", "구동 하네스 (압축기·드럼 모터·팬·보조 팬·센서; 12-26: 전기함 앞벽 고압 그로밋 (114, z128) 에서 물빼기 고리 z108, x131~148 틈으로 내려감. 고압·저압 나눔과 경로는 harness/route.py 다음 판)", 21, kind="cots")
# 19:2x 서비스: 라벨 턱 (y2.8, x445~) 과 위로 뺄 때 0.3 걸림 -> x444.5~458 만 앞 끝 y2.5 -> 2.9
add("harness_drive_cover", union(box(133.5, 458, 2.5, 29.5, 37.0, 38.5).cut(box(444.5, 459, 2.0, 2.9, 36.0, 39.0)), box(146.5, 458, 28.0, 29.5, 26.0, 37.0), box(133.5, 444.5, 2.5, 4.0, 32.0, 37.0), box(444.5, 458, 2.9, 4.0, 32.0, 37.0), *[box(_x - 1.0, _x + 1.0, 26.5, 28.1, 27.0, 37.0) for _x in (200.0, 300.0, 400.0)]), "PP V-0 1.5",   # 12-28 생산기술: 뒤판 안 세로 턱 1.5 x3 (묶음 y22.5 가 뒤로 붙어도 모듈 수지 y30 까지 3 mm 이상)   # 12-27 20:3x QA 확정 방향: 높은 옆벽 2장 (z180·z140) 빼고 낮은 판만, 가림은 모듈 앞 벽 y3 (생산기술 hvcover 안)
    MOLD + " (12-27 인증·QA: 고압 묶음이 필터 구멍 (x159~441, z43~) 바로 밑을 지남 -> 위 덮개 + 뒤 벽, 앞판이 앞을 막음. 왼쪽 올라가는 토막 (x142, z28~108) 은 옆벽 x146.5~148.5 로 필터 구멍과 나눔 (앞은 앞판 막힌 면) (인증 23절: 가는 손가락). 바닥판에 ST2.9 나사 2개 (공구로만 뗌; 12-27 전장·QA: 묶음 x142~588 z28, 카세트 밑면 z45 까지 13 mm). 위면은 앞으로 3° 내리막 (모델은 평면), 앞 끝 물 떨어짐 턱 y2.5~4 가 물을 앞판 안쪽 면으로 (묶음 앞면 y20 에서 16 mm 앞), 바닥판 앞 물 빠짐 구멍으로. 나사 ST2.9 x2 는 덮개 위판 밑에서 위로 모듈 앞 끝 지붕 보스에 (모듈과 같이 들림))", 21)
for _k, _x in enumerate((490.0, 570.0)):
    add(f"harness_drive_clip_{_k + 1}", xtube(10.4, 8.4, _x - 4, _x + 4, 22.5, 32), "PA66", "표준품 묶음 클립 (바닥판 Ø6 구멍, 12-27 전장: 센서 주머니와 27 mm 지킴)", 21, kind="cots")
add("cord_drip_hood", union(box(22, 58, 647.0, 666, 70, 72.5), box(22, 24, 647.0, 666, 56, 72.5), box(56, 58, 647.0, 666, 56, 72.5)), "PP V-0",
    MOLD + " (12-27 인증·QA: 배수 이음 아래 전원선 출구 물막이. 뒤판 바깥 클립 2개, 앞끝이 아래로 꺾여 물이 전원선 앞에 떨어짐)", 28)
add("power_cord", pipe([(40, 290, 60), (40, 598, 60), (40, 598, 44), (40, 624, 44), (40, 624, 60), (40, 659, 60)], 8), "-", "전원선 지역별 코드 세트 (EU·KR CEE 7/7, UK BS 1363, US·CA NEMA 5-15 3x16 AWG SJT, JP 2핀 + 접지선, AU AS/NZS 3112, CN GB 1002; 기기 쪽 스트레인 릴리프·뒤판 구멍 공통) 1.8 m", 21, kind="cots")
add("ntc_air_out", xcyl(6, LINT[1], LINT[1] + 12, 75, 320), "-", "표준품 NTC 10k (드럼 출구 공기)", 21, kind="cots")
add("ntc_fire", xcyl(6, LINT[1], LINT[1] + 12, 75, 336), "-", "표준품 NTC 10k 화재 전용, 최고 사용 125 °C 이상 (전장 12-24·12-26: 제어용과 분리. 펌웨어 90 °C 잠금, 하드웨어 비교기 공칭 96 °C (최악 92.5~99.7, 91 °C 복귀) 로 모터 셋 구동 15 V 를 직접 끊고 시작 래치도 지움, MCU 와 무관. RL78 이 이 NTC 와 비교기 출력을 따로 읽음 (E50 대비책))", 21, kind="cots")
# 12-27 QA 필수·인증·서비스·전장 fw_patch23: 117 °C 한 번만 끊기는 온도 퓨즈 (Tf 117, Th 92) 를 문·화재 차단 줄 (시작 래치 송풍 P-FET 3 포함) 에 직렬. 자리는 화재 NTC 와 같은 드럼 출구 (린트 하우징 오른쪽 벽),
#   응축기 (모듈 z70~220, 약 70 °C) 에서 120 mm 넘게 위. 정상 최고 62~67 °C (성능 어림, 43 °C 방·필터 막힘), 고압 스위치 순간 약 70 °C -> Th 92 까지 22 K 이상. 화재 NTC 와 한 벌 (서비스: 교체 17.2분)
#   드럼 출구 NTC 두 개와 퓨즈는 드럼 모터·벨트 (y358~480) 에서 280 mm 넘게 앞, 가장 가까운 열원은 앞 롤러 2 (약 20 mm, 마찰열 작음, 시제품에서 롤러 표면 온도 기록)
add("thermal_fuse", xcyl(5, LINT[1], LINT[1] + 14, 75, 347), "-", "표준품 온도 퓨즈 축형 Tf 117 °C, Th 92 °C, 250 V 10 A 급, 한 번만 (자동 복귀 없음). 끊기면 E50 (c05), 교체 품번은 화재 NTC 와 한 묶음 (fire_sense_kit)", 21, kind="cots")
add("fire_sense_conn", box(522, 536, 28, 40, 351, 363), "-", "4핀 커넥터 (전장 순서: 1 퓨즈 입력, 2 NTC 접지, 3 퓨즈 출력, 4 NTC 신호), 공기 길 밖 (12-27 생산기술·서비스·QA·인증: 앞 칸막이 앞쪽, 앞판만 떼면 꽂고 잴 수 있음 3.8분). 핀 순서 양 끝 = 퓨즈 (1, 4), 가운데 = NTC (2, 3) 로 인증 요구대로 바꿈 (전장 확인 필요). 퓨즈 두 선은 따로 200 °C 슬리브. 다른 커넥터와 다른 극성 홈·색 (생산기술 위탁 조립 조건). 퓨즈·NTC 는 2선씩 이 커넥터로 모임", 21, kind="cots")
add("bulkhead_grommet_fs", union(ytube(26, 6, 57.8, 59.8, 540, 380), ytube(20, 6, 59.8, 61.0, 540, 380), ytube(26, 6, 61.0, 62.5, 540, 380)), "V-0 실리콘 (125 °C 이상)", "표준품 막 찢음형 그로밋 (전선에 미리 끼워 납품). 앞 칸막이 구멍 Ø20 (버 제거, (540, 380): 앞 펠트 실 바깥 r287, 공기 길 밖 캐비닛 쪽으로 나감): 4핀을 먼저, 그다음 필터 홀 3핀·드럼 출구 NTC·수분 전극 2핀을 통과시킨 뒤 눌러 끼움. 가닥마다 따로 무는 막 (틈 1 mm 이하), -500/+300 Pa 에서 이 구멍 몫 누설 0.1 % 이하 (QA). R290 누설 모의에 이 구멍 넣을 것", 21, kind="cots")
add("ntc_grommet", ytube(12, 6, 640, 643, 420, 420), "EPDM", "표준품 그로밋 (NTC 고정, 덕트 열팽창 흡수)", 21, kind="cots")
add("ntc_air_in", ycyl(6, 629, 643, 420, 420), "-", "표준품 NTC 10k (드럼 입구 공기)", 21, kind="cots")
add("ntc_amb_pocket", box(504.0, 556.0, 5.0, 22.0, 62.0, 94.0).cut(box(505.5, 554.5, 4.0, 20.5, 63.5, 92.5)).cut(ycyl(6.4, 20, 23, 530, 78)),
    "PP V-0 (가장 얇은 살 1.5)", MOLD + " (12-27 인증·QA·성능·디자인: 실내 NTC 주머니. 앞 (강판 구멍 48x28 x506~554 z64~92, 전장 안으로 z62 -> z78: 구동 고압 묶음과 22.5 mm, 압축기와 30 mm) 만 열림, 뒤·둘레 막힘 (캐비닛 공기·냉매와 끊음), 바닥은 앞으로 2° 기울여 물 빠짐, 센서 앞 가림 날개. 구멍 가장자리 그로밋)", 22)
add("ntc_amb", ycyl(6, 8.0, 20.5, 530, 78), "-", "표준품 NTC 10k 수지 몰드 머리 + 클립 (12-27 인증·성능·전장·QA: 뒤 루버 위에서 앞 아래 오른쪽으로 옮김. 앞판·킥 덮개 슬롯 2x12 x3 바로 뒤, 폼 컵이 캐비닛 공기를 막음. 뒤 배기 되돌아옴 영향 없음). 12-26 성능·인증: 기동 전 실내 35 °C 초과면 32.6 Hz + 보조 팬 고속으로 시작, 고장이면 더운 방으로 처리 (ERRD 17). 운전 중에는 본체 열로 1~3 K 높게 읽음 (시제품 보정)", 21, kind="cots")

# ------------------------------------------------- 모듈 덮개 윗면 격자 리브 (서버 휨: 자유 8.0 mm 안장 변형). 주변 부품과 1.5 mm 떨어지게 잘라 냄
_rib = None
for x_ in (200, 265, 330, 395):
    r_ = box(x_ - 0.9, x_ + 0.9, MOD["y0"] + 3, MOD["y1"] - 3, MOD["z1"] + 4.5, MOD["z1"] + 11)
    _rib = r_ if _rib is None else _rib.fuse(r_)
for y_ in (100, 170, 240, 310, 380, 450, 515):
    _rib = _rib.fuse(box(MOD["x0"] + 3, MOD["x1"] - 3, y_ - 0.9, y_ + 0.9, MOD["z1"] + 4.5, MOD["z1"] + 11))
for (x_, y_) in MOD_BOSS:
    _rib = _rib.cut(zcyl(18, MOD["z1"], MOD["z1"] + 20, x_, y_))
_rib = _rib.cut(box(LINT[0] - 5, LINT[1] + 5, 0, 97, MOD["z1"], MOD["z1"] + 20))
_rib = _rib.cut(box(150, 456, BELT_Y[0] - 8, BELT_Y[1] + 8, MOD["z1"], MOD["z1"] + 20))   # 12-25 QA: 드럼 아래 벨트 길에는 리브 없음 (벨트 홈)   # 린트 하우징 내려오는 길
_rbb = _rib.BoundingBox()
for n_, p_ in PARTS.items():
    if n_ == "hp_module_upper" or p_.get("shape") is None:
        continue
    b_ = p_["shape"].BoundingBox()
    if b_.xmax < _rbb.xmin - 2 or b_.xmin > _rbb.xmax + 2 or b_.ymax < _rbb.ymin - 2 or b_.ymin > _rbb.ymax + 2 or b_.zmax < _rbb.zmin - 2 or b_.zmin > _rbb.zmax + 2:
        continue
    for d_ in ((0, 0, 0), (1.5, 0, 0), (-1.5, 0, 0), (0, 1.5, 0), (0, -1.5, 0), (0, 0, -1.5)):
        _rib = _rib.cut(p_["shape"].translate(V(*d_)))
_rib = cq.Compound.makeCompound([q for q in _rib.Solids() if q.Volume() > 60 and min(q.BoundingBox().xlen, q.BoundingBox().ylen) > 1.7])
PARTS["hp_module_upper"]["shape"] = PARTS["hp_module_upper"]["shape"].fuse(_rib).clean()
PARTS["hp_module_upper"]["process"] += ", 윗면 격자 리브 1.8x6.5 (피치 65~70)"

# 12-27 증발기 칸 물길 (인증 9절·법률·생산기술): "응축수 배수용 막이" (시판 친수 소결 다공질 블록 3 x 30 x 15) 를 하우징 바닥 주머니에 끼움.
#   윗면이 바닥과 같은 높이: 칸 바닥 물 -> 막이 위 (칸 쪽) -> 관판 밑 가스켓 아래로 지나 -> 증발기 바닥 응축수 길 (섬프). 막히면 뒤 넘침 턱 (y280~290, 8 mm) -> 팔레트 바닥 뒤
_wick = box(424.0, 439.0, 155.0, 185.0, m["floor"] - 4.0, m["floor"] - 1.0)
add("evap_drain_wick", _wick, "시판 친수 소결 다공질 블록 (기공 약 50 µm 급, 눈에 띄는 색)", "표준품 3 x 30 x 15, 폭 양쪽 0.2 억지 + 멈춤턱 + 걸림 1, 접착 없음 (카메라 확인). 합격 (인증): 노화 뒤 물 15 mL/h 이상 (150 Pa), 마른 공기 6 L/h 이하, 끼운 채 벽 전체 0.29 m³/h 이하 전수", 4, kind="cots")
PARTS["top_panel"]["shape"] = PARTS["top_panel"]["shape"].cut(box(18.5, 146.5, -1.0, 1.6, 815.0, 846.5))   # 12-27 디자인: 앞 턱 x18.5~146.5 를 z846.5 까지 땀 (물통 서랍이 앞으로 통째로 지나감)
_gs = PARTS["ts_R_gasket"]["shape"]
# 인증 14절 2: 판 끝을 감싸는 U 가스켓 (닿는 폭 0.8 + 양면 = 4 mm 이상)
_x0, _x1 = TS_X[1][0] - 1.4, TS_X[1][1] + 1.8
_u = union(box(_x0, _x1, 149.5, 297.0, m["floor"], m["floor"] + 6.0), box(_x0, _x1, 149.5, 297.0, m["z1"] - 6.0, m["z1"] + 1.5),
           box(_x0, _x1, 291.0, 299.0, m["floor"], m["z1"] + 1.5), box(_x0, _x1, 207.4, 212.6, m["floor"], m["z1"] + 1.5),
           box(_x0, _x1, 140.0, 155.5, m["floor"], m["z1"] + 1.5))
for _n in ("evaporator", "condenser", "hp_module_lower", "cond_rear_divider", "hp_module_upper", "module_seal_gasket", "ntc_evap_in", "evap_drain_wick", "plinth_filter_cassette", "plinth_sponge", "ntc_cond_out", "ntc_suction"):
    if _n in PARTS:
        _c = PARTS[_n].get("check_shape", PARTS[_n]["shape"]) if _n in ("evaporator", "condenser") else PARTS[_n]["shape"]
        _u = _u.cut(_c.intersect(box(_x0 - 2, 440.0, 135.0, 301.0, m["floor"] - 6, m["z1"] + 4)))
for _p_ in [n_ for n_ in PARTS if n_.startswith("pipe_")]:
    _u = _u.cut(PARTS[_p_]["shape"].intersect(box(_x0 - 2, 440.0, 135.0, 301.0, m["floor"] - 6, m["z1"] + 4)))
_gs = _gs.fuse(_u)
for _n in ("plinth_filter_cassette", "plinth_sponge"):
    _gs = _gs.cut(PARTS[_n]["shape"].intersect(box(425, 440, 130, 145, 30, 250)))
_gs = _gs.cut(PARTS["cond_rear_divider"]["shape"].intersect(box(_x0 - 2, _x1 + 2, 295.0, 301.0, m["floor"] - 6, m["z1"] + 4)))
PARTS["ts_R_gasket"]["shape"] = cq.Compound.makeCompound([_s for _s in _gs.Solids() if _s.Volume() > 0.5])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "d2front.py")).read())   # 12-28 D2 앞면 통합
# ====================================================================== 내보내기
realize_fasteners()
# 12-25 서비스 (EU 수리성 점수 가정): 나사 머리 별 모양 확정. ST4.2·M4 -> T20, M5 -> T25, M3·M3.5·PT3 -> T10/T15, M2.5 -> T8
def _drive(spec):
    for k, v in (("ST4.2", "T20"), ("M5", "T25"), ("M4", "T20"), ("PT 4", "T20"), ("M3.5", "T15"), ("PT 3", "T10"), ("M3", "T10"), ("M2.5", "T8"), ("M8", "육각 13")):
        if k in spec: return v
    return None
for f_ in FASTENERS:
    if f_.get("kind", "screw") == "screw":
        d_ = _drive(f_["spec"])
        if d_ and "T" not in f_["spec"].split("(")[0][-6:]: f_["spec"] += f" [머리 {d_}]"
STEPS.sort(key=lambda s: s["no"])
TANK_VOL_L = TANK.buffer(-2).area * 492 / 1e6
META = dict(belt_length=blen, belt_wraps=bwraps, tank_gross_L=round(TANK_VOL_L, 2), drum_rear_holes=len(hp_),
            modules=MODULES)

if __name__ == "__main__":
    import time
    t0 = time.time()
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
    for _f in os.listdir(os.path.join(OUT, "parts")):   # 01-01 생산기술: 옛 빌드 파일이 남아 잘못 재는 일 -> 빌드마다 비우고 다시 씀
        os.remove(os.path.join(OUT, "parts", _f))
    info = {}
    for n, p in PARTS.items():
        sh = p["shape"]
        cq.exporters.export(cq.Workplane().add(sh), os.path.join(OUT, "parts", f"{n}.step"))
        cq.exporters.export(cq.Workplane().add(sh), os.path.join(OUT, "parts", f"{n}.stl"), tolerance=0.2, angularTolerance=0.3)
        bb = sh.BoundingBox()
        info[n] = dict(module=p["module"], material=p["material"], process=p["process"], kind=p["kind"], step=p["step"], note=p["note"],
                       volume_cm3=round(sh.Volume() / 1000, 2), solids=len(sh.Solids()), mass_kg=p.get("mass_kg"),
                       bbox=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)])
    for f in FASTENERS:
        cq.exporters.export(cq.Workplane().add(f["shape"]), os.path.join(OUT, "parts", f"FAST__{f['name']}.stl"), tolerance=0.2)
    fs = [dict(name=f["name"], spec=f["spec"], module=f.get("module"), step=f["step"], kind=f["kind"], d=f["d"], L=f["L"],
               p=[round(c, 2) for c in f["p"].toTuple()], axis=[round(c, 3) for c in f["axis"].toTuple()],
               thread_into=f["thread_into"], clamps=f["clamps"]) for f in FASTENERS]
    json.dump(info, open(os.path.join(OUT, "parts.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(fs, open(os.path.join(OUT, "fasteners.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(SNAPS, open(os.path.join(OUT, "snaps.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(dict(steps=STEPS, **META), open(os.path.join(OUT, "steps.json"), "w"), indent=1, ensure_ascii=False)
    print(len(PARTS), "parts,", len(FASTENERS), "fasteners, belt", round(blen), [round(w) for w in bwraps], f"{time.time()-t0:.0f}s")
    print("multi-solid:", [n for n, v in info.items() if v["solids"] != 1])
