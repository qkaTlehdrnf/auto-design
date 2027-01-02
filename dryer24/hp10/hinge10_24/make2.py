"""24인치 경첩 Ø10 꼴 2판 (01-02 01:1x): 27인치 건조기가 고친 묶음 (dryer27/cad/door540/, 01:08) 을 받음.
고정 쪽 부품은 27인치 STEP 을 x -72.5 로 그대로 (같은 부품). 문 쪽 경첩판은 24인치 판 (디자인 hinge_post) 에 hinge10.eyes (이어 누른 혀 4.5, 강관 눈),
문 테·고리·테두리·유리 폼은 hinge10.door_gap. 왼쪽 (혀 조각·마개 덮개) 은 27인치 판이 24인치 캐비닛 밖 (x<0) 으로 나가서 안 받고 설계가 자리만 옮김 (d2front 50절)."""
import sys, os
sys.path.insert(0, "/mnt/project-files/dryer27/cad")
import cadquery as cq
import hinge10 as H
V = cq.Vector; DX = 72.5
A = "/mnt/project-files/dryer27/cad/door540/"
P = "/mnt/project-files/dryer24/hp10/out/parts/"
HP = "/mnt/project-files/dryer24/design/step_d2_hp10/hinge_post/"
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v2")
def sv(n, s, back=True):
    s = s.translate(V(-DX, 0, 0)) if back else s
    cq.exporters.export(cq.Workplane(obj=s), f"{O}/{n}.step"); b = s.BoundingBox()
    print(n, len(s.Solids()), s.isValid(), round(s.Volume()), [round(v, 1) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)], flush=True)
import sys as _s
SKIP = len(_s.argv) > 1
for n in () if SKIP else ("hinge_fixed", "hinge_pin", "hinge_bush_1", "hinge_bush_2", "hinge_contact_x2", "hinge_barrel_1", "hinge_barrel_2", "pin_plug_1", "pin_plug_2",
          "plug_lock_screw_bot", "plug_lock_screw_top", "finger_guard", "guard_sleeve_x2", "hinge_screws_M5x4", "tap_box_screw_M3"):
    sv(n, H.L(A + n + ".step"))
sv("hinge_door", H.eyes(H.L(HP + "hinge_door_holes.step").translate(V(DX, 0, 0))))
for n in ("door_band", "door_ring", "door_trim", "glass_foam"):
    _s = H.door_gap(H.L(P + n + ".step").translate(V(DX, 0, 0)))
    if n == "door_trim" and hasattr(H, "trimend"):
        _s = _s.cut(H.trimend())
    sv(n, _s)
