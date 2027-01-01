"""문 방향 전환 확인 (12-28 디자인 조건): 문 묶음 + 앞판에서 옮기는 부품을 문 중심 (x300, z530) 둘레 y 축 180° 로 돌려
남은 부품과 겹침을 봄. 사용: python3 door_swap.py  (hp10/out/parts STEP 을 읽음)"""
import os, json, cadquery as cq
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "parts")
DOOR = ["door_ring", "door_trim", "door_lens", "glass_foam", "glass_pads", "glass_tape", "door_bowl", "door_gasket", "door_magnet", "latch_hook",
        "hinge_door", "hinge_barrel_1", "hinge_barrel_2", "hinge_bush_1", "hinge_bush_2", "pin_plug_1", "pin_plug_2", "hinge_pin"]
MOVE = ["hinge_tap_1", "hinge_tap_2", "hinge_fixed", "finger_guard", "door_seal_soft", "blank_cover", "door_catch", "door_switch", "door_hall", "latch_plug", "sensor_plug"]
ROT = DOOR + MOVE
names = [f[:-5] for f in os.listdir(D) if f.endswith(".step")]
L = lambda n: cq.importers.importStep(os.path.join(D, n + ".step")).val()
rot = {n: L(n).rotate(cq.Vector(300, 0, 530), cq.Vector(300, 1, 530), 180) for n in ROT if n in names}
rest = {n: L(n) for n in names if n not in ROT}
def ov(a, b):
    A, B = a.BoundingBox(), b.BoundingBox()
    return not (A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin or A.zmax < B.zmin or B.zmax < A.zmin)
hits = []
for n, s in rot.items():
    for m, t in rest.items():
        if ov(s, t):
            v = s.intersect(t).Volume()
            if v > 0.01: hits.append((n, m, round(v, 2)))
print("돌린 부품", len(rot), "겹침", len(hits))
for h in sorted(hits, key=lambda h: -h[2]): print(" ", h)
json.dump(hits, open(os.path.join(D, "..", "door_swap.json"), "w"), ensure_ascii=False)
