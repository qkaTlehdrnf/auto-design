"""
자전거 간이 ABS — 대안 형상 5종 개념 CAD (뒷바퀴, 감지 기준 1.0 g).
CadQuery 2.8:  python3 build_variants.py  -> variants/<이름>/ 에 조립체 STEP, GLB, 부품 STL

V2 ball_ramp      : 볼 램프 + 마찰 미끄럼 클러치 + 상승 멈춤 (기준안의 톱니 램프 대체)
V3 tire_roller    : 타이어 옆면 롤러 구동 (링 기어 없음, 보틀 다이나모처럼 시트스테이에 장착)
V4 hydraulic      : 유압 디스크용 해제 카트리지 (호스 중간 삽입, 피스톤 Ø8 행정 4 mm)
V5 rim_noodle     : 림(V) 브레이크용 누들 일체형 해제 모듈 (케이블 행정 6 mm)
V6 electronic     : 전자식 (홀 센서 + 마이크로 서보 + 제어 상자)
기준안(V1)은 ../cad/build_cad.py.
"""
import math, os, runpy, json
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
W = cq.Workplane


def xbox(x0, x1, y0, y1, z0, z1):
    return W("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(r, z0, z1, x=0, y=0, r_in=None):
    c = W("XY").workplane(offset=z0).center(x, y).circle(r)
    if r_in:
        c = c.circle(r_in)
    return c.extrude(z1 - z0)


def spur_gear(teeth, module, thick, bore, z0=0.0):
    ra = module * teeth / 2 + module
    rf = module * teeth / 2 - 1.25 * module
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth; da = 2 * math.pi / teeth
        for frac, r in ((0.00, rf), (0.18, rf), (0.32, ra), (0.50, ra), (0.64, rf), (0.82, rf)):
            pts.append((r * math.cos(a + frac * da), r * math.sin(a + frac * da)))
    g = W("XY").workplane(offset=z0).polyline(pts).close().extrude(thick)
    return g.faces(">Z").workplane().hole(bore) if bore else g


def helix_spring(r, wire_d, pitch, length, z0):
    path = cq.Wire.makeHelix(pitch, length, r)
    prof = W("XZ").center(r, 0).circle(wire_d / 2)
    return prof.sweep(W().add(path), isFrenet=True).translate((0, 0, z0))


def saw_ramp(zb, up, od=24.0, shaft_d=5.0):
    """기준안과 같은 45° 톱니 램프 (구동 멈춤턱 포함)."""
    d = zcyl(od / 2, zb, zb + 3, r_in=shaft_d / 2 + 0.1)
    for k in range(3):
        if up:
            pts, z0 = [(-2, 0), (2, 0), (2, 2)], zb + 3
        else:
            pts, z0 = [(-2, 0), (2, 0), (-2, -2)], zb
        t = W("XZ").polyline(pts).close().extrude(-6.0).translate((0, 5.0, z0)).rotate((0, 0, 0), (0, 0, 1), 120 * k)
        d = d.union(t)
        if up:
            s = W("XZ").polyline([(-4, 0), (-2, 0), (-2, 2), (-4, 2)]).close().extrude(-6.0).translate((0, 5.0, z0)).rotate((0, 0, 0), (0, 0, 1), 120 * k)
            d = d.union(s)
    return d


def latch_group(z_trig, z_lv=46.0, dx=0.0):
    """기준안과 같은 2단 방아쇠 (트리거 핀 x=28+dx, 레버 높이 z_lv)."""
    x_pin = 28.0
    def ycyl(x, z, dia, y0, y1):
        return W("XZ").workplane(offset=-y1).center(x, z).circle(dia / 2).extrude(y1 - y0)
    parts = {
        "trigger_pin": (zcyl(1.5, z_trig, z_lv - 0.1, x=x_pin), "red"),
        "sear1_lever": (xbox(16, 33.5, -2, 2, z_lv, z_lv + 3).cut(ycyl(19, z_lv + 1.5, 3.2, -3, 3)), "red"),
        "sear1_pivot": (ycyl(19, z_lv + 1.5, 3.0, -15.5, 15.5), "gray"),
        "sear1_roller": (ycyl(36, z_lv + 1.5, 4.0, -2, 2), "red"),
        "sear2_lever": (xbox(38.2, 42.2, -2, 2, z_lv - 2, z_lv + 10).cut(ycyl(40.2, z_lv + 8, 3.2, -3, 3)), "red"),
        "sear2_pivot": (ycyl(40.2, z_lv + 8, 3.0, -15.5, 15.5), "gray"),
        "sear2_roller": (ycyl(45, z_lv, 4.0, -2, 2), "red"),
    }
    return {k: (v[0].translate((dx, 0, 0)), v[1]) for k, v in parts.items()}


# ============ V2 볼 램프 + 미끄럼 클러치 ============
def v2_ball_ramp():
    P = {}
    P["pinion_20T"] = (spur_gear(20, 1.0, 3.0, 5.0, z0=-3.0).rotate((0, 0, 0), (0, 0, 1), 9), "gray")
    P["shaft"] = (zcyl(2.5, -4, 41), "gray")
    P["recock_cam"] = (zcyl(5.5, 6, 9, x=1.8).cut(zcyl(2.5, 5, 10)), "purple")
    # 볼 램프: 아래판(축 고정)과 위판(클러치 쪽)에 경사 홈 3개씩, 볼 Ø4 3개 (접촉 반경 8 mm 고정)
    lower = zcyl(12, 9.2, 12.2, r_in=2.6)
    upper = zcyl(12, 13.2, 16.2, r_in=2.6)
    balls = None
    for k in range(3):
        a = 120 * k
        slot_lo = xbox(-3, 3, 5.8, 10.2, 10.2, 12.3).rotate((0, 0, 0), (0, 0, 1), a)
        slot_hi = xbox(-3, 3, 5.8, 10.2, 13.1, 15.2).rotate((0, 0, 0), (0, 0, 1), a)
        lower = lower.cut(slot_lo); upper = upper.cut(slot_hi)
        b = W("XY").sphere(2.0).translate((0, 8, 12.7)).rotate((0, 0, 0), (0, 0, 1), a)
        balls = b if balls is None else balls.union(b)
    P["ball_ramp_lower"] = (lower, "orange")
    P["ball_ramp_upper"] = (upper, "orange")
    P["balls_3x_d4"] = (balls, "silver")
    P["clutch_disc"] = (zcyl(20, 16.2, 18.0, r_in=6), "darkred")
    fw = zcyl(30, 18, 28, r_in=2.6).cut(zcyl(26, 25, 28.1, r_in=14))
    P["flywheel_60x10"] = (fw, "steelblue")
    P["axial_spring"] = (helix_spring(9.5, 0.8, 1.6, 8.0, 28.5), "yellow")
    P["spring_collar"] = (zcyl(7, 37, 39.5, r_in=2.5), "gray")
    P["lift_stop_tube"] = (zcyl(16, 29.0, 40.0, r_in=13), "darkgray")   # 1.0 mm 위에서 상승 멈춤
    P.update(latch_group(28.3, 46.0))
    anchor = (xbox(47.2, 61.2, -5, 5, 44, 52)
              .cut(W("YZ").workplane(offset=52).center(0, 48).circle(3).extrude(5))
              .cut(W("YZ").workplane(offset=56.9).center(0, 48).circle(1.0).extrude(5)))
    P["cable_anchor_slider"] = (anchor, "green")
    P["brake_cable_ref"] = (W("YZ").workplane(offset=53).center(0, 48).circle(0.75).extrude(60), "black")
    cyl = zcyl(36, 2.5, 42).cut(zcyl(33.5, 5, 40))
    box = xbox(-20, 70, -18, 18, 40, 58).cut(xbox(-18, 68, -16, 16, 42, 59))
    housing = (cyl.union(box).cut(zcyl(2.7, 2, 6)).cut(zcyl(2.7, 39.9, 42.1)).cut(zcyl(1.8, 39.9, 42.1, x=28))
               .cut(zcyl(16.1, 39.0, 40.1, r_in=12.9)))
    housing = housing.union(xbox(-20, 20, -38, -18, 52, 58).cut(zcyl(2.75, 51, 59, x=-10, y=-30)).cut(zcyl(2.75, 51, 59, x=10, y=-30)))
    P["housing"] = (housing, "glass")
    P["housing_cover"] = (xbox(-20, 70, -18, 18, 58, 60), "glass")
    return P


# ============ V3 타이어 롤러 구동 ============
def v3_tire_roller():
    """장치 로컬: 축 = +Z, 롤러가 z=0 쪽 끝. 전체를 회전시켜 롤러가 타이어 옆면에 닿게 배치."""
    P = {}
    roller = zcyl(8, -12, 0, r_in=2.5)
    for k in range(24):   # 널링 홈
        roller = roller.cut(xbox(-0.4, 0.4, 7.4, 8.5, -12.5, 0.5).rotate((0, 0, 0), (0, 0, 1), 15 * k))
    P["drive_roller_d16"] = (roller, "darkgray")
    P["shaft"] = (zcyl(2.5, -13, 38), "gray")
    P["ramp_drive"] = (saw_ramp(8.0, True), "orange")
    P["ramp_follower"] = (saw_ramp(13.0, False), "orange")
    fw = zcyl(22, 16, 24, r_in=2.6)
    P["flywheel_44x8"] = (fw, "steelblue")
    P["axial_spring"] = (helix_spring(8.0, 0.7, 1.5, 7.0, 24.5), "yellow")
    P["spring_collar"] = (zcyl(6, 32, 34, r_in=2.5), "gray")
    P["lift_stop_tube"] = (zcyl(14, 25.0, 36.0, r_in=11), "darkgray")
    # 트리거 + 래치 (기준안 래치를 축 방향 끝에 배치)
    P.update(latch_group(24.3, 42.0, dx=-10.0))
    anchor = (xbox(37.2, 51.2, -5, 5, 40, 48)
              .cut(W("YZ").workplane(offset=42).center(0, 44).circle(3).extrude(5))
              .cut(W("YZ").workplane(offset=46.9).center(0, 44).circle(1.0).extrude(5)))
    P["cable_anchor_slider"] = (anchor, "green")
    P["brake_cable_ref"] = (W("YZ").workplane(offset=43).center(0, 44).circle(0.75).extrude(60), "black")
    cyl = zcyl(28, 2.5, 38).cut(zcyl(25.5, 5, 36))
    box = xbox(-14, 66, -18, 18, 36, 54).cut(xbox(-12, 64, -16, 16, 38, 55))
    housing = cyl.union(box).cut(zcyl(2.7, 2, 6)).cut(zcyl(2.7, 35.9, 38.1)).cut(zcyl(1.8, 35.9, 38.1, x=18.0)).cut(zcyl(14.1, 35, 36.1, r_in=10.9))
    P["housing"] = (housing, "glass")
    P["housing_cover"] = (xbox(-14, 66, -18, 18, 54, 56), "glass")
    # 피벗 클램프 (시트스테이에 물리고, 스프링으로 롤러를 타이어에 누름)
    arm = xbox(-8, 8, 28, 70, 10, 22).cut(zcyl(4.1, 9, 23, y=62))
    P["pivot_arm"] = (arm, "darkgray")
    P["pivot_bolt"] = (zcyl(4, 4, 28, y=62), "gray")
    clamp = (xbox(-8, 8, 56, 76, 4, 9.5).union(xbox(-8, 8, 56, 76, 22.5, 28)).cut(zcyl(4.1, 3, 29, y=62))
             .union(zcyl(12, 4, 28, y=84, r_in=8.2)))
    P["seatstay_clamp"] = (clamp, "darkgray")
    P["seatstay_ref"] = (zcyl(8, -20, 50, y=84), "black")
    P["press_spring"] = (helix_spring(3, 0.8, 2.0, 14, 0).rotate((0, 0, 0), (1, 0, 0), 90).translate((12.5, 64, 16)), "yellow")
    return P


# ============ V4 유압 해제 카트리지 ============
def v4_hydraulic():
    P = {}
    body = xbox(0, 44, -12, 12, 0, 22)
    body = body.cut(W("YZ").workplane(offset=-1).center(0, 8).circle(2.0).extrude(46))           # 오일 통로
    body = body.cut(W("XY").workplane(offset=8).center(22, 0).circle(4.05).extrude(15))         # 해제 피스톤 보어 Ø8
    body = body.cut(W("YZ").workplane(offset=-1).center(0, 8).circle(3.2).extrude(7))           # 입구 포트
    body = body.cut(W("YZ").workplane(offset=38).center(0, 8).circle(3.2).extrude(7))           # 출구 포트
    body = body.cut(W("XZ").workplane(offset=-13).center(22, 13).circle(1.55).extrude(26))      # 래치 핀 구멍
    P["cartridge_body_alu"] = (body, "glass")
    piston = (zcyl(4.0, 8.5, 15.0, x=22).cut(W("XZ").workplane(offset=-5).center(22, 13).circle(1.6).extrude(10))
              .cut(zcyl(4.1, 9.0, 10.2, x=22, r_in=3.2)))
    P["relief_piston_d8"] = (piston, "silver")
    P["piston_oring"] = (W("XY").workplane(offset=9.0).center(22, 0).circle(4.0).circle(3.2).extrude(1.2), "black")
    P["latch_pin_d3"] = (W("XZ").workplane(offset=-14).center(22, 13).circle(1.5).extrude(28), "red")
    P["return_spring"] = (helix_spring(2.6, 0.6, 1.4, 6.0, 15.3).translate((22, 0, 0)), "yellow")
    P["end_plug"] = (zcyl(4.05, 21.8, 23.0, x=22).union(zcyl(6, 22, 24, x=22)), "gray")
    P["latch_lever"] = (xbox(19, 25, 14, 40, 11, 15), "red")
    P["link_rod_ref"] = (W("XZ").workplane(offset=-70).center(22, 13).circle(1.0).extrude(30), "black")
    for nm, x0 in (("hose_in_ref", -40), ("hose_out_ref", 44)):
        P[nm] = (W("YZ").workplane(offset=x0).center(0, 8).circle(2.5).extrude(40), "black")
    return P


# ============ V5 림 브레이크 누들 일체형 ============
def v5_rim_noodle():
    P = {}
    tube = W("YZ").circle(8).circle(6.2).extrude(52)
    tube = tube.cut(xbox(23, 36, -3, 3, 5, 9))                       # 래치 창
    P["module_tube"] = (tube, "glass")
    P["inner_sleeve_slider"] = (W("YZ").workplane(offset=8).circle(6.0).circle(1.2).extrude(16), "green")
    P["latch_pawl"] = (xbox(24.5, 34.5, -2.5, 2.5, 5.3, 10.0).cut(W("XZ").workplane(offset=-3).center(33.0, 8.5).circle(0.85).extrude(6)), "red")
    P["pawl_pivot"] = (W("XZ").workplane(offset=-5).center(33.0, 8.5).circle(0.8).extrude(10), "gray")
    P["reset_spring"] = (helix_spring(4.5, 0.6, 2.0, 18, 0).rotate((0, 0, 0), (0, 1, 0), 90).translate((24.4, 0, 0)), "yellow")
    P["end_cap_in"] = (W("YZ").workplane(offset=-3).circle(8).circle(1.2).extrude(3).union(W("YZ").circle(6.15).circle(1.2).extrude(1.5)), "gray")
    P["end_cap_out"] = (W("YZ").workplane(offset=52).circle(8).circle(2.6).extrude(3).union(W("YZ").workplane(offset=50.5).circle(6.15).circle(2.6).extrude(1.5)), "gray")
    # 누들(굽은 관) 참고 형상
    path = W("XY").moveTo(54, 0).lineTo(70, 0).radiusArc((95, -25), 25)
    noodle = W("YZ").workplane(offset=54).circle(2.5).sweep(path)
    P["noodle_ref"] = (noodle, "silver")
    P["cable_ref"] = (W("YZ").workplane(offset=-40).circle(0.75).extrude(100), "black")
    P["trigger_link_ref"] = (W("XY").workplane(offset=10).center(27, 0).circle(1.0).extrude(30), "black")
    return P


# ============ V6 전자식 ============
def v6_electronic():
    P = {}
    rotor = (W("XY").circle(80).circle(17.2).extrude(1.8).faces(">Z").workplane().polarArray(22, 0, 360, 6).hole(5)
             .cut(W("XY").polarArray(55, 15, 360, 12).circle(4).extrude(2)))
    P["rotor_160_ref"] = (rotor, "silver")
    P["hall_sensor_m8"] = (zcyl(4, 4, 24, x=55 * math.cos(math.radians(15)), y=55 * math.sin(math.radians(15))), "black")
    P["sensor_bracket"] = (xbox(46, 70, 6, 24, 22, 26).cut(zcyl(4.1, 21, 27, x=53.1, y=14.2)), "darkgray")
    box = xbox(90, 170, -20, 20, 4, 28).cut(xbox(92, 168, -18, 18, 6, 29)).cut(W("YZ").workplane(offset=167).center(-11, 12).circle(1.0).extrude(4))
    P["controller_box"] = (box, "glass")
    P["controller_lid"] = (xbox(90, 170, -20, 20, 28, 30), "glass")
    P["pcb"] = (xbox(94, 120, -16, 16, 7, 8.6), "green")
    P["mcu_chip"] = (xbox(102, 110, -4, 4, 8.6, 10), "black")
    P["battery_18350"] = (W("YZ").workplane(offset=124).center(8, 16).circle(9).extrude(35), "purple")
    P["micro_servo"] = (xbox(124, 147, -17, -5, 6, 18), "steelblue")
    P["servo_horn"] = (xbox(133, 135, -17, -3, 18.2, 19.7), "gray")
    P["cable_anchor_slider"] = (xbox(150, 166, -16, -6, 8, 16), "green")
    P["brake_cable_ref"] = (W("YZ").workplane(offset=166).center(-11, 12).circle(0.75).extrude(50), "black")
    P["sensor_wire_ref"] = (W("XY").moveTo(53.1, 14.2).lineTo(92, 14.2).wire().sweep if False else W("YZ").workplane(offset=57).center(14.2, 20).circle(0.8).extrude(35), "black")
    return P


RGB = {"gray": (0.55, 0.55, 0.58), "darkgray": (0.35, 0.35, 0.37), "silver": (0.75, 0.75, 0.78),
       "orange": (0.95, 0.55, 0.15), "steelblue": (0.27, 0.51, 0.71), "yellow": (0.95, 0.85, 0.2),
       "red": (0.85, 0.2, 0.2), "green": (0.2, 0.65, 0.3), "black": (0.1, 0.1, 0.1), "purple": (0.55, 0.3, 0.75),
       "darkred": (0.5, 0.15, 0.1), "glass": (0.8, 0.8, 0.8)}

VARIANTS = {"V2_ball_ramp": v2_ball_ramp, "V3_tire_roller": v3_tire_roller, "V4_hydraulic": v4_hydraulic,
            "V5_rim_noodle": v5_rim_noodle, "V6_electronic": v6_electronic}

if __name__ == "__main__":
    import itertools
    summary = {}
    for vname, fn in VARIANTS.items():
        parts = fn()
        out = os.path.join(HERE, vname); os.makedirs(os.path.join(out, "parts"), exist_ok=True)
        asm = cq.Assembly(name=vname)
        for n, (s, c) in parts.items():
            col = cq.Color(*RGB[c], 0.3) if c == "glass" else cq.Color(*RGB[c])
            asm.add(s, name=n, color=col)
            tol = 0.2 if "spring" in n else 0.05
            cq.exporters.export(s, os.path.join(out, "parts", f"{n}.stl"), tolerance=tol, angularTolerance=0.3)
        asm.export(os.path.join(out, f"{vname}.step"))
        asm.export(os.path.join(out, f"{vname}.glb"))
        # 간섭 검사 (참고 부품 제외)
        clash = []
        keys = [k for k in parts if not k.endswith("_ref")]
        for a, b in itertools.combinations(keys, 2):
            try:
                v = parts[a][0].val().intersect(parts[b][0].val()).Volume()
                if v > 0.05: clash.append((a, b, round(v, 2)))
            except Exception as e:
                clash.append((a, b, "err"))
        bb = cq.Workplane().add([parts[k][0].val() for k in keys]).val()
        comp = cq.Compound.makeCompound([parts[k][0].val() for k in keys]).BoundingBox()
        dens = {"glass": 2.7e-6, "darkred": 1.2e-6, "green": 1.4e-6, "purple": 2.5e-6, "black": 1.5e-6}
        mass = sum(parts[k][0].val().Volume() * dens.get(parts[k][1], 7.85e-6) for k in keys)
        summary[vname] = dict(parts=len(keys), bbox_mm=[round(comp.xlen), round(comp.ylen), round(comp.zlen)],
                              mass_g=round(mass * 1000), clashes=clash)
        print(vname, summary[vname], flush=True)
    json.dump(summary, open(os.path.join(HERE, "summary.json"), "w"), indent=1)
