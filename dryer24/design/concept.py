"""건조기 디자인 부서 외형 제안 D1 (제안용 CAD, hp2 build2.py 에는 아직 반영 안 됨).
실행: python concept.py <hp2/out/parts 의 STEP 폴더> <출력 폴더>
좌표는 hp2 와 같음 (x 폭, y 깊이: 앞면 0 에서 뒤로 +, z 높이)."""
import sys, os, math, json
import cadquery as cq
SRC, OUT = sys.argv[1], sys.argv[2]
CX, CZ = 300.0, 530.0
HZ = (440.0, 620.0)                       # 경첩 높이: 425/615 -> 문 중심(530) 대칭, 문을 180도 돌려 좌우 전환
def V(*a): return cq.Vector(*a)
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def ycyl(d, y0, y1, x, z): return cq.Solid.makeCylinder(d / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))
def tube(D, d, y0, y1, x=CX, z=CZ): return ycyl(D, y0, y1, x, z).cut(ycyl(d, y0 - 1, y1 + 1, x, z))
def load(n): return cq.importers.importStep(f"{SRC}/{n}.step").val()
def wedge(a0, a1, r0, r1, y0, y1):
    """문 중심 기준 각도 a0~a1 (0 = +x, 반시계 = +z), 반지름 r0~r1 고리 조각"""
    p = lambda r, a: V(CX + r * math.cos(math.radians(a)), y0, CZ + r * math.sin(math.radians(a)))
    m = (a0 + a1) / 2
    w = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p(r1, a0), p(r1, m), p(r1, a1)), cq.Edge.makeLine(p(r1, a1), p(r0, a1)),
                               cq.Edge.makeThreePointArc(p(r0, a1), p(r0, m), p(r0, a0)), cq.Edge.makeLine(p(r0, a0), p(r1, a0))])
    return cq.Solid.extrudeLinear(w, [], V(0, y1 - y0, 0))
def fil(s, r, sel):
    e = [x for x in s.Edges() if sel(x)]
    return s.fillet(r, e)
P = {}
# ---- 앞판: 물통 구멍 오른쪽 아래를 문과 같은 중심의 호로, 걸쇠 구멍은 왼쪽(오른쪽 경첩이 기본), 조작부 구멍은 새 패널에 맞춤
fp = load("front_panel")
fp = fp.fuse(box(19, 148, 0, 0.8, 656, 690).intersect(ycyl(2 * 214, -1, 2, CX, CZ)))
fp = fp.fuse(box(505, 519, 0, 0.8, 521, 539)).cut(box(86, 94, -1, 2, 522, 538))
fp = fp.fuse(box(568, 581, 0, 0.8, 771, 823))          # 조작부 구멍 x230~568 (새 패널 오른쪽 끝 578 안으로)
for x in (58, 92):                       # 경첩 구멍을 오른쪽으로 (x 600 대칭, 높이 440/620). 왼쪽 구멍·걸쇠 앞 나사 구멍은 없앰
    for z in (405, 445, 595, 635): fp = fp.fuse(ycyl(7, 0, 0.8, x, z))
    for zc in HZ:
        for dz in (-20, 20): fp = fp.cut(ycyl(5.6, -1, 2, 600 - x, zc + dz))
for z in (510, 550): fp = fp.fuse(ycyl(5, 0, 0.8, 535, z))
P["front_panel"] = fp
# ---- 물통 서랍 앞: 조작 패널과 면·윗선 맞춤, 문과 7 mm 간격의 호, 손잡이 홈은 그대로 + 손가락 들어가는 깊이 43
tk = load("water_tank")
face = box(22, 145, -12, 4.0, 660, 826).cut(ycyl(2 * 217, -20, 60, CX, CZ))
face = fil(face, 1.5, lambda e: abs(e.Center().y + 12) < 1e-6)
tk = tk.cut(box(20, 146, 3, 50.01, 659, 700).intersect(ycyl(2 * 217, -20, 60, CX, CZ)))
P["water_tank"] = tk.fuse(face).cut(box(42, 125, -13, 30, 786, 815))
# ---- 조작 패널: 서랍과 윗선·높이를 맞춘 한 장. 오른쪽 여백 22 = 왼쪽 여백 22
X0, X1, Z0, Z1 = 148.5, 578.0, 757.0, 826.0
KN, PW, ST = (300.0, 791.5), (246.0, 791.5), (546.0, 791.5)
OPT = [(456.0, 791.5), (482.0, 791.5), (508.0, 791.5)]
DISP = (344.0, 436.0, 769.5, 813.5)      # 렌즈 92 x 44, 화면은 지금과 같은 78 x 38
f = box(X0, X1, -12, 0, Z0, Z1)
f = fil(f, 1.5, lambda e: abs(e.Center().y + 12) < 1e-6)
f = f.cut(box(X0 + 2.2, X1 - 2.2, -9.9, 1, Z0 + 2.2, Z1 - 2.2))
f = f.cut(ycyl(8, -13, -8, *KN)).cut(ycyl(19, -13, -8, *PW)).cut(ycyl(33, -13, -8, *ST))
for b in OPT: f = f.cut(ycyl(19, -13, -8, *b))
f = f.cut(box(DISP[0], DISP[1], -13, -8, DISP[2], DISP[3]))
P["control_fascia"] = f
P["display_lens"] = box(DISP[0] + .3, DISP[1] - .3, -12.0, -9.5, DISP[2] + .3, DISP[3] - .3)
def cap(d, x, z, proud=1.2): return fil(ycyl(d, -12 - proud, -7.5, x, z), 0.8, lambda e: abs(e.Center().y + 12 + proud) < 1e-6)
P["button_power"] = cap(18, *PW); P["button_start"] = cap(32, *ST, 1.6)
for i, b in enumerate(OPT): P[f"button_opt_{i+1}"] = cap(18, *b)
k = cq.Solid.makeCone(23 - .2, 23, 18, V(KN[0], -30.5, KN[1]), V(0, 1, 0))
k = fil(k, 1.5, lambda e: abs(e.Center().y + 30.5) < 1e-6)
for i in range(60):                      # 옆면 세로 홈 60개 (젖은 손)
    a = 2 * math.pi * i / 60; k = k.cut(ycyl(1.1, -28.2, -12, KN[0] + 23.15 * math.cos(a), KN[1] + 23.15 * math.sin(a)))
P["knob"] = k.cut(cq.Solid.makeCone(20.6, 20.8, 16, V(KN[0], -28.4, KN[1]), V(0, 1, 0))).fuse(tube(9.7, 6.1, -28.5, -13.2, *KN))
P["controller_pcb"] = box(236, 562, -7.4, -5.8, 772, 811)
# ---- 문 외판: 무도장 무광 원착, 앞 가운데 1.5 mm 볼록, 테두리 R4, 손 넣는 곳 2개 (걸쇠 위·아래), 180도 회전 대칭
R = (210.0 ** 2 + 1.5 ** 2) / (2 * 1.5)
def dome(r, y): return ycyl(2 * r, y, y + 40, CX, CZ).intersect(cq.Solid.makeSphere(R, V(0, 0, 0), V(0, 0, 1), -90, 90, 360).moved(cq.Location(V(CX, y - 1.5 + R, CZ))))
body = dome(210, -28.7).intersect(ycyl(420, -40, -8, CX, CZ))
body = fil(body, 4.0, lambda e: e.BoundingBox().ymax < -25 and e.BoundingBox().xlen > 400)
core = dome(207.2, -25.9).intersect(ycyl(414.4, -40, -7, CX, CZ))
d = body.cut(core)
S = -1                                    # 걸쇠 쪽: -1 = 왼쪽 (오른쪽 경첩)
GR = [(180 + 17, 180 + 41), (180 - 41, 180 - 17)]
for a0, a1 in GR:
    d = d.cut(wedge(a0, a1, 205, 216, -24.0, 0))                    # 테두리만 따냄, 앞면 가장자리는 그대로 (손끝이 뒤로 감김)
    d = d.fuse(wedge(a0 - .6, a1 + .6, 186.0, 188.0, -26.5, -8))     # 포켓 안벽
    for a in (a0, a1): d = d.fuse(wedge(a - .6, a + .6, 187, 208, -26.0, -8))
for zc in HZ:
    d = d.cut(box(600 - 132, 600 - 98, -24.5, -21, zc - 10.5, zc + 10.5))
    for x in (450, 470): d = d.fuse(tube(8, 3.3, -26.5, -24, x, zc))
for j in range(8):
    a = math.radians(45 * j); d = d.fuse(tube(7.5, 2.9, -26.6, -8, CX + 183 * math.cos(a), CZ + 183 * math.sin(a)))
P["door_outer"] = d.fuse(box(88, 91.5, -10, 12, 526, 534))
P["door_inner_bowl"] = load("door_inner_bowl"); P["door_gasket"] = load("door_gasket")
# ---- 경첩 (좌우 반전, 높이 대칭)
def mirror(n, dz): return load(n).mirror("YZ", V(300, 0, 0)).moved(cq.Location(V(0, 0, dz)))
for i, (z, z0) in enumerate(zip(HZ, (425.0, 615.0))):
    for n in ("hinge_frame_leaf", "hinge_door_leaf", "hinge_pin", "hinge_reinf"): P[f"{n}_{i+1}"] = mirror(f"{n}_{i+1}", z - z0)
P["door_catch"] = mirror("door_catch", 0); P["door_switch"] = mirror("door_switch", 0)
# ---- 필터 카세트: 윗변에 막힌 손끝 홈 (공기 길로 뚫리지 않음)
c = load("plinth_filter_cassette")
c = c.cut(box(250, 350, 0, 22, 214, 238)).fuse(box(248, 352, 1.5, 24, 212, 240).cut(box(250, 350, 0, 22, 214, 238)))
P["plinth_filter_cassette"] = c
P["drum_light"] = box(330, 370, 54, 58, 724, 730)       # LED 자리 표시 (문 입구 위, 위치 제안)
vol = {}
for n, s in P.items():
    s = s.clean() if hasattr(s, "clean") else s
    vol[n] = dict(cm3=round(s.Volume() / 1000, 2), valid=s.isValid(), solids=len(s.Solids()))
    cq.exporters.export(cq.Workplane().add(s), f"{OUT}/{n}.stl", tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(cq.Workplane().add(s), f"{OUT}/{n}.step")
json.dump(vol, open(f"{OUT}/volumes.json", "w"), indent=1)
for n, v in vol.items(): print(n, v)
