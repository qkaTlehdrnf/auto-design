"""조작부 정전기 막음 (디자인 제안 2026-12-27). 기판 자리는 그대로 두고, 앞면 틈에서 금속까지의 공기 길을 부품으로 막는다.
python band_esd.py <step_d2 폴더> <출력 폴더>. 좌표는 step_d2 와 같음"""
import cadquery as cq, sys, math
S, O = sys.argv[1:3]; ZC, KN = 810., 300.
g = lambda n: cq.importers.importStep(f"{S}/{n}.step")
def box(x0, x1, y0, y1, z0, z1): return cq.Workplane().box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cyl(r, y0, y1, x=KN, z=ZC): return cq.Workplane("XZ", origin=(x, y0, z)).circle(r).extrude(-(y1-y0))
def lathe(p): return cq.Workplane("XY").polyline(p).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((KN, 0, ZC))
P = {}
# 1) 표시창: 구멍을 없애고 띠와 한 몸 (창만 비우고 뒤에서 검게 인쇄). LCD 는 창 바로 뒤 그대로
band = g("band_control").union(box(345.5, 460.5, -3, 0, 788.5, 831.5))
# 2) 다이얼: 속으로 들어가는 컵. 엔코더 몸은 컵 안(깊이 11), 축만 목(안지름 10.8)으로 나옴
cup = lathe([(3.6, -8), (20, -8), (20, -1), (27.4, -1), (27.4, 0), (18.5, 0), (18.5, -6.5), (3.6, -6.5)]).union(lathe([(5.4, -14), (6.9, -14), (6.9, -7.9), (5.4, -7.9)]))
band = band.union(cup)
# 버튼 구멍 둘레 턱: 매트에 거의 닿아 앞판 강판(뚫린 자리 가장자리) 쪽 길도 막음
for x, r in ((246, 8.6), (478, 8.6), (505, 8.6), (532, 8.6), (566, 14.6)): band = band.union(cyl(r+1.3, -.5, 1.0, x).cut(cyl(r, -1, 3, x)))
P["band_control"] = band
# 3) 버튼: 한 장짜리 실리콘 키 매트 1.0 mm (돔 5개, 기판 금도금 접점을 누름). 버튼 구멍에서 매트 끝까지 10 mm 이상
m = box(226, 594, 2.2, 3.2, 784, 836).edges("|Y").fillet(3).cut(box(350, 457, 0, 5, 793, 827)).cut(cyl(19.2, 0, 5))
P["key_mat"] = m
# 난연 받침 (V-0): 넓힌 강판 창 (x 226~590, z 782~834) 뒤를 1.5 mm 이상 넘겨 막음. 기판이 앉는 속 모양은 그대로
c = g("ui_carrier_fr"); P["ui_carrier_fr"] = c.union(box(224.5, 591.5, 4.5, 11.1, 780.5, 835.5).cut(box(234, 579, 0, 12, 784, 833.2)))
P["knob"] = g("knob").cut(cyl(5.3, -8.6, 1)).cut(cyl(26, -1.8, 1))      # 다이얼 기둥을 컵 바닥 위에서 끝냄 (D 축 물림 9.2)
P["body"] = g("body").cut(box(579, 590, -.5, 2, 782, 834))      # 강판 창 오른쪽 끝 590 (검사용, 내보내지 않음)
P["knob_seat"] = g("knob_seat").cut(cyl(30, -1, 1))
for n, w in P.items():
    if n == "body": continue
    s = w.val() if len(w.vals()) == 1 else w.combine().val(); print(n, s.isValid(), len(cq.Workplane(s).solids().vals()), round(s.Volume()/1e3, 1)); cq.exporters.export(cq.Workplane(s), f"{O}/{n}.step")
for a in P:
    if a == 'body': continue
    for b in ("knob", "knob_seat", "button_power", "button_start", "button_opt_1", "button_opt_2", "button_opt_3", "controller_pcb", "ui_carrier_fr", "control_skin", "body", "band_control", "key_mat"):
        if a == b or (a == "band_control" and b == "band_control"): continue
        v = P[a].intersect(P[b] if b in P else g(b)).val(); v = v.Volume() if v else 0
        if v > .5: q = P[a].intersect(P[b] if b in P else g(b)).val().BoundingBox(); print("겹침", a, b, round(v, 1), [round(t, 1) for t in (q.xmin, q.xmax, q.ymin, q.ymax, q.zmin, q.zmax)])
for x, r in ((246, 8.6), (478, 8.6), (505, 8.6), (532, 8.6), (566, 14.6)): print(f"버튼 {x}: 구멍 끝에서 매트 끝까지", round(min(x-r-226, 594-x-r, 26-r+0, *( [abs(x-r-457)] if x > 400 else [KN-19.2-x-r] )), 1))
print("다이얼 치마에서 축까지 길", round(5+7+13.1+6+5.4, 1))
