# 문 안 사발 살 비교용 STEP. 지금 CAD (hp10/out/parts/door_bowl.step) 와 같은 치수, 바닥과 테두리 살만 바꿈.
# 문 쪽 면 y=-8 과 드럼 쪽 면 y=36, 옆벽 Ø350/Ø346 (살 2.0) 은 그대로. 굴림은 이 파일에서 새로 넣은 값.
import cadquery as cq, os, json
H = os.path.dirname(os.path.abspath(__file__)); P = H + "/../../../hp10/out/parts/"
SRC = cq.importers.importStep(P + "door_bowl.step")
def cyl(r, y0, y1): return cq.Workplane("XZ", origin=(300, y0, 530)).circle(r).extrude(-(y1 - y0))
def make(t):
    R = 1.5
    pr = (cq.Workplane("XY").moveTo(173, -8).lineTo(207, -8).lineTo(207, -8 + t).lineTo(175, -8 + t).lineTo(175, 36)
          .lineTo(0, 36).lineTo(0, 36 - t).lineTo(173, 36 - t).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    def pick(r, y):
        return cq.selectors.BoxSelector((-r - 1, y - .1, -r - 1), (r + 1, y + .1, r + 1))
    def ed(s, r, y):
        return [e for e in s.edges(pick(r, y)).vals() if e.geomType() == "CIRCLE" and abs(e.radius() - r) < .01]
    s = pr
    for r, y, f in ((173, 36 - t, R), (175, 36, 3.0), (175, -8 + t, R), (173, -8, 1.0)):
        e = ed(s, r, y); assert e, (r, y); s = cq.Workplane(s.val().fillet(f, e))
    s = s.translate((300, 0, 530))
    # 테두리의 구멍과 따낸 자리는 지금 CAD 에서 그대로 옮김
    neg = cyl(207, -8, -5).cut(cyl(175, -9, -4)).cut(SRC)
    return s.cut(neg)
out = {}
for n, t in (("door_bowl_t25", 2.5), ("door_bowl_t30_ref", 3.0)):
    s = make(t); v = s.val(); so = v.Solids(); assert len(so) == 1 and v.isValid()
    f = f"{H}/{n}.step"; cq.exporters.export(cq.Workplane(so[0]), f)
    q = cq.importers.importStep(f).val(); b = q.BoundingBox(); hit = {}
    for m in ("door_ring", "door_gasket", "door_magnet", "door_seal_soft", "latch_hook", "glass_foam", "door_lens"):
        k = cq.importers.importStep(P + m + ".step").val(); hit[m] = [round(q.distance(k), 2), round(sum(i.Volume() for i in q.intersect(k).Solids()), 2)]
    out[n] = dict(vol_cm3=round(q.Volume() / 1000, 1), g=round(q.Volume() / 1000 * 1.2), valid=q.isValid(), y=[round(b.ymin, 2), round(b.ymax, 2)], gap_overlap=hit)
    def sect(x, y0, y1):
        return round(q.intersect(cq.Workplane("XY", origin=(x, (y0 + y1) / 2, 530)).box(.1, y1 - y0, .1).val()).Volume() / .01, 2)
    out[n]["t_floor"] = sect(300, 20, 40); out[n]["t_rim"] = sect(106, -12, 0)
    out[n]["t_wall"] = round(q.intersect(cq.Workplane("XY", origin=(126, 10, 530)).box(10, .1, .1).val()).Volume() / .01, 2)
out["now_cm3"] = round(SRC.val().Volume() / 1000, 1)
json.dump(out, open(H + "/check.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
