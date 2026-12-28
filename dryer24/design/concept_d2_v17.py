"""디자인 부서 외형 제안 D2. 실행: python concept_d2.py <hp2 STEP 폴더> <출력 폴더>. 좌표는 hp2 와 같음.
원칙: 가로선 2개(z 250, 655)와 원 1개. 문이 경첩·걸쇠·손잡이를 모두 가린다. 물통·필터 자리는 그대로."""
import os, sys, math, json
import cadquery as cq
SRC, OUT = sys.argv[1:3]
CX, CZ, RD = 300., 530., 240.
PX, PY = 525., -22.                      # 경첩 축. 문 가장자리 단면이 축에서 22 mm 안이면 몇 도를 열어도 앞판에 안 닿음
Z1, Z2, ZT, SK = 250., 655., 849., 3.    # 아래선, 위선, 위 끝, 덧판 두께
V = cq.Vector
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane().add(cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0)))
def cyl(r, y0, y1, x=CX, z=CZ): return cq.Workplane().add(cq.Solid.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0)))
def lathe(pts, x=CX, z=CZ):
    """pts: (반지름, y). 문 축(y) 둘레 회전체"""
    w = cq.Workplane("XY").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return w.translate((x, 0, z))
def smooth(pts, n=10):
    """모서리마다 (r, y, 라운드) 를 호로 잇는다"""
    out = []
    for i, (r, y, f) in enumerate(pts):
        if not f: out.append((r, y)); continue
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        la, lb = math.hypot(a[0] - r, a[1] - y), math.hypot(b[0] - r, b[1] - y)
        p, q = (r + (a[0] - r) * f / la, y + (a[1] - y) * f / la), (r + (b[0] - r) * f / lb, y + (b[1] - y) * f / lb)
        for k in range(n + 1):
            t = k / n; out.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * r + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * y + t * t * q[1]))
    return out
P = {}
# ---- 본체: 앞 세로 모서리 R8, 윗 모서리 R4 (강판 절곡 반지름)
b = box(0, 600, 0, 639.2, 20, 850).edges("|Z and <Y").fillet(8).faces(">Z").edges().fillet(4)
inner = box(.8, 599.2, .8, 645, 10, 849.2).edges("|Z and <Y").fillet(7.2).faces(">Z").edges().fillet(3.2)      # 바깥 R4 와 같은 중심: 없으면 윗 모서리에 틈이 생김
# 가운데 면은 3 mm 앞으로 찍어 내 위·아래 덧판과 한 면으로. 문 둘레만 R244 원으로 눌러 문이 원 안에 앉음
b = b.union(box(0, 600, -SK, 30, Z1 + .8, Z2 - .8).edges("|Z and <Y").fillet(8)).cut(cyl(RD + 4, -10, 0))
inner = inner.union(box(.8, 599.2, -SK + .8, 30, Z1 + 1.6, Z2 - 1.6).edges("|Z and <Y").fillet(7.2).cut(cyl(RD + 4.8, -10, .8)))
b = b.cut(inner).cut(cyl(190, -1, 3)).cut(box(20, 147, -1, 3, 657, 830).cut(cyl(244, -2, 4))).cut(box(159, 441, -1, 3, 43, 244)).cut(box(226, 580, -1, 3, 782, 834)).cut(box(86, 94, -1, 3, 522, 538))
P["body"] = b
# ---- 위 덧판: 폭 전체, 두께 3. 문과 같은 중심의 호로 비워 문이 끼어든 것처럼. 왼쪽 147 mm 가 물통 서랍 앞
def skin(z0, z1):
    """본체 R8 모서리를 감싸는 3 mm 덧판. 옆 끝은 y 4.5 에서 끊어 얇은 날을 없앰"""
    return box(0, 600, -SK, 30, z0, z1).edges("|Z and <Y").fillet(8).cut(box(0, 600, 0, 60, z0 - 1, z1 + 1).edges("|Z and <Y").fillet(8)).intersect(box(-1, 601, -9, 4.5, z0, z1))
up = skin(Z2, ZT)
up = up.cut(cyl(RD + 4, -10, 10))
dr = up.intersect(box(0, 147, -20, 20, 600, 900)); ct = up.intersect(box(149, 600, -20, 20, 600, 900))
tank = cq.importers.importStep(f"{SRC}/water_tank.step").cut(box(20, 146, 3, 50.01, 659, 720).intersect(cyl(RD + 5, -20, 60)))
grip = box(30, 139, -5, 34, 806, 834).edges("|Y").fillet(6)       # 서랍 손잡이: 앞에서 파인 홈
dr = dr.union(tank).union(box(27, 142, 0, 36, 803, 830)).cut(grip)
P["drawer"] = dr
# ---- 조작부: 문 중심선 위에 다이얼. 화면과 버튼은 덧판과 같은 면
ZC = 810.
KN, PW, ST, OP = 300., 246., 566., (478., 505., 532.)
L = (346., 460., 789., 831.)      # 24 mm 숫자 3자리(약 50)와 그림 3열이 들어가는 폭
ct = ct.cut(cyl(27.2, -10, 10, KN, ZC)).cut(box(L[0], L[1], -10, 10, L[2], L[3]).edges("|Y").fillet(5))
for x, r in [(PW, 8.6), (ST, 14.6)] + [(o, 8.6) for o in OP]: ct = ct.cut(cyl(r, -10, 10, x, ZC))
P["control_skin"] = ct
P["display_lens"] = box(L[0] + .3, L[1] - .3, -SK, 0, L[2] + .3, L[3] - .3).edges("|Y").fillet(4.7)
def btn(x, r): return lathe(smooth([(0, -SK - .1, 0), (r * .6, -SK - .1, 0), (r, -SK - .7, .6), (r, 2, 0), (0, 2, 0)]), x, ZC)
P["button_power"], P["button_start"] = btn(PW, 8.2), btn(ST, 14.2)
for i, o in enumerate(OP): P[f"button_opt_{i+1}"] = btn(o, 8.2)
k = lathe(smooth([(0, -21, 0), (18, -21.2, 0), (22.8, -22.6, 1.4), (24.5, -20.5, 1.2), (25, -.8, 0), (0, -.8, 0)]), KN, ZC)
for i in range(90):
    a = 2 * math.pi * i / 90; k = k.cut(cyl(.55, -19.5, -4, KN + 25.1 * math.cos(a), ZC + 25.1 * math.sin(a)))
P["knob"] = k
P["knob_seat"] = lathe([(25.4, -2.2), (27.1, -2.9), (27.1, 0), (0, 0), (0, -.4), (25.4, -.4)], KN, ZC)
# 기판은 겉 판 뒷면(y 0)에서 4.5 mm 뒤. 난연(FR) 받침이 뒤와 둘레에서 잡고, 일반 ABS 겉 판은 접속부 3 mm 밖에 둠 (전장 요청)
P["controller_pcb"] = box(236, 578, 4.5, 6.1, 786, 832)
P["ui_carrier_fr"] = box(233.5, 579.5, 4.5, 11.1, 783.5, 833.7).cut(box(235.5, 578.4, 0, 9.1, 785.5, 832.5)).union(box(236, 578, 6.1, 9.2, 807, 811).cut(box(300, 500, 0, 20, 800, 820)))
# ---- 아래 덧판 (필터 카세트를 가리는 여닫이 판, 폭 전체). 윗변 안쪽으로 비스듬히 깎아 손끝으로 당김
kp = skin(34, Z1)
P["kick_flap"] = kp.cut(cq.Workplane("YZ").polyline([(-1.4, Z1 + 1), (3, Z1 + 1), (3, Z1 - 12)]).close().extrude(600))
# 판을 붙잡는 자석 Ø12 x 1.8 두 개: 판 뒤에 묻고 강판 본체에 바로 붙음
P["kick_flap"] = P["kick_flap"].cut(box(15, 585, -.5, 1, 45, 236).cut(cyl(9, -3, 3, 60, 228)).cut(cyl(9, -3, 3, 540, 228)))      # 살 2.5
for i, x in enumerate((60., 540.)):
    P[f"flap_magnet_{i+1}"] = cyl(6, -1.8, 0, x, 228); P["kick_flap"] = P["kick_flap"].cut(cyl(6.05, -1.85, 1, x, 228))
# ---- 문: 얼굴 전체가 얕은 돔 유리(가장자리는 뒤에서 검게 인쇄, 가운데 r165 는 비침) + 금속 테 + 먹색 뒤 고리.
# 뒤 고리는 원뿔로 좁아져 둘레 어디나 손끝이 들어감. 테의 앞 모따기가 빛을 받는 유일한 밝은 선
RG = 226.
# 평면 강화유리 3.2 (2026-12-27 사용자 결정). 앞면은 테 안쪽 턱(y -32.6)과 한 면, 가장자리 연마 C0.5. 돔일 때 가장 앞은 y -38, 지금은 테의 -35.9
GF = -32.6
RL, RW, RT = 225.5, 227.05, 222.      # 유리 지름 451 +0/-0.6, 테 안벽 227.05 ±0.3 (옆 틈 1.55, 가장 작은 테에서 1.25: ABS 테가 -40 도에서 유리보다 반지름 0.94 더 줄어듦), 앞 턱 안쪽 (유리를 3.5 덮음)
P["door_lens"] = lathe([(0, GF), (RL - .5, GF), (RL, GF + .5), (RL, GF + 2.7), (RL - .5, GF + 3.2), (0, GF + 3.2)])
P["door_trim"] = lathe(smooth([(RT, -33.1, 0), (RT, -34.3, .4), (RG + 3, -35.7, .6), (RD - 3.4, -35.9, .8), (RD, -31.9, 1.2), (RD - .6, -30.2, .4), (RG + 3.2, -24.9, .8), (RW, -24.9, 0), (RW, -33.1, 0)]))      # 앞 턱이 유리를 3.5 mm 덮음: 접착이 다 떨어져도 유리가 남음 (인증·QA)
d = lathe(smooth([(196, -27.6, 0), (RG, -27.6, 0), (RG, -24.8, 0), (RG + 3.2, -24.8, 0), (RD - 2, -29.4, .3), (RD - 2.6, -28.0, .3), (RG + 2.6, -23.4, 1), (209, -8, 0), (196, -8, 0)]))
hz = 55.                                  # 경첩 몸통 반길이: 문 가장자리가 축을 덮는 범위
pocket = box(PX - 16, PX + 40, -29.2, 1, CZ - hz - 2, CZ + hz + 2)
P["door_ring"] = d.cut(pocket); P["door_trim"] = P["door_trim"].cut(pocket)
P["door_bowl"] = cq.importers.importStep(f"{SRC}/door_inner_bowl.step"); P["door_gasket"] = cq.importers.importStep(f"{SRC}/door_gasket.step")
# ---- 경첩 v10 (QA 구역 A + 기사 문 방향 교체). 생각: 문이 도는 부분은 축 둘레의 완전한 원통이라 어느 각도에서도 틈이 같다. 원통이 아닌 곳은 28 mm 비운다.
# 받침(hinge_fixed)은 앞판 앞의 오목한 자리에 앉아 앞에서 M5 4개로 떨어진다. 앞판 뒤 탭 판은 좌우 모두 미리 붙인다. 모두 z 530 에 대칭이라 180도 돌려 왼쪽에 단다
KR, PIN, R1, ZA, ARM = 5.7, 3., 14.2, float(os.environ.get('ZA', 102)), 29.5      # 팔 반길이 29.5 + 부시 턱 1.5
RE = 6.0; LAND, GAP = 5., 1.2                       # 오목한 자리 깊이, 원통과 고정 쪽 틈
ZB = [(x, CZ + d) for x, d in ((523, -76), (528, -45), (528, 45), (523, 76))]
SCR = [(300 + math.sqrt(212 ** 2 - d * d), CZ + d) for d in (-160, -143, 143, 160)]     # 문 분리 나사
kn = lambda r, z0, z1: cq.Workplane("XY", origin=(PX, PY, z0)).circle(r).extrude(z1 - z0)
big = lambda w: cq.Workplane().add(max(w.solids().vals(), key=lambda s: s.Volume()))
mir = lambda w: w.rotate((CX, 0, CZ), (CX, 1, CZ), 180)
S_ = box(474, 543.3, 0, LAND + .8, CZ - 176, CZ + 176).intersect(cyl(243.3, -5, 20)); Sin = box(474.8, 542.5, -9, LAND, CZ - 175.2, CZ + 175.2).intersect(cyl(242.5, -20, 20))
for f in (lambda w: w, mir): P["body"] = P["body"].union(f(S_)).cut(f(Sin)).cut(cyl(190, -20, 20))
# 문 옆 초승달 비탈: 25 mm 손가락이 문 테 뒤에서 앞판 턱에 걸리지 않고 옆으로 빠지게 함 (좌우 대칭)
C2 = CX + 14; out_ = lambda w: w.intersect(box(342, 600, -9, 9, 260, 776.7))
con = out_(lathe([(225, .8), (232.8, .8), (244, -2.2), (244, -3), (241.8, -3), (232.8, 0), (225, 0)], C2, CZ)).cut(cyl(242.5, -20, 20)); ccut = out_(lathe([(0, -9), (241.8, -9), (241.8, -3), (232.8, 0), (0, 0)], C2, CZ))
for f in (lambda w: w, mir): P["body"] = P["body"].union(f(con).cut(box(0, 600, -9, 9, 654.6, 860))).cut(f(ccut)); P["drawer"] = P["drawer"].cut(f(ccut)); P["control_skin"] = P["control_skin"].cut(f(ccut))
P["body"] = P["body"].cut(box(86, 94, -1, 9, 522, 538)).cut(box(506, 514, -1, 9, 522, 538))
tp = box(506, 541, LAND + .8, LAND + 4.8, CZ - 98, CZ + 98).cut(box(494, 561, 0, 20, 498, 562))      # 걸쇠 받침이 지나감
for x, z in ZB: tp = tp.cut(cyl(2.1, 0, 20, x, z)); P["body"] = P["body"].cut(cyl(2.75, 0, 9, x, z)).cut(mir(cyl(2.75, 0, 9, x, z)))
P["hinge_tap_1"] = tp; P["hinge_tap_2"] = mir(tp)
P["blank_cover"] = mir(box(475, 542.3, .1, LAND - .05, CZ - 175, CZ + 175).intersect(cyl(242.3, -5, 20)).cut(cyl(190, -20, 20))).cut(box(86, 94, -1, 9, 522, 538))
arm = cq.Workplane("XY", origin=(PX, PY, CZ - ARM)).polyline([(-5.7, 0), (-12.5, 19), (-12.5, 22.5), (4, 22.5), (1, 19), (-6, 16), (-5.6, 13.5), (-3.4, 6.3), (0, 0)]).close().extrude(2 * ARM)
hf = box(512.5, 541.5, 0, LAND, CZ - 86, CZ + 86).intersect(cyl(242, -5, 20)).union(arm).union(kn(KR, CZ - ARM, CZ + ARM)).cut(kn(4, 400, 700))
def vfill(a, b, side, f):      # 팔 옆면 직선 a-b 와 마디 원통 r5.7 이 만나는 V 홈을 반지름 f 로 메움 (고정 팔 최대 응력 자리)
    ux, uy = b[0]-a[0], b[1]-a[1]; l = math.hypot(ux, uy); ux, uy = ux/l, uy/l; nx, ny = -uy*side, ux*side; R = KR + f
    ox, oy = a[0]+nx*f, a[1]+ny*f; B = ox*ux+oy*uy; t = -B + math.sqrt(B*B-(ox*ox+oy*oy-R*R)); c = (ox+t*ux, oy+t*uy); T1 = (c[0]-nx*f, c[1]-ny*f); T2 = (c[0]*KR/R, c[1]*KR/R); q = (T1[0]*.6, T1[1]*.6)
    print('V', T1, T2, c)
    w = lambda pts: cq.Workplane("XY", origin=(PX, PY, CZ - ARM)).polyline(pts).close().extrude(2 * ARM)
    return w([T1, c, T2, q]).cut(cq.Workplane("XY", origin=(PX + c[0], PY + c[1], CZ - ARM)).circle(f).extrude(2 * ARM))
hf = hf.union(vfill((0, 0), (-3.4, 6.3), -1, 2.).cut(kn(4, 400, 700))).union(vfill((-5.7, 0), (-12.5, 19), 1, 3.).cut(kn(4, 400, 700)))
for x, z in ZB: hf = hf.cut(cyl(2.75, -9, 9, x, z))
P["hinge_fixed"] = hf
# 통 부시 2개 (소결 철동 Ø8/Ø6 x 12): 핀은 문과 함께 돌고 고정 팔 안에서만 미끄러짐
for i_, a_ in enumerate((CZ - ARM, CZ + ARM - 12)): P[f"hinge_bush_{i_+1}"] = kn(4, a_, a_ + 12).union(kn(6, *((CZ - 31, CZ - ARM) if i_ == 0 else (CZ + ARM, CZ + 31)))).cut(kn(PIN, 400, 700))      # 턱 Ø12 x 1.5 가 와셔를 대신함
RV = 54.; band_ = lambda y0, y1, e: lathe([(204 - e, y0), (223 + e, y0), (223 + e, y1), (204 - e, y1)]).intersect(box(440 - e, 560, -40, 5, CZ - 172 - e, CZ + 172 + e)).cut(box(500, 560, -40, 5, CZ - 31.3, CZ + 31.3))
def plate(e): 
    w = band_(-28 - e, -25, e).union(box(491 - e, 518.3, -28 - e, -25, CZ - 86, CZ + 86).intersect(cyl(RG - 1, -40, 0)))
    for a_, b_ in ((CZ - 86, CZ - 31.1), (CZ + 31.1, CZ + 86)): w = w.union(box(495 - e, PX - 3.2, -28 - e, -25, a_ - e, b_ + e).intersect(cyl(RG - 1 + e, -40, 0)))
    for a_, b_ in ((465, 498.9), (561.1, 595)): w = w.union(box(515, PX, -28 - e, -25, a_ - e, b_ + e))
    return w.cut(box(511 + e, 519, -40, 0, CZ - 31.1 + e, CZ + 31.1 - e).edges('|Y and <X').fillet(7.2 - e))      # 눈이 시작하는 안쪽 모서리를 R7.2 로 둥글림
leaf = plate(0)
for a_, b_ in ((465, 498.9), (561.1, 595)): leaf = leaf.union(kn(RE, a_, b_))
for z in (465, 498.9, 561.1, 595): leaf = leaf.cut(cq.Workplane().add(cq.Solid.makeCone(3.3, 3, .3, cq.Vector(PX, PY, z), cq.Vector(0, 0, 1 if z in (465, 561.1) else -1))))
leaf = leaf.cut(kn(PIN, 400, 700)).cut(box(515, PX, -25, -24.4, 400, 660))      # 강판 3.0 을 핀 둘레로 만 눈: 바깥 r6, 끝은 판 위 0.6 에서 멈춤
for x, z in SCR: leaf = leaf.cut(cyl(2.1, -40, 0, x, z))                       # M5 탭
P["hinge_door"] = leaf; P["hinge_pin"] = kn(PIN, 465, 595)

P["latch_hook"] = box(88, 91.5, -14, 17, 526, 534)      # 걸쇠 받침이 5 mm 뒤로 물러남
# 속 비우기 (살 2.5, 앞에서는 유리와 테가 덮음). 경첩 쪽과 걸쇠 쪽은 채워 둠, 나머지는 15도마다 리브 2 mm
cav = lathe([(198.5, -31), (198.5, -10.5), (207.6, -10.5), (221, -18), (221, -31)]).cut(box(470, 560, -40, 0, CZ - 94, CZ + 94)).cut(box(50, 130, -40, 0, 517, 543))
for i in range(12): cav = cav.cut(box(CX - 250, CX + 250, -40, 0, CZ - 1, CZ + 1).rotate((CX, 0, CZ), (CX, 1, CZ), 15 * i + 7.5))
P["door_ring"] = P["door_ring"].cut(cav)
P["door_trim"] = P["door_trim"].cut(lathe([(228.8, -32.6), (237.5, -32.6), (237.5, -20), (228.8, -20)]))      # 싱크 방지: 경첩 쪽도 채우지 않음
P["knob"] = P["knob"].cut(cyl(21.5, -17.8, 1, KN, ZC)).union(cyl(4.8, -18, -.8, KN, ZC).cut(box(KN + 3.4, KN + 6, -17.8, 2, ZC - 6, ZC + 6)).cut(cyl(3.05, -18, 1, KN, ZC).cut(box(KN + 1.55, KN + 5, -30, 2, ZC - 5, ZC + 5))))      # D 축 구멍, 살 1.75
# ---- 문 쪽 원통: 축에서 R1 을 넘는 테 모서리는 깎고, 문 둘레 밖으로 나온 부분은 본체 색 원통으로 둠
half = box(300, PX, -60, 10, 200, 860)
P["door_trim"] = P["door_trim"].cut(box(PX, 600, -60, 10, CZ - ZA, CZ + ZA).cut(kn(R1, CZ - ZA - 1, CZ + ZA + 1)))
env = lathe([(0, -45), (RD + .25, -45), (RD + .25, -23.8), (0, -23.8)])
hole = kn(3.3, CZ - 170, 465).union(kn(3.3, 595, CZ + 170))      # 핀 Ø6 x 110 을 위아래로 뺄 길
for i_, (a_, b_) in enumerate(((CZ - ZA, CZ - 31.3), (CZ + 31.3, CZ + ZA))):
    w = kn(R1, a_, b_); w = w.faces("<Z" if i_ == 0 else ">Z").edges().fillet(8); w = w.cut(env)
    tg = lathe([(229, -32.4), (237.3, -32.4), (237.3, -24.4), (229, -24.4)]).intersect(box(500, 560, -40, 0, a_ + (1.5 if i_ == 0 else 0), b_ - (0 if i_ == 0 else 1.5)))      # 테 뒤 빈 홈을 메우는 혀: 5.6 mm 손가락이 홈에 안 들어감
    w = w.union(tg.cut(P["door_trim"]))
    w = w.cut(kn(11.7, a_ + (3 if i_ == 0 else 1.5), b_ - (1.5 if i_ == 0 else 3)).cut(kn(8.4, a_ - 5, b_ + 5)).cut(box(500, 560, -60, -21, 400, 660)))      # 속 비움 (살 2.5), 두 쪽으로 사출해 융착
    w = w.cut(kn(RE + .15, 464.5, 595.5)); P[f"pin_plug_{i_+1}"] = big(w.intersect(kn(3.25, a_ if i_ == 0 else 595.4, 464.6 if i_ == 0 else b_))); P[f"hinge_barrel_{i_+1}"] = big(w.cut(hole))
A1 = 1.                                   # 가운데 채움이 본체 쪽으로 넘어오는 각도: 막이 윗변보다 조금 아래까지 원통이 이어져 손끝이 걸릴 턱이 없음 (105도에서 팔과 떨어짐)
wd = cq.Workplane("XY", origin=(PX, PY, CZ - 31)).polyline([(0, 0), (40 * math.cos(math.radians(A1)), 40 * math.sin(math.radians(A1))), (40, -40), (0, -40)]).close().extrude(62)
fill = kn(R1, CZ - 31, CZ + 31).intersect(wd).intersect(box(500, 600, -32.7, 10, 400, 660)).cut(lathe([(0, -45), (RW, -45), (RW, -27.8), (0, -27.8)])).cut(kn(KR + 1.2, 400, 700))
P["door_trim"] = big(P["door_trim"].cut(kn(KR + 1.2, CZ - 32, CZ + 32)).union(fill))
VAC = kn(RV, CZ - 176, CZ + 176).intersect(box(400, 600, -23.8, 30, 350, 710))
P["door_trim"] = big(P["door_trim"].cut(hole)); P["door_ring"] = P["door_ring"].cut(kn(3.4, CZ - 170, 465).union(kn(3.4, 595, CZ + 170))).cut(VAC).cut(box(PX - 6.5, 600, -40, 5, CZ - ZA - 1, CZ + ZA + 1))
for n in ("door_bowl", "door_gasket"): P[n] = P[n].cut(kn(RV, CZ - 176, CZ + 176).cut(cyl(176.5 if n == "door_bowl" else 1, -40, 40)))
# 비운 자리는 속 빈 연질 밀봉재(벽 1.2, 폭 14, 높이 27.7 + 눌림 1.5)가 채움. 그림에서는 눌린 높이로 둠
sl_ = lathe([(192, -23.7), (206, -23.7), (206, LAND), (192, LAND)]).cut(lathe([(193.2, -22.5), (204.8, -22.5), (204.8, LAND - 1.2), (193.2, LAND - 1.2)]))
P["door_seal_soft"] = sl_.intersect(kn(RV - .1, CZ - 175, CZ + 175))
shelf = lathe([(191, -27.6), (196.6, -27.6), (196.6, -23.8), (191, -23.8)]).intersect(kn(RV, CZ - 176, CZ + 176)).cut(cav)      # 밀봉재 안쪽 받침 턱 (r191~196)
P["door_ring"] = P["door_ring"].union(shelf).union(lathe([(191, -25.8), (209.5, -25.8), (209.5, -23.8), (191, -23.8)]).intersect(kn(RV, CZ - 176, CZ + 176)).cut(box(PX - 6.5, 600, -40, 5, 300, 760))).union(box(500, 518.3, -25, -23.8, CZ - 57.5, CZ + 57.5));      # 판 뒤 살 1.2 를 가운데까지: 손가락이 닿는 면이 v14 와 같은 높이
P["door_trim"] = big(P["door_trim"].cut(plate(.5)).cut(plate(.5).translate((0, .4, 0))))      # 두 번째: 판 뒤에 남던 0.1 mm 살을 지움 (서비스)

v = plate(.2).union(box(40, 100, -40, 0, 525, 535))
for x, z in SCR: v = v.union(cyl(2.75, -26, 0, x, z)).union(cyl(4.8, -19, 0, x, z))
P["door_ring"] = big(P["door_ring"].cut(v))

# 검은 유리 띠: 덧판과 서랍 앞을 z 777 에서 나눈 사출 투명판(뒷면 검정). 앞면은 같은 면, 틈 0.3
top, bot = box(-5, 605, -9, 9, 777.15, 860), box(-5, 605, -9, 60, 776.85, 860)
P["band_control"] = P["control_skin"].intersect(top); P["control_skin"] = P["control_skin"].cut(bot)
P["band_drawer"] = P["drawer"].intersect(box(-5, 605, -9, 0, 777.15, 860)); P["drawer"] = P["drawer"].cut(box(-5, 605, -9, 0, 776.85, 860))
P["knob_seat"] = P["knob_seat"].cut(cyl(25.2, -10, 10, KN, ZC))
# ---- 문 센서 자석 NdFeB Ø10x5 (전장): 걸쇠 쪽 고리 기둥에 인서트 성형 (살 1.0, 드러나지 않음). 문을 180도 돌리면 (502.5, 464) 로 감.
# 센서는 강판 구멍 Ø16 을 지나 안 쓰는 쪽 덮개(수지) 뒤에 앉음: 덮개가 창이라 문을 열어도 구멍이 안 보임
MX, MZ = 97.5, 596.
P["door_magnet"] = cyl(5, -7.5, -2.5, MX, MZ)
P["door_ring"] = P["door_ring"].union(cyl(7, -16, -1.5, MX, MZ).faces(">Y").edges().fillet(1.2).cut(lathe([(0, -45), (RD, -45), (RD, -24.8), (209, -9), (0, -9)]))).cut(P["door_magnet"]); P["door_ring"] = big(P["door_ring"].cut(P["door_bowl"]))
P["blank_cover"] = P["blank_cover"].cut(cyl(8.2, 1.2, 9, MX, MZ)); hs_ = cyl(8, 0, 20, MX, MZ); P["body"] = P["body"].cut(hs_).cut(mir(hs_))
P["hinge_tap_2"] = P["hinge_tap_2"].cut(cyl(8.6, 0, 20, MX, MZ)); P["hinge_tap_1"] = P["hinge_tap_1"].cut(mir(cyl(8.6, 0, 20, MX, MZ)))
P["sensor_plug"] = mir(cyl(7.9, LAND - .05, LAND + 2.5, MX, MZ))
P["latch_plug"] = box(506.1, 513.9, LAND - .05, LAND + 2, 522.1, 537.9)      # 안 쓰는 쪽 걸쇠 구멍 마개
# ---- 손가락 막이: 받침을 덮는 낮은 판 + 가운데(팔이 있는 곳)만 원통을 1.2 mm 로 감싸는 껍질
base = box(513, 543, -6.4, LAND, CZ - ZA - 2, CZ + ZA + 2).edges("|Y").fillet(6)
sh_ = kn(R1 + GAP + 2.6, CZ - 36, CZ + 36).union(box(PX, 543, PY, 0, CZ - 36, CZ + 36)).intersect(box(PX - 3, 560, PY, 0, 400, 660))
g = base.union(sh_).cut(kn(R1 + GAP, CZ - ZA - 9, CZ + ZA + 9)).cut(box(505, PX - 4, -30, 3, CZ - 31.3, CZ + 31.3)).cut(P["body"]).cut(P["hinge_fixed"])
P["finger_guard"] = big(g)
for x, z in ZB: P["finger_guard"] = P["finger_guard"].cut(cyl(2.75, -40, 9, x, z)).cut(cyl(4.9, -40, -3.2, x, z))      # 나사가 막이까지 함께 조임: 막이 없이는 나사가 헐거움

# ---- 문 테 고정 나사 ST2.9 x 9.5 열두 개: 고리 뒤에서 테 기둥으로. 26·165·195·334도는 좌우에서 테가 벌어지지 않게 더함 (생산기술 12-27, 26도는 ±0.5도). 유리를 먼저 놓고 테를 덮음. 
for a_ in (26, 45, 75, 105, 135, 165, 195, 225, 255, 285, 315, 334):
    x, z = CX + 230.2 * math.cos(math.radians(a_)), CZ + 230.2 * math.sin(math.radians(a_))
    P["door_trim"] = P["door_trim"].union(cyl(3.1, -33.2, -25.0, x, z)).cut(cyl(1.2, -32.4, -20, x, z))
    P["door_ring"] = P["door_ring"].union(cyl(4.2, -24.9, -21.6, x, z)).cut(cyl(1.6, -30, -15, x, z))
P["door_trim"] = big(P["door_trim"].cut(P["door_ring"])); P["door_ring"] = big(P["door_ring"])
# ---- 접착 없는 유리 고정 (인증·QA·생산기술·서비스 12-27): 앞 완충 띠, 뒤 폼 고리, 옆 자리잡이 여섯 조각. 폼과 조각은 눌린 모양
sector = lambda a_, w_, r0, r1, y0, y1: cq.Workplane().add(cq.Solid.makeBox(r1 - r0, y1 - y0, w_, V(CX + r0, y0, CZ - w_ / 2))).rotate((CX, 0, CZ), (CX, 1, CZ), -a_).intersect(cyl(r1 - .02 * 0, -60, 20))
PAD = (30, 90, 150, 210, 270, 330)
P["glass_tape"] = lathe([(RT + .4, -33.1), (RL - .5, -33.1), (RL - .5, GF), (RT + .4, GF)])
P["glass_foam"] = lathe([(221, GF + 3.2), (225, GF + 3.2), (225, -27.6), (221, -27.6)]).cut(plate(.3)).cut(box(488, 600, -40, 0, CZ - 92, CZ + 92))      # 자유 두께 3.0 -> 1.8. 경첩 쪽은 비움
pads = None
for a_ in PAD:
    P["door_trim"] = P["door_trim"].union(sector(a_, 23, RW + .5, RW + 2.6, -33.3, -25.1).cut(cyl(RW + .5, -60, 20)).cut(P["door_ring"]))      # 자리 뒤 벽 1.3
    P["door_trim"] = P["door_trim"].cut(sector(a_, 20.6, RW - 3, RW + 1.3, -33.1, -20).cut(cyl(RW - 2, -60, 20)))      # 깊이 1.3 자리, 뒤로 빠짐
    q = sector(a_, 20, RL - 3, RW + 1.3, GF + .5, GF + 2.7).cut(cyl(RL, -60, 20)); pads = q if pads is None else pads.union(q)
P["glass_pads"] = pads      # 닫힌 기포 실리콘 스펀지, 자유 두께 3.2, 놓였을 때 2.85. 가운데 맞춤만 맡고 무게는 뒤 폼 고리가 받침
P["door_trim"] = big(P["door_trim"])
info = {}
for n, w in P.items():
    s = w.combine().val() if len(w.vals()) > 1 else w.val()
    if not s.isValid(): s = s.fix()
    info[n] = dict(cm3=round(s.Volume() / 1e3, 1), valid=s.isValid())
    cq.exporters.export(cq.Workplane().add(s), f"{OUT}/{n}.stl", tolerance=.03, angularTolerance=.06); cq.exporters.export(cq.Workplane().add(s), f"{OUT}/{n}.step")
print(info)