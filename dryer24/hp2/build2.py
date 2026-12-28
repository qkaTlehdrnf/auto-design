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

def prism_xz(g, y0, y1):
    s = xz_prism(poly_xz(g), y0, y1)
    for h in g.interiors:
        s = s.cut(xz_prism([tuple(c) for c in h.coords][:-1], y0 - 1, y1 + 1))
    return s

# ====================================================================== M1 외장·구조
module("M1")
step(1, "바닥판 (압축기 보강판 스폿용접, 웰드너트)과 조절 다리", (0, 0, 1), 60)
bp = Sheet(598.4, 638.4, 1.2, (0.8, 0.8, 20), (1, 0, 0), (0, 0, 1))
for e in ("u0", "u1", "v0", "v1"):
    bp.flange(e, 20)
for (x, y) in FEET:
    bp.hole((x, y, 20), 10.5)
for (x, y) in [(60, 290), (560, 440)]:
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
        s = Sheet(638.4, 829.2, 0.8, (0, 0.8, 20), (0, 1, 0), (1, 0, 0))
    else:
        s = Sheet(638.4, 829.2, 0.8, (600, 639.2, 20), (0, -1, 0), (-1, 0, 0))
    s.flange("u0", 15.8, span=(32, 827.4)).flange("u1", 15.8, span=(32, 827.4)).flange("v1", 15.8)
    ua, ub = (550, 600) if left else (638.4 - 600, 638.4 - 550)
    s.frect("v1", ua, ub, -1, 17)
    s.frect("u0" if left else "u1", 221, 749, -1, 17)
    return s
step(12, "왼쪽 옆판", (1, 0, 0), 150)
add("side_panel_L", None, SECC + " 0.8", LASER + " + 분체도장", 12, sheet=side_panel(True), note="QA 12-22: 아래 모서리 (들 때 손) 헴 접음, 앞판·윗판보다 0.3~0.4 mm 안쪽 (면 맞춤), 접지는 기존 바닥·칸막이 나사 (톱니 와셔, 맨 금속 자리)")
step(13, "오른쪽 옆판", (-1, 0, 0), 150)
add("side_panel_R", None, SECC + " 0.8", LASER + " + 분체도장", 13, sheet=side_panel(False), note="QA 12-22: 아래 모서리 (들 때 손) 헴 접음, 앞판·윗판보다 0.3~0.4 mm 안쪽 (면 맞춤), 접지는 기존 바닥·칸막이 나사 (톱니 와셔, 맨 금속 자리)")

step(14, "뒤 칸막이 묶음 (베어링 하우징·보강판·펠트, 위에서)", (0, 0, -1), 900, bench=True)
rb = Sheet(597.4, 593, 1.2, (1.3, 576, 255), (1, 0, 0), (0, -1, 0))   # 12-25 생산기술: 폭 598.4 -> 597.4 (옆판과 한쪽 0.5, 넣을 때 도장 긁힘)
rb.flange("u0", 20).flange("u1", 20, span=(65, 593)).flange("v1", 20)
# 배관 노치: 안쪽 모서리 R12 (서버: 노치 모서리 (460, 318) 3 g 에서 211 MPa, 플랩 모드 44.5/49 Hz)
_nt = [(460 + 12 - 12 * math.cos(math.radians(a_)), 318 - 12 + 12 * math.sin(math.radians(a_))) for a_ in range(0, 91, 10)]
rb.poly([(598.7, 0, 254), (460, 0, 254)] + [(x_, 0, z_) for (x_, z_) in _nt] + [(598.7, 0, 318)])
rb.hole((CX, 0, CZ), 42)
RB_HOLES = [(CX + 200 * math.cos(math.radians(a)), CZ + 200 * math.sin(math.radians(a))) for a in range(0, 360, 30)]
for (x, z) in RB_HOLES:
    rb.hole((x, 0, z), 56)
# 테두리 플랜지 + 버링 구멍. 50 Hz 모드를 올리려 모서리 리브(스웨이지)를 넣음
rb_ribs = []
for (x0, x1, z0, z1) in [(30, 570, 812, 822), (40, 560, 257, 265)]:
    rb_ribs.append(box(x0, x1, 572.3, 574.8, z0, z1))
for (x0, x1, z0, z1) in [(22, 32, 280, 800), (568, 578, 330, 800)]:
    rb_ribs.append(box(x0, x1, 572.3, 574.8, z0, z1))
for (x0, x1, z0, z1) in [(444, 452, 268, 338), (444, 566, 330, 338)]:     # 노치 둘레 리브
    rb_ribs.append(box(x0, x1, 572.3, 574.8, z0, z1))
# 서버 rev4: Ø56 구멍 열(r200) 사이 웹 47.1 Hz (압축기 48.3) -> 구멍 열 안·밖 링 비드 (r159~164, r236~241, 높이 2.5)
rb_ribs += [ytube(482, 472, 572.3, 574.8, CX, CZ), ytube(328, 318, 572.3, 574.8, CX, CZ)]
# 서버 9차: 허브 앞뒤 흔들림 12.9 Hz (드럼 뒤 절반 4.3 kg 이 1.2 판 가운데) -> 방사 비드 6개 (구멍 사이 15°+60k, r112~245)
for a_ in range(15, 360, 60):
    rb_ribs.append(box(CX + 112, CX + 245, 572.3, 574.8, CZ - 4, CZ + 4).rotate(V(CX, 0, CZ), V(CX, 1, CZ), a_))
add("rear_bulkhead", None, SECC + " 1.2", LASER + " + 리브 프레스", 14, sheet=rb, fuse=rb_ribs,
    note="1.0 -> 1.2 mm, 세 변 20 mm 플랜지, 둘레 리브 (높이 2.5)")
add("rear_bulkhead_leg", union(box(3, 23.5, 576.0, 577.5, 21.2, 300), box(3, 23.5, 576.0, 597, 21.2, 22.7), box(22.0, 23.5, 577.5, 597, 21.2, 300)), SPCC + " 1.5", LASER + " + 절곡 (L 단면 다리: 뒤로 20 mm 플랜지 전체 높이 (앞뒤 강성), 작업대에서 칸막이에 나사 2개 후 같이 내려 바닥판에 1개)", 14)
_rd = box(CX - 150, CX + 150, 576.0, 578.0, CZ - 150, CZ + 150).cut(ycyl(116, 575, 579, CX, CZ))
for (x_, z_) in RB_HOLES:
    _rd = _rd.cut(ycyl(60, 575, 579, x_, z_))
# 서버 rev11: 앞뒤 3 g 에서 칸막이 왼쪽 아래 플랜지 (40, 265) 270~283 MPa -> 모서리 보강판 (뒤면, 다리 옆, 스페이서 자리 구멍)
add("rb_corner_doubler", box(24.5, 90, 576.0, 577.2, 256, 340).cut(ycyl(13, 575, 578, 40, 300)), SPCC + " 1.2", "레이저 절단, 칸막이 뒤면에 스폿용접 6점 (왼쪽 아래 플랜지 모서리)", 14)
add("bearing_doubler_rear", _rd, SPCC + " 2.0", "레이저 절단, 칸막이 뒤면에 스폿용접 12점 (가운데는 베어링 하우징 자리 Ø116)", 14)
add("bearing_doubler", ytube(220, 42, 572.8, 574.8, CX, CZ), SPCC + " 2.0", "프레스, 뒤 칸막이에 스폿용접", 14)
bh_ribs = [box(CX - 1.5, CX + 1.5, 579, 592, CZ + 28.5, CZ + 54).rotate(V(CX, 0, CZ), V(CX, 1, CZ), a) for a in range(0, 360, 60)]
# 서버 9차 (d): 허브 앞뒤 강성 -> 하우징 뒤를 Ø114 통으로 뒤판까지 늘려 뒤판 나사 3개로 같이 잡음 (덕트 가운데 구멍 r60 안, 스냅링 접근은 통 안으로)
_bh = union(ycyl(58, 576, 600, CX, CZ), ycyl(110, 576, 579, CX, CZ), *bh_ribs, ytube(114, 106, 579, 638.4, CX, CZ))
for k in range(4):
    a_ = math.radians(45 + 90 * k)
    _bh = _bh.fuse(ycyl(14, 579, 587, CX + 47.5 * math.cos(a_), CZ + 47.5 * math.sin(a_)))
for k in range(3):
    a_ = math.radians(90 + 120 * k)
    _bh = _bh.fuse(ycyl(10, 626, 638.4, CX + 49 * math.cos(a_), CZ + 49 * math.sin(a_)))
# 12-25 생산기술: y584 턱 (6204 바깥륜 받침 Ø41 < Da max 42), 뒤에서 압입해 턱까지
add("bearing_housing", _bh.cut(ycyl(47, 584, 601, CX, CZ)).cut(ycyl(41, 577, 585, CX, CZ)).cut(ycyl(30, 575, 580, CX, CZ)),
    "ADC12", "다이캐스트 + 베어링 자리 가공 (H7), 뒤 통 일체 (뒤판까지)", 14)
add("bearing_6204", ytube(47, 20, 584, 598, CX, CZ), "-", "표준품 6204-2RS", 14, kind="cots")
add("rear_felt_foam", ytube(524, 494, 565.2, 572.2, CX, CZ), "펠트 예압 부재 (기본 STS 스프링, 대안 홈 PU 폼), 자유 13.3 / 설치 7 mm", "타발 링, 뒤 칸막이에 점착. 12-25 QA·생산기술: 실당 축력 3~15 N. 생산기술·QA 최종 (19:08): 실당 강성 1.5 N/mm, 기준 9.5 N, 눌림 6.3 mm (자유 13.3, 설치 7). 공차 앞 ±1.4, 뒤 ±1.0, 흔들림 1, 마모 1 mm, 뜨거운 드럼 앞으로 +0.4 mm 넣어 앞 4.4~12.6 N, 뒤 5.0~12.2 N. CAD 는 설치 자리 (두께 7 mm 링) 만, 스프링 형상 없음. 펠트 뒤 공기 길은 0.3 mm 실리콘 치마로 막음 (붙이고 뗄 수 있게, 비교 시험용). 대안: 1~1.5 kPa 폴리에테르 PU 폼에 둘레 방향 홈 (닿는 면적 1/3, 폴리에스터 PU 금지). QA 누설 대 축력 시험에 두 안 함께. 기본안 (뒤, 온전한 링): 1회전 평선 웨이브 스프링 Ø515 (중심), STS 17-7PH 6 x 0.35 mm, 10 파, 강성 어림 1.5 N/mm (생산기술 6 x 0.4 mm 10 파 1.4 N/mm 어림은 제 식 (Smalley) 으로 2.2 N/mm 라 0.35 mm 로), 12.6 N 에서 응력 약 208 MPa. 닿는 점 간격 약 160 mm 라 0.5 mm STS 받침 링으로 고르게", 14)
add("rear_felt_seal", ytube(524, 494, 555.5, 565.2, CX, CZ), "내열 아라미드 펠트", "12-25 생산기술: 펠트 + 예압 스프링 띠 (뒤는 받침 링 포함) + 실리콘 치마를 공급사가 한 덩어리 링으로 붙여 옴 (라인은 한 번에 끼움, 0.2 mm 손가락 베임·휨 방지). 수입 검사: 링 평탄도, 스프링 힘 둘레 3곳. 띠 접착, 폼 받침 띠로 드럼 뒤 테에 축방향 예압 3 mm. 12-25 축력 사양 (성능 토크 상한 운전 1.2 N·m, 기동 2.0 N·m / 실, 평균 반지름 254.5 mm, 마찰 계수 운전 0.3·정지 0.4 가정): 3 mm 압축에서 실당 축력 15 N 이하 (약 0.6 kPa), 펠트 마모 2 mm 뒤에도 5 N 이상. 폼 후보: 폴리에테르 PU 10 mm, 폭 15 mm, CLD 30 % 0.5~0.6 kPa (EPDM 독립기포는 수십 kPa 라 탈락). 시제품: 빈 드럼 전류로 실 토크 확인. 누설 예산 펠트 합 1.2 %. PET 니들 펠트는 시제품 마모 시험에서 비교", 14)

step(19, "앞 칸막이 묶음 (롤러 브래킷·롤러·린트 하우징·물통 하우징·수분 전극)", (0, 1, 0), 300, bench=True)
TANK = sbox(TANK_X0, 660, TANK_X1, TANK_Z1).difference(Point(CX, CZ).buffer(R_DR + 16, 512))
def tp(buf):
    g = TANK.buffer(buf, join_style=2) if buf else TANK
    return [tuple(c) for c in g.exterior.coords][:-1]
fbk = Sheet(597.4, 505, 1.2, (1.3, 61, 255), (1, 0, 0), (0, -1, 0))   # 12-25 생산기술: 폭 597.4
fbk.flange("u0", 20).flange("u1", 20).flange("v0", 20, span=[(1.9, 142.7), (454.7, 595.5)]).flange("v1", 20, span=(150.7, 595.5))
fbk.hole((CX, 0, CZ), 380).rect((LINT[0] - 2, 0, 254), (LINT[1] + 2, 0, 372))
fbk.poly([(x, 0, z) for (x, z) in tp(6)])
add("front_bulkhead", None, SECC + " 1.2", LASER, 19, sheet=fbk, note="1.0 -> 1.2 mm, 네 변 플랜지, 롤러는 따로 브래킷")

step(22, "앞판 묶음 (경첩 보강판·경첩·조작부·도어 캐치)", (0, 1, 0), 200, bench=True)
fp = Sheet(600, 809, 0.8, (0, 0.8, 20), (1, 0, 0), (0, -1, 0))
fp.hole((CX, 0, CZ), 380).rect((159, 0, 43), (441, 0, 244)).rect((230, 0, 772), (580, 0, 822))
_tkh = sbox(TANK_X0 - 2, 657, TANK_X1 + 2, 830).difference(Point(CX, CZ).buffer(214, 256))   # 12-25 디자인 부서: 물통 구멍 문 쪽 모서리 R214 (문 반지름 210)
fp.poly([(x, 0, z) for (x, z) in list(_tkh.exterior.coords)[:-1]]).rect((MXR(506, 518)[0], 0, 522), (MXR(506, 518)[1], 0, 538))
add("front_panel", None, SECC + " 0.8", "펀칭·전단 (보이는 모서리) + 분체도장", 22, sheet=fp, fuse=[ytube(381.6, 380.0, 0.8, 4.8, CX, CZ)],
    note="QA 12-22 안전: 문 구멍 Ø380 안쪽 버링 4 mm (빨래 넣을 때 팔), 옆 모서리 2 x 809 헴, 옆판보다 +0.3 mm 돌출. 접지: 경첩 볼트 1개에 톱니 와셔 + 맨 금속 자리 (IEC 60335-1 27절, 0.1 Ω 이하 전수 시험)")

step(28, "뒤판", (0, -1, 0), 100)
rp = Sheet(600, 809, 0.8, (0, 640, 20), (1, 0, 0), (0, -1, 0))
for i in range(8):
    rp.rect((480, 0, 60 + 18 * i), (575, 0, 70 + 18 * i))
rp.hole((CX, 0, CZ), 60).hole((40, 0, 60), 14).hole((150, 0, 100), 16)
for k, (x, z) in enumerate(RB_STANDOFF):
    add(f"rb_standoff_{k+1}", ytube(12, 4.6, 576.0, 639.2, x, z), "강 (아연도금)", "표준품 스페이서 Ø12/Ø4.6 x 63.2 (뒤판 조립 때 끼움)", 28, kind="cots")
add("rear_panel", None, SECC + " 0.8", LASER + " + 분체도장", 28, sheet=rp, note="12-25 인증: 냉매 \"R290\" 와 가연성 경고 기호 (ISO 7010 W021), 충전량 g 을 지워지지 않게 (패드 인쇄 + 분체 위 투명 보호, 문지름 시험 IEC 60335-1 7.14) 정격 표시 옆에. 보조 응축기 배기 그릴, 스냅링 점검 구멍, 전원선·배수 호스 구멍. 12-22 구매: 정격·에너지·경고 표시를 분체도장 뒤 패드 인쇄 (x60~230, z560~780, 그릴·구멍·보강 채널 피함), 라인에서는 일련번호 라벨 1장만. 포장: 아래 받침 + 위에서 덮는 트레이 + 골판지 슬리브, 상자에 정격·에너지 문구 미리 인쇄")
# 서버 rev10: 뒤판 가운데 면외 강성이 낮아 허브 앞뒤 모드 15.6 Hz -> 바깥에 세로 햇 채널 (x240~360, 높이 12, 1.2 mm), 뒤판에 스폿용접
# 서버 rev12: 위 묶음 후 28.1 Hz (<30) -> 두께 1.2 -> 1.6 (서버 추정 +10 %)
_hc = union(box(240, 253.4, 640, 641.6, 22, 848), box(346.6, 360, 640, 641.6, 22, 848),
            box(253.4, 255, 640, 652, 22, 848), box(345, 346.6, 640, 652, 22, 848), box(255, 345, 650.4, 652, 22, 848))
_hc = _hc.cut(ycyl(60, 639, 653, CX, CZ))
add("rear_panel_stiffener", _hc, SECC + " 1.6", "롤포밍 햇 채널 + 레이저, 뒤판에 스폿용접 16점 (뒤판 묶음), 뒤로 12 mm 튀어나옴", 28)
step(29, "윗판", (0, 0, -1), 100)
tpn = Sheet(600, 640, 0.8, (0, 0, 849.2), (1, 0, 0), (0, 0, 1))
tpn.flange("v0", 20.8, -1).flange("v1", 20.0, -1)   # 뒤 플랜지: 뒤판 보강 채널 위 끝을 묶는 자리
add("top_panel", None, SECC + " 0.8", "펀칭·전단 + 분체도장", 29, sheet=tpn,
    note="QA 12-22: 옆 모서리 2 x 640 헴, 옆판보다 +0.4 mm 돌출. 접지: 뒤 플랜지 나사 (scr_stf_top) 1개에 톱니 와셔 + 맨 금속 자리. 세탁기 위 설치는 적층 키트 필수 (넘어짐)")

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
ML = ML.fuse(box(m["x0"] + t, m["x1"] - t, 297, 299, m["floor"], m["z1"]).cut(box(FIN_X[0], FIN_X[1], 296, 300, COIL_Z[0], COIL_Z[1])))   # 응축기 뒤 칸막이: 창 = 핀 면 (바이패스 막음, 서버 CFD 49 %)
# 증발기 옆 틈 막음 벽 (바이패스 42 %). 오른쪽은 흡입관 꺾임(y143)을 피해 L자: 앞 y137~139 + 관판 연장 x431.1~432.3
ML = ML.fuse(box(m["x0"] + t, FIN_X[0], EVAP["y0"] - 2.5, EVAP["y0"] - 0.5, m["floor"], m["z1"]))
ML = ML.fuse(box(438.0, m["x1"] - t, 137, 139, m["floor"], m["z1"]))   # 카세트 열팽창 여유 2 mm (shrink_fit)          # 카세트 오른벽(x436) 바깥
ML = ML.fuse(box(TS_X[1][1] - 2.5, TS_X[1][1], 140.5, EVAP["y0"] - 0.5, m["floor"], m["z1"]))   # 1.2 -> 2.5 (서버 휨 7.7 mm: 홀로 선 얇은 벽)
ML = ML.fuse(box(FIN_X[1], TS_X[1][0], EVAP["y0"] - 2.5, EVAP["y0"] - 0.5, m["floor"], m["z1"]))
for (x, y) in MOD_BOSS:
    ML = ML.fuse(ztube(9, 3.3, 200, m["z1"], x, y))       # PT4 (파일럿 3.3, 벽 2.85). 사출 분석: 속 찬 보스 8.9 mm 기공 -> 코어 핀으로 속 비움
    if x < 200:
        ML = ML.fuse(box(m["x0"] + 1, x, y - 1.5, y + 1.5, 200, m["z1"]))
    elif x > 440:
        ML = ML.fuse(box(x, m["x1"] - 1, y - 1.5, y + 1.5, 200, m["z1"]))
    else:
        ML = ML.fuse(box(x - 1.5, x + 1.5, y, m["y1"] - 1, 200, m["z1"]))
for (x, y) in [(141, 25), (141, 270)]:
    ML = ML.fuse(box(x - 8, m["x0"], y - 8, y + 8, m["z0"], m["z0"] + 3))
for (x, y) in [(464, 500)]:
    ML = ML.fuse(box(m["x1"], x + 8, y - 8, y + 8, m["z0"], m["z0"] + 3))
for (x, y) in [(464, 60), (464, 250)]:                 # 받침판 (2 mm) 위로 올린 귀
    ML = ML.fuse(box(m["x1"], x + 8, y - 8, y + 8, m["z0"] + 2, m["z0"] + 5))
sx0, sx1, sy0, sy1 = SUMP
sump = box(sx0, sx1, sy0, sy1, m["z0"] + 1, 80).cut(box(sx0 + 2.5, sx1 + 1, sy0 + 2.5, sy1 - 2.5, m["z0"] + 3.5, 81))
ML = ML.fuse(sump).cut(box(m["x0"] - 1, m["x0"] + t + 1, sy0 + 10, sy1 - 10, m["floor"], m["floor"] + 10))   # 섬프로 넘는 창
ML = ML.fuse(box(sx0, sx1, sy0, sy1, 79, 82).cut(zcyl(42, 78, 83, 125, 340)).cut(zcyl(10, 78, 83, 112, 370)))               # 섬프 덮개 (펌프 자리)
for _y in (90.0, 420.0):   # 12-25 생산기술: 15 kg 모듈 들 자리 (리프트 갈고리 귀, 밑면 z211), 리브 2장으로 받침
    ML = ML.fuse(box(m["x0"] - 12, m["x0"], _y - 12, _y + 12, 211, 214)).fuse(box(m["x0"] - 12, m["x0"], _y - 12, _y - 10.2, 214, 226)).fuse(box(m["x0"] - 12, m["x0"], _y + 10.2, _y + 12, 214, 226))
add("hp_module_lower", ML.clean(), PPT, MOLD + ", 두께 3, 빼기구배 1.5°, 섬프 일체", 2,
    note="바닥 z36 은 섬프 쪽으로 1° 경사 (모델은 평면). 아래는 리브 격자. QA 12-23 북미 화재 봉쇄: PP-T20 2.27 kg + 폼 0.56 kg 이 R290 코일 둘레 (100 °C 에서 약 39 bar) -> 북미 변형은 V-0 PP-T20, 또는 바닥 린트 구역과 모듈 사이 강판 차열판 (둘 중 원가 낮은 쪽, 화재 시험으로 확정)")
add("module_seal_gasket", hollow_box(m["x0"], m["x1"], m["y0"], m["y1"], m["z1"], m["z1"] + 1.5, 3, open_faces=("z0", "z1", "y0")),
    "EPDM", "속 빈 D 프로파일 압출 가스켓, 모서리 접착 (자유 높이 4.0, 설치 1.5 = 압축 2.5 mm). 서버 rev12: 휨 0.77 mm 포함 압축 43~82 %. QA 12-22: 속 빈 D 는 약 70 % 에서 바닥 닿음 -> 공급사 하중-변위 곡선으로 82 % 에서 바닥 닿음 없음 확인 필수, 안 되면 설치 틈 2.0 + 자유 4.5 (38~73 %) 로 바꿈 (덮개 높이 +0.5)", 2)

# ----------------------------------------------------- 밀봉 히트펌프 모듈 받침판 (12-22)
step(1.7, "히트펌프 모듈 받침판 (공급사 작업대에서는 첫 부품. 라인에서는 1.9~10 단계 전체가 한 묶음으로 내려옴. 공급사 납품: 받침판 + 압축기 + 모듈 하우징·코일 + 보조 응축기, 위에서, M5 4개 + 보조 응축기 받침 M4 2개)", (0, 0, -1), 300)
pal = union(box(455.5, 597, 38, 192, 21.2, 23.2), box(455.5, 467.5, 192, 258, 21.2, 23.2),     # 압축기 자리 + 모듈 귀 받침 띠
            box(586, 587.5, 185, 593, 24.4, 75), box(586, 587.5, 185, 192, 23.2, 24.4), box(586, 587.5, 586, 593, 23.2, 24.4),                                             # 오른쪽 등뼈 (보조 응축기까지)
            box(586, 590, 185, 192, 21.2, 23.2), box(584.8, 590, 586, 612, 21.2, 23.2))       # 앞 연결, 뒤 발 (보조 응축기 받침 위)
pal = pal.fuse(box(576, 587.5, 296, 316, 73.5, 75)).fuse(box(576, 577.5, 296, 316, 75, 289)).fuse(box(576, 584, 314.5, 316, 75, 289)).fuse(box(570, 584, 294, 306, 287.5, 289))   # 12-25 생산기술·QA: P 클립 1 (y300) 기둥 (L 단면 1.5, 등뼈에서 뻗음, 공급사가 클립까지 장착). 옆 강성 어림 300 N/mm 이상
pal = pal.fuse(zcyl(8, 23.2, 45, 589, 74)).cut(xcyl(11, 585, 589, 240, 60))   # 12-25 생산기술: 들 자리 (받침판 M8 스터드 (589, 74), 등뼈 구멍 Ø11 (y240, z60))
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
             pipe([(CMP[0] - 30, CMP[1] + 30, 240), (CMP[0] - 30, CMP[1] + 30, 247.5)], 6.35))  # 공정관 (집게로 막음)
add("compressor_R290", cmp_.clean(), "-", "표준품 R290 인버터 BLDC 로터리 약 7 cc (어큐뮬레이터 일체, 같은 쉘·다리 자리). 사용자 12-23 결정: 전 세계 인버터 1종 (전압·주파수와 무관, 주 PCB DC 버스에서 구동). 운전 35~90 Hz, 에코 55 Hz (예전 8 cc 50 Hz 용량), 빠른 코스 66 Hz. 57~64 Hz 는 금지 대역 (뒤 조립체 가로 모드 60.2/60.4 Hz). 충전: 북미 외 140 g, 북미 114 g 이하 변형 (UL 3xLFL 보수 한도) -> 모세관은 성능 재정합. 북미 R290 판매 가능 여부 (EPA SNAP 건조기 용도) 는 확인 못 함 -> 인증 대행·UL 문의 필요. 구매 12-23: 압축기는 우리가 지정 구매해 모듈 공급사에 사급 (공급사 마진 제외, 대당 약 -6 $)", 3, kind="cots", mass_kg=8.0,
    note="후보: 가정용 건조기용 R290 8 cc 급 로터리. 중반 정상점 입력 약 0.48 kW (sim2 재정합)")
for i, (x, y) in enumerate(GROM):
    g = union(zcyl(26, 23.2, 33, x, y), zcyl(14.6, 33, 36, x, y), zcyl(26, 36, 42.5, x, y)).cut(zcyl(12, 20, 44, x, y))
    add(f"cmp_grommet_{i+1}", g, "NBR 50 Shore A", "표준품 방진고무 (아래 링 2 mm 낮춤: 받침판 위)", 3, kind="cots")
    add(f"cmp_sleeve_{i+1}", ztube(12, 8.4, 23.2, 42.5, x, y), "강", "표준품 슬리브 (고무 과압축 방지)", 3, kind="cots")
add("cmp_terminal_cover", box(CMP[0] + 50, CMP[0] + 70, CMP[1] - 22, CMP[1] + 22, 140, 185).cut(zcyl(101, 130, 200, *CMP)).cut(xcyl(23, CMP[0] + 45, CMP[0] + 58, CMP[1], 160)),
    "PBT V0", "표준품 단자 커버 (PTC 기동기 + OLP 내장)", 3, kind="cots")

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
    for i in range(len(seq) - 1):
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
    for (xa, xb) in TS_X:
        ts = box(xa, xb, yA - 0.5, yB + 0.2, COIL_Z[0] - 4, COIL_Z[1] + 4)
        ts = ts.cut(cq.Workplane("YZ", origin=(xa - 1, 0, 0)).pushPoints(fin_pts).circle(Do / 2 + 0.1).extrude(xb - xa + 2).val())
        sheets.append(ts)
    allp = tubes + bends + stubs + sheets
    body = cq.Compound.makeCompound(allp + fins)
    add(name, body, material, process, 4, note=note + f" 관 {len(seq)}개, 핀 {n_fin}장, U벤드 {len(bends)}개")
    blk = box(FIN_X[0], FIN_X[0] + n_fin * c["fin"], yA, yB, COIL_Z[0], COIL_Z[1]).cut(
        cq.Workplane("YZ", origin=(FIN_X[0] - 1, 0, 0)).pushPoints(fin_pts).circle(Do / 2).extrude(FIN_X[1] - FIN_X[0] + 2).val())
    PARTS[name]["check_shape"] = cq.Compound.makeCompound(allp + [blk])
    return seq, ys, zs

ev_seq, ev_ys, ev_zs = make_coil("evaporator", EVAP, "Cu Ø7x0.25 내면홈관 + Al 친수 코팅 핀 0.11", "3열 8단, 핀 간격 2.54 mm",
    reverse_rows=False, start_top=False,
    stub_dirs=[(0, lambda y, z: [(STUB_X, y, z), (STUB_X, y - 16.8, z), (STUB_X, y - 16.8, 256)]),
               (23, lambda y, z: [(STUB_X, y, z), (STUB_X, y, 256)])],
    note="냉매: 위 뒤(열2) 들어와 아래 앞(열0) 나감 (대향류).")
co_seq, co_ys, co_zs = make_coil("condenser", COND, "Cu Ø5x0.2 내면홈관 + Al 핀 0.11", "4열 7단, 핀 간격 1.81 mm",
    reverse_rows=True, start_top=True,
    stub_dirs=[(0, lambda y, z: [(STUB_X, y, z), (STUB_X, y, 256)]), (27, lambda y, z: [(STUB_X, y, z), (STUB_X, y, 256)])],
    note="냉매: 뒤 열 위로 들어와 앞 열 위로 나감 (대향류).")
EV_IN = (STUB_X, ev_seq[23][0]); EV_OUT = (STUB_X, ev_seq[0][0] - 16.8)
CO_IN = (STUB_X, co_seq[0][0]); CO_OUT = (STUB_X, co_seq[27][0])

step(4.5, "증발기 옆 틈 폼 블록 (위에서 눌러 끼움)", (0, 0, -1), 250)
for k, (xa, xb) in enumerate(((m["x0"] + t, TS_X[0][0]), (TS_X[1][1], m["x1"] - t))):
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
for (x, y) in [EV_IN, EV_OUT, CO_IN, CO_OUT]:
    MU = MU.cut(zcyl(14, m["z1"], m["z1"] + 6, x, y))
MU = MU.fuse(hollow_box(LINT[0] + 7, LINT[1] - 7, 59, 93, m["z1"] + 4.5, m["z1"] + 7, 3, open_faces=("z0", "z1")))
for y in (EVAP["y0"] + 10, COND["y0"] + 10):
    MU = MU.fuse(box(FIN_X[0] + 30, FIN_X[1] - 30, y, y + 2, COIL_Z[1] + 2, m["z1"] + 1.5))   # 코일 누름 리브
MU = MU.fuse(box(FIN_X[0], TS_X[1][1] - 2.5, EVAP["y0"] - 3.5, EVAP["y0"] - 1.5, COIL_Z[1] - 0.5, m["z1"] + 1.5))   # 코일 위와 0.5 겹침 (위 1 mm 틈 막음)   # 증발기 위 틈 (26 mm) 막음 벽
MU = MU.cut(box(150, 456, BELT_Y[0] - 8, BELT_Y[1] + 8, 250, 257))   # 12-25 QA: 드럼 아래를 감는 벨트 (외곽 4 mm) 와 덮개 틈 1.4 -> 6 mm 벨트 홈
add("hp_module_upper", MU.clean(), PPT, MOLD + ", 나사 8개 + 가스켓 (분해 수리 가능)", 5)
for k, (x, y) in enumerate([EV_IN, EV_OUT, CO_IN, CO_OUT]):
    add(f"pipe_grommet_{k+1}", ztube(14, 7, m["z1"] + 1.5, m["z1"] + 4.5, x, y), "EPDM", "표준품 관 그로밋", 5, kind="cots")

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
add("aux_fan_120", af, "-", "표준품 DC 24 V 120x25 축류팬, 고속형 (전장 12-24: 24 V 보조 전원 하나로 통일, 성능 12-22: 실내 35 °C 넘으면 고속)", 1.8, kind="cots")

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
            box(MOT[0] - 18, MOT[0] + 18, 420, 460, MOT[1] + 49, MOT[1] + 63))
step(1.4, "드럼 모터 (뒤에서 받침판 구멍으로 축을 넣고 앞에서 나사 4개. 보조 응축기가 들어오기 전)", (0, -1, 0), 120)
add("drum_motor", mot, "-", "표준품 내전형 BLDC 75 W 310 V DC (센서리스, 정역·속도 가변 600~1800 rpm, 회전자 균형 G6.3 이상: QA 12-22), 3상 커넥터 위. 구동은 메인 PCB 인버터 단 (IPM 1개). 12-25 성능: 공급사에 열 확인 요청 (76 W 40분 뒤 64 W 130분, 주위 60 °C, 권선 등급 여유). 실패하면 같은 프레임 90 W (70 W 부하 효율이 75 W 이상)", 1.4, kind="cots", mass_kg=2.1)
add("drum_motor_pulley", ycyl(15.2, 363, 377, *MOT).cut(ycyl(8, 362, 378, *MOT)), "Al", "4PJ 풀리 유효 Ø15, 축에 압입", 1.4, kind="cots")
mc = box(MOT[0] - 40, MOT[0] + 40, 488, 490, 21.2, MOT[1] - 30).cut(ycyl(112, 487, 491, *MOT))
mc = mc.fuse(box(MOT[0] - 40, MOT[0] + 40, 490, 506, 21.2, 23.2))
add("drum_motor_cradle", mc, SPCC + " 2.0", LASER + " + 절곡", 1.3)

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
add("idler_pulley", ycyl(50, 365, 376, *IDL).cut(ycyl(12, 364, 377, *IDL)), "PA66 + 6001ZZ", "표준품 아이들러 Ø50", 7, kind="cots")
add("idler_stop_pin", union(ycyl(5, 377.5, 379.5, *STUD0), ycyl(6, 379.5, DRV_Y[1] + 1.5, *STUD0)), "강", "표준품 리벳 스터드 Ø6 (팔에 코킹), 받침판 호 슬롯 안에서 움직이고 슬롯 끝이 멈춤 턱 (늘어남 +16° = 벨트 1.6 %, 느슨 -13°)", 7, kind="cots")
add("idler_torsion_spring", ytube(26, 18, 379.5, DRV_Y[0], *PIV), "스프링강 Ø2", "비틀림 스프링 (벨트 장력 약 100 N)", 7, kind="cots")

step(16, "드럼 묶음 (앞에서 밀어 축을 베어링에)", (0, 1, 0), 620, bench=True)
add("drum_shell", ytube(540, 538.8, DR_Y0 + 1, DR_Y1, CX, CZ), STS + " 0.6", "롤 벤딩 + 심 용접 (엠보)", 16)
add("drum_front_ring", union(ytube(538.8, 510, DR_Y0, DR_Y0 + 1, CX, CZ), ytube(538.8, 536.8, DR_Y0 + 1, DR_Y0 + 15, CX, CZ)), STS + " 1.0", "프레스", 16)
head = union(ycyl(538.8, DR_Y1 - 1.5, DR_Y1, CX, CZ), ytube(538.8, 535.8, DR_Y1 - 14, DR_Y1 - 1.5, CX, CZ))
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
add("drum_hub", union(ycyl(60, DR_Y1 + 3, DR_Y1 + 10, CX, CZ), ycyl(24, DR_Y1 + 10, 584, CX, CZ), ycyl(20, 584, 606, CX, CZ)).cut(ytube(21, 19, 601, 602.2, CX, CZ)),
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
lif = lif.cut(ytube(700, 538.8, 0, 640, CX, CZ))
add("drum_lifters_x3", lif, "PP", MOLD + " (속 빈 리프터, 나사 보스)", 16, note="QA 12-23 북미 화재 봉쇄: PP 308 g 이 드럼 안 연료 -> 북미 변형 STS430 0.6 프레스 리프터 (같은 나사 자리) 검토, 원가 구매 확인")
for i, (x, z) in enumerate(ROLL):
    add(f"drum_roller_{i+1}", ytube(40, 8, 98, 108, x, z), "PA66 + 608ZZ", "표준품 드럼 롤러", 19, kind="cots")
    add(f"roller_spacer_f_{i+1}", ytube(14, 8.4, RBR_Y[1], 98, x, z), "강", "표준품 스페이서", 19, kind="cots")
    add(f"roller_spacer_r_{i+1}", ytube(14, 8.4, 108, RBR_Y[2], x, z), "강", "표준품 스페이서", 19, kind="cots")
    # 앞벽은 넓혀 칸막이 아래 끝까지 덮음 (FEA: 칸막이 1.2 아래 가장자리 응력 230 MPa -> 보강판 역할)
    wall = Polygon([roll_rt(i, r, t) for (r, t) in [(276, -44), (350, -44), (350, 44), (276, 44)]]).intersection(sbox(0, 257.5, 600, 900)).difference(sbox(LINT[0] - 3.0, 0, LINT[1] + 3.0, 900))
    # 서버 rev3: 칸막이 1.2 가 옆 나사로만 잡혀 비틀림 (축 7.0 mm). 앞벽을 옆판까지 늘리고 옆판에 탭으로 나사 2개 (하중 경로 짧게)
    wall = wall.union(sbox(3.3, 262, 90, 335) if i == 0 else sbox(510, 262, 596.7, 335))   # 12-25 생산기술: 옆판과 0.5
    gus = box(1.3, 3.3, RBR_Y[0], 95, 262, 335) if i == 0 else box(596.7, 598.7, RBR_Y[0], 95, 262, 335)
    wall_r = Polygon([roll_rt(i, r, t) for (r, t) in [(276, -26), (350, -26), (350, 26), (276, 26)]]).intersection(sbox(0, 257.5, 600, 900))
    web = Polygon([roll_rt(i, r, t) for (r, t) in [(348, -26), (350, -26), (350, 26), (348, 26)]]).intersection(sbox(0, 257.5, 600, 900))   # 굽힘선 = 앞벽 끝 (한 장 판으로 U 굽힘, 서버 지적 T 접합 없앰)
    brk = union(prism_xz(wall, RBR_Y[0], RBR_Y[1]), prism_xz(wall_r, RBR_Y[2], RBR_Y[3]), prism_xz(web, RBR_Y[1], RBR_Y[2]), gus)
    add(f"roller_bracket_{i+1}", brk, SPCC + " 2.0", PROG + " (U 굽힘, 버링 탭 M5)", 19,
        note="롤러 축 양쪽 지지 (기존 외팔보 42 mm 대체)")
add("front_lip_ring", union(ytube(380, 376, 40, FB_Y, CX, CZ), ytube(392, 380, FB_Y - 1, FB_Y, CX, CZ)), STS + " 0.8", "딥드로잉", 19)
add("front_felt_foam", ytube(530, 500, 61, 68, CX, CZ).cut(box(LINT[0] - 16, LINT[1] + 16, 60, 96, 250, 380)), "펠트 예압 부재 (기본 STS 스프링, 대안 홈 PU 폼), 자유 13.3 / 설치 7 mm", "타발 링, 앞 칸막이에 점착. 12-25 QA·생산기술: 실당 축력 3~15 N. 생산기술·QA 최종 (19:08): 실당 강성 1.5 N/mm, 기준 9.5 N, 눌림 6.3 mm (자유 13.3, 설치 7). 공차 앞 ±1.4, 뒤 ±1.0, 흔들림 1, 마모 1 mm, 뜨거운 드럼 앞으로 +0.4 mm 넣어 앞 4.4~12.6 N, 뒤 5.0~12.2 N. CAD 는 설치 자리 (두께 7 mm 링) 만, 스프링 형상 없음. 펠트 뒤 공기 길은 0.3 mm 실리콘 치마로 막음 (붙이고 뗄 수 있게, 비교 시험용). 대안: 1~1.5 kPa 폴리에테르 PU 폼에 둘레 방향 홈 (닿는 면적 1/3, 폴리에스터 PU 금지). QA 누설 대 축력 시험에 두 안 함께. 앞 링 견적값: 282° 링 약 7 N (실당 약 1.1 N/mm), 다리 띠 2.6 N 과 합쳐 앞 실 약 9.6 N (공차 넣어 4.6~13.8 N). 기본안 (앞, 아래 78° 는 린트 하우징 다리 띠): 호 모양 STS 17-7PH 0.2 mm 띠 (282°) 에 손가락 10개 (폭 8, 길이 30, 간격 약 28°), 손가락당 0.114 N/mm, 최대 휨 응력 약 541 MPa (17-7PH 필요, 301 은 부족)", 19)
add("front_felt_seal", ytube(530, 500, 68, 94.5, CX, CZ).cut(box(LINT[0], LINT[1], 60, 96, 250, 380)).cut(box(LINT[1], LINT[1] + 16, 60, 80, 250, 380)), "내열 아라미드 펠트", "12-25 생산기술: 펠트 + 예압 스프링 띠 (뒤는 받침 링 포함) + 실리콘 치마를 공급사가 한 덩어리 링으로 붙여 옴 (라인은 한 번에 끼움, 0.2 mm 손가락 베임·휨 방지). 수입 검사: 링 평탄도, 스프링 힘 둘레 3곳. 띠 접착, 폼 받침 띠로 드럼 앞 테에 축방향 예압 3 mm. 12-25 축력 사양 (성능 토크 상한 운전 1.2 N·m, 기동 2.0 N·m / 실, 평균 반지름 257.5 mm, 마찰 계수 운전 0.3·정지 0.4 가정): 3 mm 압축에서 실당 축력 15 N 이하 (약 0.6 kPa), 펠트 마모 2 mm 뒤에도 5 N 이상. 폼 후보: 폴리에테르 PU 10 mm, 폭 15 mm, CLD 30 % 0.5~0.6 kPa (EPDM 독립기포는 수십 kPa 라 탈락). 시제품: 빈 드럼 전류로 실 토크 확인. 누설 예산 펠트 합 1.2 %. PET 니들 펠트는 시제품 마모 시험에서 비교", 19)

step(17, "축 뒤에 스냅링 (뒤 덕트 가운데 구멍으로, 플라이어)", (0, -1, 0), 80, allow=[("circlip_DIN471_20", "drum_hub")])
add("circlip_DIN471_20", ytube(27, 19, 601, 602.2, CX, CZ).cut(box(CX - 3, CX + 3, 595, 610, CZ - 15, CZ)), "스프링강", "표준품 DIN 471 Ø20", 17, kind="cots")
step(18, "벨트 걸기 (유연 부품, 경로 검사 제외)", (0, 0, 0), 0)
tb = 4.0   # 12-25 QA: 실제 4PJ 두께 약 4 mm (2.4 는 리브 없는 값)
bpts, blen, bwraps = loop([((CX, CZ), R_DR + tb / 2 + 0.15), (IDL, -(25 + tb / 2 + 0.15)), (MOT, 7.5 + tb / 2 + 0.15)], n_arc=240)
band = Polygon(bpts).exterior.buffer(tb / 2, join_style=2)
bw = cq.Workplane("XZ", origin=(0, BELT_Y[0], 0)).polyline(list(band.exterior.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0])).val()
for ii in band.interiors:
    bw = bw.cut(cq.Workplane("XZ", origin=(0, BELT_Y[0] - 1, 0)).polyline(list(ii.coords)).close().extrude(-(BELT_Y[1] - BELT_Y[0] + 2)).val())
add("drum_belt", bw, "EPDM 폴리V", f"표준품 4PJ {round(blen / 5) * 5}", 18, kind="cots")

# ====================================================================== M3 냉매 배관
module("M3")
step(10, "냉매 배관 경납 (현장, 경로 검사 제외)", (0, 0, 0), 0)
TOPZ = 256.0
DIS0 = (CMP[0], CMP[1] + 15)
DIS_X = 585.0   # 12-25 생산기술·QA: 토출관 y 방향 구간을 x473 (아이들러→드럼 벨트 바로 옆) 에서 x585 (벨트 고리 바깥, 벨트에서 약 80 mm) 로
add("pipe_discharge", pipe([(DIS0[0], DIS0[1], 248.0), (DIS0[0], DIS0[1], 300), (DIS_X, DIS0[1], 300), (DIS_X, AUX_IN[1], 300), (AUX_IN[0], AUX_IN[1], 300), (AUX_IN[0], AUX_IN[1], 240)], 6.35, 4.75),
    "Cu Ø6.35x0.8", "토출관 (압축기 -> 보조 응축기 = 과열 제거기)", 10)
add("pipe_suction", pipe([(EV_OUT[0], EV_OUT[1], TOPZ), (EV_OUT[0], EV_OUT[1], 286), (CMP[0], EV_OUT[1], 286), (CMP[0], 190, 286), (CMP[0], 190, 225)], 9.52, 7.92),
    "Cu Ø9.52x0.8", "흡입관 (증발기 -> 어큐뮬레이터)", 10)
add("pipe_aux_out", pipe([(AUX_OUT[0], AUX_OUT[1], 240), (AUX_OUT[0], AUX_OUT[1], 268), (588, AUX_OUT[1], 268), (588, CO_IN[1], 268), (CO_IN[0], CO_IN[1], 268), (CO_IN[0], CO_IN[1], TOPZ)], 6.35, 4.75),
    "Cu Ø6.35x0.8", "보조 응축기 -> 응축기 뒤 열 (Ø5 꼭지에 축관 경납)", 10)
add("pipe_liquid", pipe([(CO_OUT[0], CO_OUT[1], TOPZ), (CO_OUT[0], CO_OUT[1], 276), (560, CO_OUT[1], 276), (560, CO_OUT[1], 296), (560, 255, 296)], 4.76, 3.26),
    "Cu Ø4.76x0.75", "액관 (응축기 -> 드라이어, 가는 관으로 냉매량 줄임)", 10)
add("filter_drier", cyl_axis(19, (560, 350, 296), (560, 255, 296)), "-", "표준품 필터 드라이어 15 g (분자체 XH-9, 앞쪽 y255 로 들어와 뒤쪽 y350 으로 나감)", 10, kind="cots")
add("capillary_tube", pipe([(560, 350, 296), (560, 355, 296), (520, 355, 290), (455, 355, 288), (455, EV_IN[1], 288), (EV_IN[0], EV_IN[1], 288), (EV_IN[0], EV_IN[1], TOPZ)], 2.0),
    "Cu Ø2.0/1.4", "모세관 안지름 1.4 x 1.8 m (12-24 7 cc 인버터 45/55 Hz 재정합, 과열도 6.9~11.9 K. 남는 길이는 코일로 감음)", 10)
add("hp_switch", union(xcyl(20, DIS_X - 30, DIS_X - 3.2, 530, 300)), "-", "표준품 고압 스위치 26 bar 개방 (자동 복귀 아님), 밀폐형 접점 (IEC 60079-15 nC, R290 점화원 방지)", 10, kind="cots")
add("service_port", zcyl(10, 290.8, 310, 505, EV_OUT[1]), "-", "표준품 슈레더 서비스 밸브 (R290 전용 나사)", 10, kind="cots")
for k, (p, nm) in enumerate([((DIS0[0] + 3.2 + 3, DIS0[1], 257), "ntc_discharge"), ((CO_OUT[0] - 3.2 - 3, CO_OUT[1], 270), "ntc_cond_out"),
                              ((EV_IN[0] - 3.5 - 3, EV_IN[1], 258), "ntc_evap_in"), ((EV_OUT[0] - 4.76 - 3, EV_OUT[1], 270), "ntc_suction")]):
    add(nm, zcyl(6, p[2] - 8, p[2] + 8, p[0], p[1]), "-", "표준품 NTC 10k 파이프 클립형" + (". 12-25 서비스·QA: 응축기 출구 관 -> 응축기 중간 패스 (14번째 리턴 벤드 근처, 두 상 구간) 로 옮김, 공급사 도면에 위치 표시. CAD 위치는 아직 출구 관 자리. 출구 관보다 약 1.5~2 K 높게 읽음 (문턱 60/64/67 °C 그대로)" if nm == "ntc_cond_out" else ""), 10, kind="cots")

# ====================================================================== M4 송풍·공기 경로
# QA 12-23: 토출관 1차 모드 70.3 Hz (인버터 운전 대역 안) -> 가운데에 고무 라이닝 P 클립 1개로 194 Hz. 압축기 쪽 끝은 고정하지 않음 (정적 응력)
step(10.5, "토출관 P 클립 (밀봉 모듈 내려놓은 뒤 관에 감아 닫고 받침판 윗변에 나사 1개. 유연 부품이라 경로 검사 제외)", (0, 0, 0), 0)
PCLIP_Y = (300.0, 480.0)   # 12-25 QA 모달: 클립 2개 -> 1차 164.7 Hz (1배 35~55, 2배 70~110 Hz 모두 벗어남). 하나 (y420, 119 Hz) 는 2 x 55 Hz 위 8 % 뿐이라 QA 선호 2개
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
fr = fr.cut(box(0, 600, 0, 640, 0, 21.2))
add("fan_housing_rear", fr.clean(), PPT, MOLD + " (로그 나선 스크롤 + 확산부, 두께 3)", 8,
    note=f"혀 반지름 {R_T:.0f}, 나선 계수 {K_SP:.4f} ({math.degrees(math.atan(K_SP)):.1f}°), 목 {FAN_OUT[1]-FAN_OUT[0]:.0f} x 80")
fpl = OUTER.union(unary_union([Point(x, z).buffer(7) for (x, z) in FAN_BOSS]))
ff = prism_xz(fpl, FY[0], FY[1]).cut(ycyl(118, FY[0] - 1, FY[1] + 1, FX, FZ)).fuse(ytube(134, 118, FY[1], FY[1] + 2.0, FX, FZ))
ff = ff.cut(box(0, 600, 0, 640, 0, 23.5))   # 바닥판과 2.3 mm (열팽창 여유)
add("fan_housing_front", ff.clean(), PPT, MOLD + " (흡입 벨마우스 일체)", 8)
imp = union(ytube(170, 122, FY[2], FY[2] + 2, FX, FZ), ycyl(170, FY[3] - 4.5, FY[3] - 3, FX, FZ), ytube(84, 78, 596, FY[3] - 3, FX, FZ))
imp = imp.cut(ycyl(44, FY[3] - 6, FY[3], FX, FZ))
for k in range(36):
    th = 2 * math.pi * k / 36
    bl = (cq.Workplane("XY").box(17, FY[3] - 4.5 - FY[2] - 2, 1.2).val()
          .rotate(V(0, 0, 0), V(0, 1, 0), -math.degrees(th) - 35)
          .translate(V(FX + 76.5 * math.cos(th), (FY[2] + 2 + FY[3] - 4.5) / 2, FZ + 76.5 * math.sin(th))))
    imp = imp.fuse(bl)
imp = imp.cut(ytube(300, 170, FY[2] - 1, FY[3] + 1, FX, FZ))
add("fan_impeller_FC170x80", imp.clean(), "PP-G20", MOLD + ", 전곡형 36날 Ø170 x 80, 정적 밸런싱 G6.3. 12-22 구매: 모터 공급사가 외장 로터에 장착·밸런싱까지 해서 모터+임펠러 묶음으로 납품", 8)
add("fan_motor_extrotor", union(ycyl(78, 596, FY[3] - 4.5, FX, FZ), ycyl(80, 630.0, FY[4] - 3, FX, FZ), ycyl(30, FY[3] - 4.5, 630, FX, FZ)),
    "-", "표준품 외장 로터 BLDC 310 V 120 W (센서리스, 외장 드라이버)", 8, kind="cots", mass_kg=0.9)
add("fan_inlet_gasket", ytube(134, 118, MOD["y1"], FY[0], FX, FZ), "EPDM 스펀지", "타발 링", 8)

step(15, "뒤 덕트 (환형 플레넘 + 세움관, 뒤에서)", (0, -1, 0), 120)
d_o = union(ytube(506, 115.5, RISER[2], RISER[3], CX, CZ), box(RISER[0], RISER[1], RISER[2], RISER[3], DIFF_TOP[2] + 3, 330),
            ytube(544, 494, 576, RISER[2], CX, CZ))
d_i = union(ytube(500, 121.5, 575, RISER[3] - 3, CX, CZ), box(RISER[0] + 3, RISER[1] - 3, RISER[2] + 3, RISER[3] - 3, DIFF_TOP[2], 330.5))
duct = d_o.cut(d_i).cut(ycyl(12, 620, 640, 420, 420))   # NTC 는 고무 그로밋으로 (덕트 열팽창 1.6 mm 흡수)
for k in range(2):   # 세움관 위 꺾임 안내 날개 2장 (K 0.9 -> 0.3)
    x0v = RISER[0] + 3 + (RISER[1] - RISER[0] - 6) * (k + 1) / 3
    duct = duct.fuse(box(x0v - 0.75, x0v + 0.75, RISER[2] + 3, RISER[3] - 3, 262, 300))
add("rear_duct", duct.clean(), PPT + " 내열 등급 (열팽창: PP 1.5e-4 -> 8e-5)", MOLD + " 2분할 + 진동 용착 (QA 12-23 북미: 드럼 인접 구역 V-0 등급 또는 금속 라이너), 뒤 칸막이에 EPDM 스펀지 가스켓 (공칭 압축 2.0 mm, 휨 1.06 mm 흡수)", 15,
    note=f"세움관 {RISER[1]-RISER[0]-6:.0f} x {RISER[3]-RISER[2]-6:.0f} mm")

# 12-24 성능·구매 합의: 뒤 덕트·세움관 5 mm 난연 PE 폼 (가중 −0.079 kWh, sim2 UA_duct 3 -> 1 W/K). 칸막이 쪽 (y578 앞면) 은 안 붙임.
foam = ytube(518, 508, RISER[2] + 2, RISER[3] - 2, CX, CZ).cut(box(RISER[0] - 6, RISER[1] + 6, RISER[2], RISER[3], 0, CZ))
foam = foam.fuse(box(RISER[0] - 6, RISER[0] - 1, RISER[2] + 2, RISER[3] - 2, DIFF_TOP[2] + 6, CZ - 0.0))
foam = foam.fuse(box(RISER[1] + 1, RISER[1] + 6, RISER[2] + 2, RISER[3] - 2, DIFF_TOP[2] + 6, CZ - 0.0))
foam = foam.cut(ycyl(508, RISER[2], RISER[3], CX, CZ))
foam = foam.fuse(ytube(506, 140, RISER[3], RISER[3] + 3.0, CX, CZ)).fuse(box(RISER[0], RISER[1], RISER[3], RISER[3] + 3.0, DIFF_TOP[2] + 6, CZ)).cut(ycyl(140, RISER[3], RISER[3] + 4, CX, CZ))   # 12-24 성능 의견: 뒤판 쪽 4 mm 틈에 3 mm 폼 (뒤판과 1 mm)
add("rear_duct_foam", foam.clean(), "난연 PE 폼 5 mm (UL 94 HF-1 이상, 사용 80 °C)", "타발 + 아크릴 점착, 덕트 공급사 선부착", 15,
    note="플레넘 둘레 + 세움관 양옆 5 mm, 뒤판 쪽 면은 3 mm (뒤판까지 틈 4 mm, 1 mm 남김, 베어링 하우징 둘레 Ø140 피함). sim2 덕트 공기 최고 47 °C. 구매 추정 약 1.0 $")

step(19.1, "린트 하우징 (앞 칸막이 묶음과 함께)", (0, 1, 0), 300, bench=True)
lh = hollow_box(LINT[0], LINT[1], 61.5, 91, 252, 352, 2.5, open_faces=("z0", "z1"))
# 12-25 L3 (성능 권고, QA 선호): 막힌 벽 드럼 쪽 면을 드럼 입 테와 같은 면 (y91) 으로, 벽 y87~91
#   입구 r246 (다리 띠 홈 안벽 r251 과 5 mm 살), 드럼 쪽 가장자리 R3 / 뒤 R0.8 은 벽판만 따로 둥글려 합침
_IN = box(LINT[0] + 2.5, LINT[1] - 2.5, 83.5, 91, 252, 352)
_wp = box(LINT[0] + 2.5, LINT[1] - 2.5, 87, 91, 252, 352).cut(box(LINT[0] + 7, LINT[1] - 7, 86, 92, 258, 345).intersect(ycyl(492, 80, 100, CX, CZ)))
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
lh = lh.cut(ytube(531, 502, 85, 91.2, CX, CZ).intersect(box(LINT[0] + 2.5, LINT[1] - 2.5, 80, 92, 250, 380)))   # 다리 띠 예압 홈 r251~265.5, y85~91
for _xa, _xb in ((LINT[0] - 0.1, LINT[0] + 2.6), (LINT[1] - 2.6, LINT[1] + 0.1)):   # 12-25 생산기술: 옆벽 위 다리 띠 끝 자리도 y88 까지 낮춤 (드럼 2.4 mm 밀림 때 끝 걸림 방지, 열린 옆면은 치마가 덮음)
    lh = lh.cut(ytube(531, 502, 88, 91.2, CX, CZ).intersect(box(_xa, _xb, 80, 92, 250, 380)))
for (x, z) in LINT_SCR:
    lh = lh.fuse(box(min(x, LINT[0]) - 6 if x < CX else LINT[1], max(x, LINT[1]) + 6 if x > CX else LINT[0], 61.5, 64, z - 8, z + 8))
for _ye, _s in ((61.5, 1), (91.0, -1)):   # 12-25 생산기술: 모듈 덮개 위를 틈 0 으로 미끄러지는 아래 모서리 양끝에 유도 경사 1 x 8 mm (모든 합치기 뒤에 깎음)
    _w = cq.Workplane("YZ", origin=(LINT[0] - 1, 0, 0)).polyline([(_ye, 251.9), (_ye + _s * 8, 251.9), (_ye, 253.0)]).close().extrude(LINT[1] - LINT[0] + 2).val()
    lh = lh.cut(_w)
add("lint_bridge_spring", ytube(529, 504, 85.5, 91, CX, CZ).intersect(box(LINT[0] + 3, LINT[1] - 3, 80, 92, 250, 380)), "STS 17-7PH 0.2 mm 손가락 띠 (자리 표시)", "12-25 L2: 다리 띠 예압. 손가락 3~4개 (앞 링과 같은 폭 8 길이 30), 합 약 0.4 N/mm, 공칭 2.6 N, 눌림 6.3 mm. 앞 링 282° 는 약 7 N 으로 줄여 앞 실 합 약 9.6 N (가장 조일 때 15 N 아래). 다리 띠 + 스프링 + 치마는 린트 하우징 공급사 일체 부착", 19)
add("lint_felt_bridge", ytube(530, 503, 91, 94.5, CX, CZ).intersect(box(LINT[0], LINT[1], 90, 96, 250, 380)), "내열 아라미드 펠트", "12-25 L3: 하우징 홈 (r251~265.5, y85~91) 안, 띠 폭 r251.5~265 (앞 펠트보다 안쪽 1.5 mm 좁음) 손가락 띠 위에 떠서 움직임. 양 끝은 앞 펠트 끝 (x150, x450) 과 맞대기 (틈 0), 실리콘 치마가 두 이음매를 20 mm 이상 덮음 (앞 펠트·하우징 공급사가 달라 이음매는 조립 때 맞춰짐, 누설 시험에서 두 이음매 따로). 12-25 QA: 앞 펠트 링의 아래 78° (린트 하우징 자리) 를 잇는 다리 띠. 하우징 뒷벽 (r250~265 막힌 벽) 에 점착, 드럼 앞 테에 접촉. 끝은 앞 펠트 끝과 맞대기, 하우징 옆벽 바깥 16 mm 자리도 이제 앞 펠트가 채움 (오른쪽은 드럼 출구·화재 NTC 자리 y68~80 만 홈). 예압 없음 (닿기만). QA 시험: 다리 띠만의 누설을 50·150 Pa, 공칭과 가장 느슨한 틈 (+1.4 mm, 마모 +1 mm) 에서. 열리면 스프링 손가락이나 폼 패드로 가벼운 예압 추가", 19)
add("lint_reed_switch", box(144.5, LINT[0], 72, 80, 290, 305), "-", "표준품 오버몰드 밀폐 리드 스위치 (B접점: 자석 있으면 열림, 선 끊김은 필터 꽂힘으로 읽혀 경고·제한 쪽으로 고장), 70 °C·습기·린트용, 2선 약 0.6 m 주 PCB 로. 12-25 QA (나), 구매 어림 대당 약 0.65 $ (자석·배선·조립 포함)", 19, kind="cots")
add("lint_housing", lh.clean(), "PP", MOLD, 19, note="QA 12-23 북미 화재 봉쇄: 드럼 인접 구역 -> 북미 변형 PP V-0 등급 (린트 필터 프레임 포함). 12-25 L3 (패키지 20:1x UTC): 막힌 벽 드럼 쪽 면은 드럼 입 테와 같은 면 (y91, 단차 0), 입구 r246 (약 13,250 mm², 홈 안벽과 살 5 mm 남기려고 r249 에서 줄임), 창 가장자리 " + WIN_R + ", 벽 뒤 다리 띠 예압 홈 r251~265.5 y85~91 (펠트가 덮음), 홈 둘레 벽 뒤는 45° 원뿔, 필터 망면까지 퍼짐 공간 7.5 mm (창 안), 띠 아래는 4 mm. L2 (45° 원뿔 목) 는 목이 좁아 +0.005~0.007 kWh 라 버림")
add("moisture_bars", union(box(240, 280, 88.6, 90.6, 300, 306), box(320, 360, 88.6, 90.6, 300, 306)), "STS304", "프레스 (전극 2개)", 19)
step(23, "린트필터 (문 입구 가운데로 넣어 슬롯에 아래로)", (0, 0, -1), 200, pre=((0, 1, 0), 80))
lf = hollow_box(LINT[0] + 3.5, LINT[1] - 3.5, 64.5, 79.5, 262, 338, 2, open_faces=("z1",))   # 12-25 L3: 뒤 망면 y79.5 (벽 y87 까지 퍼짐 공간 7.5 mm), 깊이 15 mm, 속 부피 약 330 cm³
lf = lf.fuse(box(280, 320, 64.5, 79.5, 336, 350).cut(box(282, 318, 66.5, 77.5, 335, 347)))
_lip = cq.Workplane("YZ", origin=(LINT[0] + 3.5, 0, 0)).polyline([(79.5, 262), (83.2, 262), (83.2, 265.7)]).close().extrude(LINT[1] - LINT[0] - 7).val()
lf = lf.fuse(_lip)   # 아래 립 45°: 퍼짐 공간 아래를 막고, 내려온 린트를 망면 쪽으로 미끄러뜨려 필터와 같이 나옴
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
    "-", "표준품 응축수 펌프 DC 24 V 12 W (전 세계 공통, 주 PCB 24 V 공급), 플로트 스위치 밀폐 리드형 (R290 점화원 방지), 양정 1.2 m, 섬프 플로트 스위치 포함. 흡입구 z30 (긴 흡입 몸통, 섬프 바닥과 틈 5.3 mm, 옆 슬롯 컵 거름망으로 린트·침전물 막힘 방지), 정지 수위 z34 (모듈 바닥 z36 아래라 증발기 밑에 물이 고이지 않음, QA 12-20)", 11, kind="cots")
step(20, "물 호스 (펌프 -> 물통 하우징, 넘침 -> 섬프, 경로 검사 제외)", (0, 0, 0), 0)
add("hose_fill", pipe([(125, 340, 105), (125, 340, 120), (11, 340, 120), (11, 340, 843), (11, 440, 843), (80, 440, 843)], 8, 5),
    "실리콘 Ø8/5", "물통 급수 호스 (약 1.2 m)", 20, kind="cots")
add("hose_overflow", pipe([(30, 470, 646), (30, 470, 640), (13, 470, 640), (13, 470, 100), (13, 370, 100), (112, 370, 100), (112, 370, 84)], 8, 5),
    "실리콘 Ø8/5", "넘침 귀환 호스 (끝은 섬프 물 위. 물봉은 섬프 흡입 압력 209~362 Pa 를 못 버텨 QA·성능·구매 합의로 뺌, 열린 호스 누설 0.18~0.24 %)", 20, kind="cots")
th = prism_xz(Polygon(tp(4)), 62, 484).cut(prism_xz(Polygon(tp(1)), 60, 482))
th = th.fuse(prism_xz(Polygon(tp(18)).difference(sbox(0, 766, 16.5, 900)), 61, 63).cut(prism_xz(Polygon(tp(1)), 60, 64)))
th = th.fuse(ztube(10, 5, 827, 839, 80, 440)).fuse(ztube(10, 5, 646, 659, 30, 470))   # 12-25 사용 검사: 관 이음 끝을 하우징 안쪽 면과 같게 (물통 미끄럼 틈 1 mm 안으로 튀어나와 있었음)
add("tank_housing", th.clean(), "PP", MOLD + " (레일 + 넘침 배출, 리드 스위치 자리)", 19)
step(24, "물통 서랍 (앞에서)", (0, 1, 0), 430)
tank = prism_xz(Polygon(tp(0)), 50, 470).cut(prism_xz(Polygon(tp(-2)), 52, 468))
_tkf = sbox(TANK_X0, 660, TANK_X1, 826).difference(Point(CX, CZ).buffer(217, 256))   # 12-25 디자인 부서: 서랍 앞 모서리를 문과 같은 중심 R217 호로 (문 닫힌 채 빠짐)
tank = tank.fuse(prism_xz(_tkf, 4, 50).cut(box(TANK_X0 + 20, TANK_X1 - 20, 3, 30, 790, 815)))
add("water_tank", tank.clean(), "PP 투명", "블로우 + 손잡이 사출 (자석 플로트)", 24)

# ====================================================================== M6 도어·조작부
HX0 = 75.0   # 왼쪽 경첩 기준 축 x (MX 로 거울)
module("M6")
for h, zc in enumerate(HINGE_Z):
    add(f"hinge_reinf_{h+1}", box(*MXR(40, 110), 0.8, 3.3, zc - 40, zc + 40), SPCC + " 2.5", PROG + " + 클린치 너트 M5 x4, 앞판에 스폿용접", 22)
    fl = union(box(*MXR(52, 98), -2.5, 0, zc - 30, zc + 30),
               ztube(14, 8.2, zc + 10, zc + 30, HX, HY), ztube(14, 8.2, zc - 30, zc - 10, HX, HY),
               box(HX - 6, HX + 6, HY, -2.5, zc + 10, zc + 30).cut(zcyl(8.2, zc, zc + 31, HX, HY)),
               box(HX - 6, HX + 6, HY, -2.5, zc - 30, zc - 10).cut(zcyl(8.2, zc - 31, zc, HX, HY)))
    add(f"hinge_frame_leaf_{h+1}", fl.clean(), SPCC + " 2.5 (아연 니켈 도금)", PROG + " (관절은 판에서 이어진 컬링 + 브리지)", 22,
        note="서버 해석 지적 반영: 관절-판 연결, 경첩 2개로 모멘트를 짝힘으로")
add("door_catch", box(*MXR(495, 560), 0.8, 22, 500, 560).cut(box(*MXR(498, 557), 3.8, 23, 503, 557)).cut(box(*MXR(504, 520), 0, 4, 520, 540)), "PA66", MOLD + " (볼 디텐트: 밖에서 25~40 N, 안에서 60 N 이하로 열림, 어린이 갇힘 70 N 기준. 문 열림 감지 1 s 안에 드럼 BLDC 제동 정지)", 22)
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
add("controller_pcb", box(245, 565, -8, -6.4, 776, 818), "FR4 1.6", "표시부 (LCD 드라이버·버튼·로터리 엔코더, 주 PCB 의 RL78/G23 과 UART). 전장 12-24: ESP32-S3 는 화면·Wi-Fi 전용 (안전 기능 없음), 주 PCB 의 RL78/G23 과 UART (강화 절연 옵토 2개). 건조 제어 hp_ctrl.c 는 RL78/G23 에서 실행 (아래 변 774 -> 776: 조작 패널 나사 보스 z772 와 틈 1 mm)", 22)
import math as _m
_t = _m.tan(_m.radians(0.6))
_kout = cq.Solid.makeCone(21 - 18 * _t, 21, 18, cq.Vector(300, -30, 797), cq.Vector(0, 1, 0))
_kin = cq.Solid.makeCone(18.8, 18.8 + 16.1 * _t, 16.1, cq.Vector(300, -27.9, 797), cq.Vector(0, 1, 0))
add("knob", union(_fil(_kout, 1.5).cut(_kin), ytube(9.7, 6.1, -27.9, -13.2, 300, 797)), "ABS + 크롬 도금", MOLD + " (윗판·치마 벽 2.1~2.2 균일, 바깥 모서리 R1.5, 치마 안팎 구배 0.6° (QA 12-22: 구배 0 이면 취출 자국이 크롬에 보임), 허브 관 벽 1.8: QA 12-22 크롬 A면 싱크 비 1.3 이하, 축 구멍 Ø6.1 D컷)", 22)
for i, (x, z) in enumerate(BTN):
    add(f"button_cap_{i+1}", box(x - 6.5, x + 6.5, -13, -8, z - 4.5, z + 4.5).cut(box(x - 5, x + 5, -11.5, -7.9, z - 3, z + 3)), "PC", MOLD + " (속 빈 캡, 벽 1.5)", 22)
add("display_lens", box(470, 548, -12.5, -9, 778, 816), "PMMA", MOLD + " (하드코팅)", 22)

step(26, "문 묶음 (바깥 커버·안쪽 볼·가스켓·경첩 날개). 12-22 구매: 공급사 완성품 납품 (금형 우리 소유, 문 외판 색 ΔE 1.0 이하 공급사 책임), 라인은 앞에서 걸고 경첩 핀만", (0, 1, 0), 150, bench=True)
do = union(ycyl(420, -30, -27.2, CX, CZ), ytube(420, 414.4, -27.2, -8, CX, CZ))   # QA 12-22 A면 비 1.3: 판·테두리 벽 3.0 -> 2.8 균일 (1.42 는 45° 방향 복셀 계단 효과가 섞인 값, 실제 3.0/2.8 = 1.07)
for zc in HINGE_Z:
    do = do.cut(box(*MXR(98, 132), -24.5, -21, zc - 10.5, zc + 10.5))
    for x in (130, 150):
        do = do.fuse(ytube(8.0, 3.3, -27.2, -24, MX(x), zc))
for k in range(8):
    a = math.radians(45 * k)
    do = do.fuse(ytube(7.5, 2.9, -27.2, -8, CX + 183 * math.cos(a), CZ + 183 * math.sin(a)))   # 속 빈 보스 (7.6 mm 기공 -> 벽 2.3, M3.5 파일럿 2.9)
do = do.fuse(box(*MXR(508.5, 512), -10, 12, 526, 534))      # 래치 훅 (8 -> 3.5 mm, 기공 방지; 굽힘은 해석 대상)
add("door_outer", do.clean(), "ABS + 도장 (래치 훅 일체)", MOLD, 26)
bowl = union(ytube(350, 346, -8, 36, CX, CZ), ycyl(350, 33, 36, CX, CZ), ytube(414, 346, -8, -5, CX, CZ))
add("door_inner_bowl", bowl.clean(), "PC 투명", MOLD, 26, sub=1, note="QA 12-23 북미 UL 2158 화재 봉쇄: PC 는 약 145 °C 에서 물러 문이 열릴 수 있음 -> 북미 변형은 강화유리 안쪽 문 (같은 바깥 치수, 원가 구매 확인), 화재 시험으로 확정")
add("door_gasket", ytube(410, 384, -4, 0, CX, CZ), "실리콘", "압출 속 빈 벌브 링 (자유 6, 공칭 압축 2.5 mm: 서버 휨 문 볼 플랜지 0.69 mm 흡수)", 26, sub=1)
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
add("ebox", hollow_box(x0, x1, y0, y1, z0, z1, 1.0, open_faces=("z1",)).cut(box(28, 128, y0 - 1, y0 + 2, 46, 72)).cut(ycyl(16, y1 - 2, y1 + 1, 40, 60)).cut(ycyl(12, y0 - 1, y0 + 2, 100, 37.5)).cut(box(132.5, 137, 261, 279, 21, 24.7)),   # 12-26: 모듈 아래 발 (x133~136, y262~278) 자리 따냄
    SECC + " 1.0", LASER + " + 모서리 스폿용접 (전선 구멍 부싱)", 11.5)
step(11.6, "전기함 덮개", (0, 0, -1), 100)
add("ebox_lid", union(box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, z1, z1 + 1).cut(zcyl(14, z1 - 1, z1 + 2, 30, 50)), box(x0 - 1, x0, y0 - 1, y1 + 1, 130, z1 + 1), box(x1, x1 + 1, y0 - 1, y1 + 1, 130, z1 + 1)),
    SECC + " 1.0", LASER, 11.6)
add("pcb_standoffs", cq.Compound.makeCompound([zcyl(6, 22.2, 31.2, x, y) for (x, y) in PCB_SO]),
    "황동", "표준품 M3 육각 스탠드오프 9 mm x6", 11.5, kind="cots")
# 전장·QA 12-24: 폭 100 (x) x 길이 60 (y, 공기 흐름) x 핀 25, 핀 24장 1.0 t / 틈 3.1 (보풀 3 mm 이상), 720 cm2, 3 CFM 0.68 K/W, dp 1.7 Pa
IPM_TOP = 32.8 + 12.0   # 12-26 전장: 방열판 밑면 = IPM 윗면 (기판 윗면 + 12 mm, SDIP2B-26L 몸통 3.5 + 다리 받침 높이 잠정, 데이터시트 도면으로 확정, 차이는 방열 패드 0.5~1 mm)
hs = box(28, 128, 70, 130, IPM_TOP, IPM_TOP + 3)
for _k in range(24):
    _x = 28.4 + _k * (99.2 / 23.0) - 0.5
    hs = hs.fuse(box(_x, _x + 1.0, 70, 130, IPM_TOP + 3, IPM_TOP + 28))
add("ipm_heatsink", hs, "AL6063", "압출 핀 방열판 100x60x28 (핀 24장 1.0 t, 틈 3.1 mm 이상: 보풀). IPM 윗면을 방열 그리스로 붙이고 IPM 핀은 PCB 에 납땜, 방열판은 PCB 에 M3 스탠드오프 2개 (작업대 PCB 묶음). QA 12-24 재해석: 열 부하 41 W (98 V / 750 W), 방열판 통과 3 CFM 에서 0.68 K/W (목표 0.74), IPM 케이스 캐비닛 45 °C 에서 약 86 °C (QA 12-24: 바닥 열 퍼짐 0.15~0.19 K/W 포함, 스카이빙 24 x 1.0 은 0.72 K/W). 압출 대안은 22 x 1.3 + 4 CFM 또는 20 x 1.5 + 5 CFM 일 때만 허용. 시제품: 팬 곡선 동작점, 팬 고장, 보풀·먼지 노출, 35 °C 열전대 시험", 11.5, kind="cots")
# 40 mm 팬 (축 y) -> 40x40 에서 100x25 로 넓어지는 짧은 덕트 -> 방열판 입구 (y130), 출구 y70 -> 전기함 앞벽 루버
_dz = IPM_TOP - 60.0
fd = union(box(26, 130, 130, 152, 58 + _dz, 90 + _dz).cut(box(28, 128, 129, 153, 60 + _dz, 88 + _dz)))
add("ipm_fan_duct", fd, "PP", MOLD + " (팬 40x40 -> 방열판 입구 100x25 확산 덕트, 모델은 직선 상자)", 11.5)
add("ipm_fan", box(58, 98, 152, 162, 54 + _dz, 94 + _dz).cut(ycyl(36, 151, 163, 78, 74 + _dz)).fuse(ycyl(14, 152, 162, 78, 74 + _dz)), "-", "표준품 DC 24 V 40x40x10 볼 베어링 PWM 속도 조절 팬 (4선), 50 °C L10 40,000 h. 방열판 통과 3 CFM 이상 (덕트·방열판 압력 손실 포함 동작점 확인). 속도 규칙 (칩 12-24, QA 값 역산 추정): 입력 198 V 이상이고 IPM 케이스 75 °C 미만이면 감속 (1.5 CFM 아래로는 안 내림, 약 0.6 W), 75 °C 이상이거나 198 V 미만이면 전속 3 CFM. 0.6 W 에서 1.5 CFM 이상 통과는 공급사 팬 곡선으로 확인. 원가 절감 후보 (12-24 기록만): 압출 22 x 1.3 + 40x20 팬 4 CFM, 대당 약 -0.45 $, 팬 1.5 W 이하·QA 소음·수명 인정 조건. 흡입은 전기함 덮개 통풍구 (캐비닛 앞 왼쪽 위 공기, 린트 필터·문 쪽 아님)", 11.5, kind="cots")
add("main_pcb", box(24, 132, 44, 286, 31.2, 32.8), "FR4 1.6", "주 제어 (전장 12-24: RL78/G23 은 건조 제어·안전 (hp_ctrl.c), RX26T 는 압축기·송풍기·드럼 모터 3개 구동, 모터 DC 버스 385 V. 하드웨어 차단: 문 스위치·고압 스위치·화재 NTC 비교기가 IPM 게이트 구동 15 V 를 직접 끊음 (소프트웨어 무관, IEC 60335-1 부속서 R 대응). 전 세계 공통: 입력 100~240 V 50/60 Hz, PFC + DC 버스 → 드럼 BLDC 드라이버·24 V 보조 전원 (펌프·보조 팬·센서). 북미 115 V 변형 (12-23 구매 권장 출시안 115 V 60 Hz + 220 V 60 Hz): 압축기와 드럼 모터 기동을 3 s 어긋나게 (115 V 압축기 기동 전류 약 25~30 A 가정과 드럼 기동이 겹치지 않게, 15 A 회로), 접지 누설 0.5 mA 이하 (UL 코드 연결 기기 기준, GFCI 콘센트 오동작 방지) 가 되도록 EMI Y 커패시터 합계 제한, 운전 약 650 W 6 A. 화재 규칙 (QA 12-23, 전 세계 공통): 드럼 출구 온도 90 °C 초과 시 송풍기·드럼·압축기·보조 팬 전부 정지하고 재기동 잠금 (서비스 리셋). 98 V (115 V 의 85 %) 에서 기동 보증. 조작 잠금 (어린이) 기능. 제어 규칙 (성능 12-22): 소프트웨어 고압 제한 24 bar (응축 약 67 °C) 넘으면 압축기 정지, 압력 내려가면 3분 뒤 자동 재기동 (26 bar 수동 복귀 스위치는 마지막 안전장치), 정격 실내 5~35 °C. 압축기 인버터 (IPM 600 V 15 A, 센서리스 FOC, 방열판 전체 열 (IPM·정류·PFC) 98 V 입력에서 최대 약 41 W 를 핀 방열판 + 40 mm 팬으로 강제 공랭 (전기함 오른쪽 벽 루버로 배출)) 로 압축기 릴레이 삭제 (R290 점화원 접점 하나 줄어듦). 기동은 소프트 스타트라 기동 전류 문제 없음. 드럼 역회전 릴레이 삭제 (BLDC 가 전자식으로 역회전))", 11.5)
add("pcb_components", union(box(45, 85, 88, 112, 32.8, IPM_TOP),                 # 압축기 IPM (윗면이 방열판에 닿음), 송풍·드럼 IPM 2개도 방열판 밑 (낮은 부품)
                            box(33, 77, 172, 216, 32.8, 66), box(84, 124, 172, 214, 32.8, 80),   # PFC 인덕터 약 42x42, 버스 콘덴서 Ø35 x2
                            box(33, 73, 224, 252, 32.8, 58), box(84, 124, 222, 254, 32.8, 50),   # 보조 전원 변압기, 커넥터·절연 띠
                            box(38, 118, 256, 284, 32.8, 62)),                                 # 기판 위 EMI 필터 (초크·X/Y 콘덴서, 12-26 전장·구매: 별도 모듈 3.1 $ -> 기판, −1.0~1.5 $)
    "-", "IPM·PFC·전해 콘덴서·EMI (부피 표현, 압축기 릴레이 없음, IPM 방열은 ipm_heatsink). 12-26 전장: 기판 108 x 242 = 261 cm² (필요 약 180~210 + EMI 30~40)", 11.5, kind="cots")
# 12-26: EMI 필터 별도 모듈 삭제 -> 주 기판 위 (pcb_components)
step(21, "전선 다발·전원선 (유연 부품, 경로 검사 제외)", (0, 0, 0), 0)
add("harness_ui", pipe([(30, 50, 151), (30, 50, 170), (12, 28, 170), (12, 28, 838), (250, 28, 838), (250, 28, 800), (250, -6, 800)], 10),
    "-", "조작부 하네스 (8선 + 도어 스위치 2선)", 21, kind="cots")
add("harness_drive", pipe([(100, 40, 37.5), (100, 7, 37.5), (594, 7, 37.5), (594, 7, 60), (594, 600, 60)], 8),
    "-", "구동 하네스 (압축기·드럼 모터·팬·보조 팬·센서)", 21, kind="cots")
add("power_cord", pipe([(40, 290, 60), (40, 632, 60), (40, 652, 60)], 8), "-", "전원선 지역별 코드 세트 (EU·KR CEE 7/7, UK BS 1363, US·CA NEMA 5-15 3x16 AWG SJT, JP 2핀 + 접지선, AU AS/NZS 3112, CN GB 1002; 기기 쪽 스트레인 릴리프·뒤판 구멍 공통) 1.8 m", 21, kind="cots")
add("ntc_air_out", xcyl(6, LINT[1], LINT[1] + 12, 75, 320), "-", "표준품 NTC 10k (드럼 출구 공기)", 21, kind="cots")
add("ntc_fire", xcyl(6, LINT[1], LINT[1] + 12, 75, 336), "-", "표준품 NTC 10k 화재 전용 (전장 12-24: 제어용과 분리, 비교기로 90 °C 넘으면 IPM 15 V 와 드럼 모터 구동 전원을 하드웨어로 직접 차단, MCU 와 무관)", 21, kind="cots")
add("ntc_grommet", ytube(12, 6, 633, 636, 420, 420), "EPDM", "표준품 그로밋 (NTC 고정, 덕트 열팽창 흡수)", 21, kind="cots")
add("ntc_air_in", ycyl(6, 622, 636, 420, 420), "-", "표준품 NTC 10k (드럼 입구 공기)", 21, kind="cots")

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
TANK_VOL_L = TANK.buffer(-2).area * 416 / 1e6
META = dict(belt_length=blen, belt_wraps=bwraps, tank_gross_L=round(TANK_VOL_L, 2), drum_rear_holes=len(hp_),
            modules=MODULES)

if __name__ == "__main__":
    import time
    t0 = time.time()
    os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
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
