# 24 V 보조 전원과 1차·2차 경계 회로도 (전장, 2027-01-01). python3 draw.py -> schematic.png
import os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"); plt.rcParams["font.family"] = "Noto Sans CJK JP"
f, a = plt.subplots(figsize=(17, 11)); a.set_xlim(0, 170); a.set_ylim(0, 110); a.axis("off")
K = "#222"; H = "#b3261e"; S = "#1f5fa8"; G = "#2e7d32"
def w(*p, c=K, lw=1.5): a.plot([q[0] for q in p], [q[1] for q in p], color=c, lw=lw, solid_capstyle="round")
def dot(x, y, c=K): a.plot([x], [y], "o", color=c, ms=5)
def t(x, y, s, c=K, z=9.5, ha="center", va="center", **k): a.text(x, y, s, color=c, fontsize=z, ha=ha, va=va, **k)
def box(x, y, W, h, s, c=K, z=9.5): a.add_patch(plt.Rectangle((x, y), W, h, fc="white", ec=c, lw=1.5, zorder=3)); t(x + W / 2, y + h / 2, s, c, z, zorder=4)
def res(x, y, v=True, c=K, s="", side=1): a.add_patch(plt.Rectangle((x - 1, y - 3), 2, 6, fc="white", ec=c, lw=1.4, zorder=3) if v else plt.Rectangle((x - 3, y - 1), 6, 2, fc="white", ec=c, lw=1.4, zorder=3)); t(x + 2 * side if v else x, y if v else y + 2.4, s, c, 8.5, ha="left" if v and side > 0 else "right" if v else "center")
def cap(x, y, c=K, s="", side=1): w((x - 2, y + .6), (x + 2, y + .6), c=c, lw=2); w((x - 2, y - .6), (x + 2, y - .6), c=c, lw=2); t(x + 2.8 * side, y, s, c, 8.5, ha="left" if side > 0 else "right")
def dio(x, y, c=K, s=""): a.add_patch(plt.Polygon([(x - 1.6, y + 1.5), (x - 1.6, y - 1.5), (x + 1.4, y)], fc=c, ec=c, zorder=3)); w((x + 1.4, y - 1.6), (x + 1.4, y + 1.6), c=c); t(x, y + 3.2, s, c, 8.5)
def pe(x, y): w((x, y + 2), (x, y), c=G); [w((x - r, y - i * .9), (x + r, y - i * .9), c=G) for i, r in enumerate((2, 1.3, .6))]
def gp(x, y): a.add_patch(plt.Polygon([(x - 1.7, y), (x + 1.7, y), (x, y - 1.9)], fc=H, ec=H))
def gs(x, y): a.add_patch(plt.Polygon([(x - 1.7, y), (x + 1.7, y), (x, y - 1.9)], fc="white", ec=S, lw=1.5))
def coil(x, y0, y1, d, c):
    n = 5; h = (y1 - y0) / n
    for i in range(n): a.add_patch(matplotlib.patches.Arc((x, y0 + h * (i + .5)), 2.6, h, theta1=-90 if d > 0 else 90, theta2=90 if d > 0 else 270, color=c, lw=1.7))
t(85, 107, "24 V 보조 전원과 1차·2차 경계 (안, 실물·배선도 아님)", z=15)
# 경계 띠
a.add_patch(plt.Rectangle((88, 3), 9, 99, fc="#fff3cd", ec="#c9a400", ls="--", lw=1.3, zorder=0)); t(92.5, 100, "절연 띠\n연면 10 mm 이상", "#7a6200", 9)
t(30, 102, "1차: 교류와 이어진 쪽 (빨강). 사람이 닿지 않음", H, 11); t(133, 102, "2차: 안전 저압 (파랑). 접지에 이어짐", S, 11)
# 교류 입력, Y
t(2, 92, "L", H, 11); t(2, 76, "N", H, 11); w((4, 92), (40, 92), c=H); w((4, 76), (40, 76), c=H)
box(6, 90.5, 6, 3, "퓨즈", H, 8.5); w((19, 92), (19, 76), c=H); cap(19, 84, H, "X 콘덴서", 1)
w((31, 92), (31, 76), c=H); cap(31, 88, H, "CY1 2.2 nF, Y2", 1); cap(31, 80, H, "CY2 2.2 nF, Y2", 1); dot(31, 84, G); w((31, 84), (27.5, 84), (27.5, 72), c=G); pe(27.5, 70); t(24.8, 70, "접지", G, 9, ha="right")
box(46, 74, 15, 20, "정류 +\nPFC\n380 V", H, 10); w((40, 92), (46, 92), c=H); w((40, 76), (46, 76), c=H)
w((61, 92), (82, 92), (82, 88), c=H); t(70, 94, "버스 + (최대 400 V 급)", H, 9); w((61, 76), (66, 76), (66, 74), c=H); gp(66, 74); t(69, 73, "1차 기준", H, 8.5, ha="left")
w((66, 92), (66, 76), c=H); dot(66, 92, H); dot(66, 76, H); cap(66, 84, H, "330 µF", 1)
# 변압기
coil(84.5, 76, 88, 1, H); w((82, 88), (84.5, 88), c=H); w((84.5, 76), (82, 76), (82, 66), c=H); w((91.7, 73), (91.7, 91), lw=2); w((93.3, 73), (93.3, 91), lw=2); coil(100.5, 76, 88, -1, S)
t(92.5, 93.3, "T1", K, 10); t(104, 69.5, "T1 강화 절연 변압기\n2차는 3중 절연 전선, 교류\n3,360 V 1분 형식 시험", K, 8.3, ha="left")
box(66, 52, 18, 14, "U1 ICE5QR2280BG\n800 V 플라이백", H, 9); w((75, 52), (75, 49), c=H); gp(75, 49)
w((61, 92), (61, 99), (40, 99), (40, 62), (66, 62), c=H, lw=0)  # 자리 비움
coil(60, 54, 62, 1, H); w((60, 62), (60, 64), (66, 64), c=H); w((60, 54), (60, 50), c=H); gp(60, 50); t(57.5, 58, "T1 보조 권선\n(U1 전원, 1차 쪽)", H, 8.5, ha="right")
# 2차 출력
w((100.5, 88), (106, 88), (164, 88), c=S); dio(106, 88, S, "D1"); w((100.5, 76), (151, 76), c=S); w((114, 88), (114, 76), c=S); cap(114, 82, S, "출력 콘덴서", 1); w((131, 88), (131, 76), c=S); box(128.5, 80, 5, 4, "D2", S, 8.5); t(134.5, 82, "30 V 급 과전압 소자", S, 8.5, ha="left")
dot(114, 88, S); dot(114, 76, S); dot(131, 88, S); dot(131, 76, S)
t(160, 90.5, "+24 V", S, 12); t(157.4, 72, "SGND\n안전 저압 기준", S, 8.5); w((145, 76), (145, 73), c=S); gs(145, 73); dot(145, 76, S); w((138, 76), (138, 72), c=S); pe(138, 70); dot(138, 76, S); t(135.5, 69.5, "황동 받침 하나로\n접지에 이음", G, 8.5, ha="right")
# 귀환
w((122, 88), (122, 77), c=S); a.add_patch(matplotlib.patches.Arc((122, 76), 2, 2, theta1=-90, theta2=90, color=S, lw=1.5)); w((122, 75), (122, 64), c=S); dot(122, 88, S); res(122, 60, True, S, "R1", 1); w((122, 64), (122, 63), c=S); w((122, 57), (122, 52), c=S); res(122, 49, True, S, "R2", 1); gs(122, 46); dot(122, 53, S)
box(107, 50, 9, 6, "U2\nTL431 급", S, 8.5); w((116, 53), (122, 53), c=S); w((111.5, 50), (111.5, 47), c=S); gs(111.5, 47); w((122, 65), (103, 65), c=S); dot(122, 65, S); res(112, 65, False, S); t(112, 62.8, "R3", S, 8.5); 
def opto(y, name, left, right, out=True):
    box(86, y - 3, 13, 6, name, K, 8.8); t(85, y + 4.2, left, H, 8.3, ha="right"); t(100, y + 4.2, right, S, 8.3, ha="left")
box(86, 53, 13, 8, "OC5\n전원 귀환", K, 8.8); w((99, 59), (103, 59), (103, 65), c=S); w((99, 55), (107, 55), c=S); w((84, 57), (86, 57), c=H)
# 나머지 옵토
L = [(42, "OC1", "RX26T ← RL78 명령", "RL78 송신"), (32.5, "OC2", "RX26T → RL78 상태", "RL78 수신"), (23, "OC3", "15 V (송풍·드럼·압축기) 허락", "문·래치·화재 줄"), (13.5, "OC4", "15 V (압축기) 허락", "고압 스위치 줄")]
for y, n, l, r in L: opto(y, n, l, r); w((60, y), (86, y), c=H); w((99, y), (122, y), c=S)
box(40, 11, 20, 34, "RX26T, 모터 구동 칩\n버스 전압 읽기\n방전 회로\n(모두 1차 기준)", H, 9); w((50, 11), (50, 8), c=H); gp(50, 8)
box(122, 11, 20, 32.5, "RL78/G23\n(안전 저압)\n안전 줄", S, 9); w((132, 11), (132, 8), c=S); gs(132, 8)
# 2차 부하
w((158, 86), (158, 66), c=S, lw=0); box(148, 11, 21, 54, "24 V 를 쓰는 곳\n\n조작 기판·스피커\n(PTC 0.2 A)\n펌프, 보조 팬\nIPM 팬\n고압 스위치 줄\n3.3·5 V 강압\n\n3.3·5 V 쪽\n저압 스위치\n온도 센서\n수분 전극\n물통·문 홀", S, 9); w((164, 88), (164, 65), c=S); w((151, 76), (151, 65), c=S); dot(151, 76, S) 
# 릴레이
box(4, 50, 22, 9, "K1 돌입 우회 릴레이\n접점 (교류 쪽)", H, 8.5); t(4, 46.3, "코일은 24 V 쪽. 코일과 접점 사이\n강화 절연 성적이 있는 품.\n기판에서도 같은 띠를 지킴", K, 8.3, ha="left", va="top")
t(4, 33, "띠를 건너는 것은 일곱 가지뿐:\n T1, OC1~OC5 (옵토 5), K1\n Y 콘덴서는 건너지 않음:\n L-접지, N-접지에만", K, 9.3, ha="left", va="top")
t(4, 14, "옵토: CNY65 급\n연면·공간 14 mm 넘음\n(품번 도면으로 확인)", K, 8.8, ha="left", va="top")
f.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), "schematic.png"), dpi=110, bbox_inches="tight", facecolor="white")
