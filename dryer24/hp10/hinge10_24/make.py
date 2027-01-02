"""24인치 경첩 Ø10 꼴 (2027-01-02): 27인치 cad/hinge10.py 를 그대로 불러 x +72.5 로 옮겨 그리고 x -72.5 로 되돌림.
문 쪽 판·막이·뒤 보강판·문 테·고리는 24인치 부품 (out/parts) 을 바탕으로."""
import sys, os
sys.path.insert(0, "/mnt/project-files/dryer27/cad")
import cadquery as cq
import hinge10 as H
V = cq.Vector; DX = 72.5
P = "/mnt/project-files/dryer24/hp10/out/parts/"
O = os.path.dirname(os.path.abspath(__file__))
def ld(n): return H.L(P + n + ".step").translate(V(DX, 0, 0))
def sv(n, s):
    s = s.translate(V(-DX, 0, 0)); cq.exporters.export(cq.Workplane(obj=s), f"{O}/{n}.step"); b = s.BoundingBox()
    print(n, len(s.Solids()), s.isValid(), round(s.Volume()), [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True)
sv("hinge_fixed", H.fixed()); a, b = H.bushes(); sv("hinge_bush_1", b); sv("hinge_bush_2", a)
sv("hinge_washer_x2", H.washers()); sv("hinge_pin", H.pin())
sv("hinge_door", H.eyes(ld("hinge_door")))
a, b = H.barrels(); sv("hinge_barrel_1", a); sv("hinge_barrel_2", b)
a, b = H.plugs(); sv("pin_plug_1", a); sv("pin_plug_2", b)
a, b = H.sets(); sv("plug_lock_screw_bot", a); sv("plug_lock_screw_top", b)
sv("finger_guard", H.guard(ld("finger_guard")))
sv("hinge_tap_1", H.tap(ld("hinge_tap_1")))
for n in ("door_band", "door_ring", "door_trim", "glass_foam"):
    sv(n, H.door_gap(ld(n)))
