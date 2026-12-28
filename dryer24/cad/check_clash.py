"""부품 간 겹침(간섭) 검사: STEP 을 읽어 bbox 가 겹치는 쌍만 불리언 교집합 부피 계산."""
import os, json, itertools
import cadquery as cq
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parts")
shapes = {f[:-5]: cq.importers.importStep(os.path.join(P, f)).val() for f in sorted(os.listdir(P)) if f.endswith(".step")}
for n, s in shapes.items():
    sol = s.Solids()
    if len(sol) > 1:
        print("multi", n, [round(x.Volume()) for x in sol])
# 의도된 접촉 (끼워맞춤/접합) 은 따로 표시
INTENDED = {frozenset(p) for p in [("drum", "drum_lifters_PP"), ("bearing_6204", "rear_bulkhead"), ("bearing_6204", "drum"),
            ("drum", "trunnion_eclip"), ("motor_quarterHP", "motor_pulley_4PJ"), ("motor_quarterHP", "blower_impeller_D150"),
            ("drum", "drum_belt_4PJ2390"), ("drum_belt_4PJ2390", "motor_pulley_4PJ"), ("drum_belt_4PJ2390", "idler_pulley"),
            ("idler_arm", "idler_pulley"), ("heater_coil", "heater_insulator"), ("heater_box", "heater_insulator"),
            ("highlimit_thermostat", "heater_box"), ("thermal_fuse", "heater_box"), ("motor_quarterHP", "motor_mount"),
            ("controller_pcb", "control_box"), ("ntc_exhaust", "blower_outlet_transition"), ("ntc_heater_outlet", "inlet_plenum"), ("door_hinge", "door")]}
res = []
names = list(shapes)
for a, b in itertools.combinations(names, 2):
    ba, bb = shapes[a].BoundingBox(), shapes[b].BoundingBox()
    if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
        continue
    try:
        v = shapes[a].intersect(shapes[b]).Volume()
    except Exception as e:
        v = -1
    if abs(v) > 1.0:
        res.append(dict(a=a, b=b, mm3=round(v, 1), intended=frozenset((a, b)) in INTENDED))
for r in res:
    print(("OK  " if r["intended"] else "BAD ") + f'{r["a"]} x {r["b"]}: {r["mm3"]} mm3')
json.dump(res, open(os.path.join(os.path.dirname(P), "clash.json"), "w"), indent=1)
