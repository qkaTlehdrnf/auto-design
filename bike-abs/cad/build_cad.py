"""
자전거 간이 ABS (기계식 플라이휠 잠김 해제 장치) — 개념 CAD, 케이블 디스크 브레이크용.
CadQuery 2.8로 실행:  python3 build_cad.py   ->  STEP / STL 출력

좌표계 (mm): 바퀴 축 = Z축, +Z = 바깥쪽(포크 쪽). 로터면 z = 0..1.8.
장치의 피니언 축은 바퀴 축에서 X 방향으로 110 mm 떨어진 곳에 Z축과 평행.

분석으로 정한 값 (문서 "분석 결과" 절):
  임계 감속 1.0 g, 증속비 10 (링 기어 200T : 피니언 20T, 모듈 1),
  플라이휠 Ø60 x 10 강철 (약 220 g), 램프 45°, 트리거 각 0.04 rad,
  케이블 앵커 해제 행정 4 mm, 2단 방아쇠 래치.
3D 검증(MuJoCo)으로 반영한 수정: 램프 구동 멈춤턱 추가, 축방향 스프링 예압 5.4 N (원래 3.6 N은 0.7 g에서 작동).
"""
import math, os
import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))
MOD = 1.0                    # 기어 모듈
RING_T, PIN_T = 200, 20      # 증속비 10
RING_PD, PIN_PD = MOD * RING_T, MOD * PIN_T
CX = RING_PD / 2 + PIN_PD / 2  # 피니언 중심 거리 = 110
SHAFT_D = 5.0
FW_D, FW_T = 60.0, 10.0
RAMP_R, RAMP_H = 8.0, 2.0    # 램프 평균 반경, 높이 (45°)
STROKE = 4.0                 # 케이블 앵커 해제 행정


def spur_gear(teeth, module, thick, bore, z0=0.0):
    """간이 사다리꼴 치형 스퍼 기어 (개념용, 인볼류트 아님)."""
    ra = module * teeth / 2 + module          # 이끝원
    rf = module * teeth / 2 - 1.25 * module   # 이뿌리원
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        da = 2 * math.pi / teeth
        for frac, r in ((0.00, rf), (0.18, rf), (0.32, ra), (0.50, ra), (0.64, rf), (0.82, rf)):
            pts.append((r * math.cos(a + frac * da), r * math.sin(a + frac * da)))
    g = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(thick)
    if bore:
        g = g.faces(">Z").workplane().hole(bore)
    return g


def ramp_disc(z0, teeth_up=True, od=24.0, base=3.0):
    """세 개의 45° 경사 톱니를 가진 램프 캠 원판."""
    d = cq.Workplane("XY").workplane(offset=z0).circle(od / 2).circle(SHAFT_D / 2 + 0.1).extrude(base)
    zf = z0 + base if teeth_up else z0
    sgn = 1 if teeth_up else -1
    for k in range(3):
        prof = (cq.Workplane("XZ").polyline([(-RAMP_H, 0), (RAMP_H, 0), (RAMP_H, sgn * RAMP_H)]).close()
                .extrude(-6.0)                        # 반경 방향 폭 6 mm
                .translate((0, RAMP_R - 3.0, zf)))
        d = d.union(prof.rotate((0, 0, 0), (0, 0, 1), 120 * k + 90))
    return d


def helix_spring(r, wire_d, pitch, length, z0):
    path = cq.Wire.makeHelix(pitch, length, r)
    prof = cq.Workplane("XZ").center(r, 0).circle(wire_d / 2)
    spring = prof.sweep(cq.Workplane().add(path), isFrenet=True)
    return spring.translate((0, 0, z0))


# ---------------- 바퀴 쪽 기준 부품 (참고용) ----------------
hub = cq.Workplane("XY").workplane(offset=-30).circle(17).extrude(30)
rotor = (cq.Workplane("XY").circle(80).circle(17.2).extrude(1.8)
         .faces(">Z").workplane().polarArray(22, 0, 360, 6).hole(5))
rotor = rotor.cut(cq.Workplane("XY").polarArray(55, 15, 360, 12).circle(4).extrude(2))   # 경량 구멍

# ---------------- 구동 링 기어 (로터 볼트에 함께 체결, 로터 밖 반경) ----------------
ring = spur_gear(RING_T, MOD, 3.0, None, z0=-3.0)
ring = ring.cut(cq.Workplane("XY").workplane(offset=-3).circle(RING_PD / 2 - 6).extrude(3))
spider = cq.Workplane("XY").workplane(offset=-3).circle(27).circle(17.2).extrude(3)
for k in range(3):
    arm = (cq.Workplane("XY").workplane(offset=-3).center((27 + RING_PD / 2 - 6) / 2, 0)
           .rect(RING_PD / 2 - 6 - 27 + 2, 10).extrude(3).rotate((0, 0, 0), (0, 0, 1), 120 * k + 30))
    spider = spider.union(arm)
spider = spider.faces(">Z").workplane().polarArray(22, 0, 360, 6).hole(5.2)
drive_ring = ring.union(spider)

# ---------------- 장치 (피니언 축 기준 로컬 좌표, 마지막에 X=110 으로 이동) ----------------
# Z 적층: 피니언 -3..0 | 하우징 벽 2.5..5 (로터 면 1.8 위) | 재장전 캠 6..9 | 램프 10..18 | 플라이휠 18..28
#         | 비틀림 스프링 28.5..36.5 | 칼라 37..39.5 | 하우징 덮개 40..42 | 래치실 42..58 | 커버 58..60
def ycyl(x, z, d, y0, y1):
    """Y축 방향 원통 (피벗 핀, 롤러)."""
    y0, y1 = min(y0, y1), max(y0, y1)
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)

def xbox(x0, x1, y0, y1, z0, z1):
    y0, y1 = min(y0, y1), max(y0, y1)
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

pinion = spur_gear(PIN_T, MOD, 3.0, SHAFT_D, z0=-3.0).rotate((0, 0, 0), (0, 0, 1), 180 / PIN_T)  # 반 피치 위상 맞춤
shaft = cq.Workplane("XY").workplane(offset=-4).circle(SHAFT_D / 2).extrude(45)          # z -4..41
recock_cam = (cq.Workplane("XY").workplane(offset=6).center(1.8, 0).circle(5.5).extrude(3)
              .cut(cq.Workplane("XY").workplane(offset=5).circle(SHAFT_D / 2).extrude(5)))
pawl = xbox(10, 26, -6.5, -3.5, 6, 9).union(cq.Workplane("XY").workplane(offset=5.2).center(24, -5).circle(1.5).extrude(4.6))

def ramp(z_base_bottom, up):
    """45° 톱니 3개 램프 캠. up=True: 바닥판 위로 톱니(축 고정), False: 판 아래로 상보 톱니(플라이휠 쪽)."""
    base = 3.0
    zb = z_base_bottom
    d = cq.Workplane("XY").workplane(offset=zb).circle(12).circle(SHAFT_D / 2 + 0.1).extrude(base)
    for k in range(3):
        if up:   # 판 위면(zb+base)에서 위로: 경사가 +접선 방향으로 상승
            pts = [(-RAMP_H, 0), (RAMP_H, 0), (RAMP_H, RAMP_H)]; z0 = zb + base
        else:    # 판 아래면(zb)에서 아래로: 위 톱니의 상보 형상 (빗면 맞닿음)
            pts = [(-RAMP_H, 0), (RAMP_H, 0), (-RAMP_H, -RAMP_H)]; z0 = zb
        tooth = (cq.Workplane("XZ").polyline(pts).close().extrude(-6.0)
                 .translate((0, RAMP_R - 3.0, z0)).rotate((0, 0, 0), (0, 0, 1), 120 * k))
        d = d.union(tooth)
        if up:   # 구동 멈춤턱: 가속 시 플라이휠을 미는 수직면 (3D 검증에서 누락 발견 -> 추가)
            stop = (cq.Workplane("XZ").polyline([(-2 * RAMP_H, 0), (-RAMP_H, 0), (-RAMP_H, RAMP_H), (-2 * RAMP_H, RAMP_H)])
                    .close().extrude(-6.0).translate((0, RAMP_R - 3.0, z0)).rotate((0, 0, 0), (0, 0, 1), 120 * k))
            d = d.union(stop)
    return d
ramp_drive = ramp(10.0, True)        # 10..13 판 + 13..15 톱니
ramp_follow = ramp(15.0, False)      # 13..15 톱니 + 15..18 판 (플라이휠과 일체)
z_fw = 18.0
flywheel = (cq.Workplane("XY").workplane(offset=z_fw).circle(FW_D / 2).circle(SHAFT_D / 2 + 0.1).extrude(FW_T)
            .cut(cq.Workplane("XY").workplane(offset=z_fw + FW_T - 3).circle(FW_D / 2 - 4).circle(14).extrude(3)))
# 축방향 스프링 (2026-12-06 재설계): 3D 검증 값(예압 5.4 N, 강성 2 N/mm)에 맞춤.
# 피아노선 d0.9, 평균경 9 (지수 10), 유효 4.5권 + 양끝 1권씩, 자유장 11.2 -> 조립장 8.5 (예압 2.7 mm).
# 이전 값(d0.8, 평균경 19)은 강성 0.12 N/mm라 5.4 N을 낼 수 없었고, 지름이 칼라(14)보다 커서 칼라에 걸리지도 않았음.
SPR_D, SPR_WIRE, SPR_LEN = 9.0, 0.9, 8.5
torsion_spring = helix_spring(r=SPR_D / 2, wire_d=SPR_WIRE, pitch=SPR_LEN / 6.5, length=SPR_LEN - SPR_WIRE, z0=z_fw + FW_T + 0.5 + SPR_WIRE / 2)
collar = cq.Workplane("XY").workplane(offset=37).circle(7).circle(SHAFT_D / 2).extrude(2.5)

# 하우징: 플라이휠 원통부 + 위쪽 래치실 + 포크 장착 탭 + 커버
CYL_R = FW_D / 2 + 6
cyl = (cq.Workplane("XY").workplane(offset=2.5).circle(CYL_R).extrude(42 - 2.5)
       .cut(cq.Workplane("XY").workplane(offset=5).circle(CYL_R - 2.5).extrude(35)))
import sys as _sys; _sys.path.insert(0, OUT)
from latch_geom import *   # 래치 치수 (2026-12-06 재설계)
box = xbox(-20, 70, -18, 18, 40, BOX_Z_IN[1]).cut(xbox(-18, 68, -16, 16, 42, BOX_Z_IN[1] + 1))   # 래치실 높이 키움 (58 -> 80)
housing = cyl.union(box)
housing = housing.cut(cq.Workplane("XY").workplane(offset=2).circle(SHAFT_D / 2 + 0.2).extrude(4))      # 하부 베어링 자리
housing = housing.cut(cq.Workplane("XY").workplane(offset=39.9).circle(SHAFT_D / 2 + 0.2).extrude(2.2))  # 상부 베어링 자리
housing = housing.cut(cq.Workplane("XY").workplane(offset=39.9).center(28, 0).circle(1.8).extrude(2.2))  # 트리거 핀 구멍
housing = housing.cut(cq.Workplane("YZ").workplane(offset=67).center(0, 48).circle(1.2).extrude(4))     # 케이블 출구
tab = xbox(-20, 20, -38, -18, 52, 58)
tab = tab.cut(cq.Workplane("XY").workplane(offset=51).pushPoints([(-10, -30), (10, -30)]).circle(2.75).extrude(8))
housing = housing.union(tab)
# 2단 피벗 핀 받침 리브 2장 (800 N 이 핀을 굽히지 않도록 판 바로 바깥에서 받침)
for sg in (1, -1):
    rib = xbox(RIB_X[0], RIB_X[1], sg * RIB_Y[0], sg * RIB_Y[1], 41.9, P2[1] + 5)
    housing = housing.union(rib)
housing = housing.cut(ycyl(P2[0], P2[1], 5.0, -RIB_Y[1] - 0.1, RIB_Y[1] + 0.1))      # 핀 구멍 (H7/g6)
stop_boss = cq.Workplane("XY").workplane(offset=41.9).center(STOP_X, 0).circle(2.0).extrude(6.1)
housing = housing.union(stop_boss).cut(cq.Workplane("XY").workplane(offset=41).center(STOP_X, 0).circle(1.25).extrude(8))
housing_cover = xbox(-20, 70, -18, 18, BOX_Z_IN[1], BOX_Z_IN[1] + 2)

# 트리거 핀: 플라이휠 림 위(반경 28)에서 래치실로. 플라이휠이 램프를 타고 오르면 1단 레버를 밀어 올림
trigger_pin = cq.Workplane("XY").workplane(offset=z_fw + FW_T + 0.3).center(TRIG_X, 0).circle(1.5).extrude(S1_Z0 - TRIG_GAP - (z_fw + FW_T + 0.3))

# ---- 2단 롤러 방아쇠 (2026-12-06 재설계, 치수는 latch_geom.py) ----
def yprism(pts, y0, y1):
    y0, y1 = min(y0, y1), max(y0, y1)
    return cq.Workplane("XZ").workplane(offset=-y1).polyline(pts).close().extrude(y1 - y0)
# 1단 레버: 막대 + 피벗 보스 + 롤러 클레비스
sear1 = (xbox(P1[0], 29, -S1_Y, S1_Y, S1_Z0, S1_Z1).union(ycyl(P1[0], P1[1], 7.0, -S1_Y, S1_Y)))
for sg in (1, -1):
    sear1 = sear1.union(xbox(28, R1C[0], sg * 1.6, sg * S1_Y, S1_Z0, S1_Z1)).union(ycyl(R1C[0], R1C[1], 5.0, sg * 1.6, sg * S1_Y))
sear1 = sear1.cut(ycyl(P1[0], P1[1], 3.0, -5, 5)).cut(ycyl(R1C[0], R1C[1], 3.0, -5, 5))
sear1_pivot = ycyl(P1[0], P1[1], 3.0, -15.5, 15.5)
roller1 = ycyl(R1C[0], R1C[1], 2 * R1_R, -R1_W / 2, R1_W / 2).cut(ycyl(R1C[0], R1C[1], 3.0, -3, 3))   # 683ZZ
roller1_axle = ycyl(R1C[0], R1C[1], 3.0, -S1_Y, S1_Y)
sear1_stop = cq.Workplane("XY").workplane(offset=42).center(STOP_X, 0).circle(1.25).extrude(S1_Z0 - 42)   # M3 정지 나사
# 2단 레버: 양쪽 판 + 꼬리 기둥
sear2 = xbox(TAIL_X0, TAIL_X1, -PLATE_Y[1], PLATE_Y[1], TAIL_Z0, TAIL_Z1)
for sg in (1, -1):
    ya, yb = sorted((sg * PLATE_Y[0], sg * PLATE_Y[1]))
    plate = (ycyl(P2[0], P2[1], 10.0, ya, yb).union(ycyl(R2C[0], R2C[1], 8.0, ya, yb))
             .union(xbox(P2[0], R2C[0], ya, yb, 55.0, 60.0)))
    sear2 = sear2.union(plate)
sear2 = sear2.cut(ycyl(P2[0], P2[1], 5.0, -8, 8)).cut(ycyl(R2C[0], R2C[1], 4.0, -8, 8))
sear2_pivot = ycyl(P2[0], P2[1], 5.0, -RIB_Y[1], RIB_Y[1])
roller2 = ycyl(R2C[0], R2C[1], 2 * R2_R, -R2_W / 2, R2_W / 2).cut(ycyl(R2C[0], R2C[1], 4.0, -5, 5))   # 니들 롤러
roller2_axle = ycyl(R2C[0], R2C[1], 4.0, -PLATE_Y[1], PLATE_Y[1])

# 케이블 앵커 슬라이더 + 걸림 톱니 (해제되면 +X 로 4 mm 이동). 앵커와 톱니는 침탄 경화강.
anchor = (xbox(ANCHOR[0], ANCHOR[1], -5, 5, ANCHOR[2], ANCHOR[3])
          .union(yprism(TOOTH, -TOOTH_Y, TOOTH_Y))
          .cut(cq.Workplane("YZ").workplane(offset=52).center(0, 48).circle(3).extrude(5))      # 배럴 자리
          .cut(cq.Workplane("YZ").workplane(offset=56.9).center(0, 48).circle(1.0).extrude(5)))  # 케이블 통로
cable = cq.Workplane("YZ").workplane(offset=53).center(0, 48).circle(0.75).extrude(60)
barrel = cq.Workplane("YZ").workplane(offset=53).center(0, 48).circle(2.8).extrude(3.5)
damper = (cq.Workplane("YZ").workplane(offset=49).center(11, 48).circle(3).extrude(14)
          .union(cq.Workplane("YZ").workplane(offset=63).center(11, 48).circle(1.2).extrude(4)))

device_parts = {
    "pinion_20T": (pinion, "gray"), "shaft": (shaft, "gray"), "recock_cam": (recock_cam, "purple"),
    "recock_pawl": (pawl, "purple"), "ramp_drive": (ramp_drive, "orange"), "ramp_follower": (ramp_follow, "orange"),
    "flywheel_60x10": (flywheel, "steelblue"), "axial_spring": (torsion_spring, "yellow"),
    "spring_collar": (collar, "gray"), "trigger_pin": (trigger_pin, "red"),
    "sear1_lever": (sear1, "red"), "sear1_pivot": (sear1_pivot, "gray"), "sear1_roller": (roller1, "red"), "sear1_roller_axle": (roller1_axle, "gray"), "sear1_stop_screw": (sear1_stop, "gray"),
    "sear2_lever": (sear2, "red"), "sear2_pivot": (sear2_pivot, "gray"), "sear2_roller": (roller2, "red"), "sear2_roller_axle": (roller2_axle, "gray"),
    "cable_anchor_slider": (anchor, "green"), "cable_barrel_ref": (barrel, "black"), "brake_cable_ref": (cable, "black"),
    "reapply_damper": (damper, "purple"), "housing": (housing, "lightgray"), "housing_cover": (housing_cover, "lightgray"),
}
wheel_parts = {"hub_ref": (hub, "darkgray"), "rotor_160_ref": (rotor, "silver"), "drive_ring_200T": (drive_ring, "gray")}

RGB = {"gray": (0.55, 0.55, 0.58), "darkgray": (0.35, 0.35, 0.37), "silver": (0.75, 0.75, 0.78),
       "orange": (0.95, 0.55, 0.15), "steelblue": (0.27, 0.51, 0.71), "yellow": (0.95, 0.85, 0.2),
       "red": (0.85, 0.2, 0.2), "green": (0.2, 0.65, 0.3), "black": (0.1, 0.1, 0.1), "purple": (0.55, 0.3, 0.75)}
asm = cq.Assembly(name="bike_abs_concept")
for name, (shape, col) in wheel_parts.items():
    asm.add(shape, name=name, color=cq.Color(*RGB[col]))
dev = cq.Assembly(name="abs_unit")
for name, (shape, col) in device_parts.items():
    if name.startswith("housing"):
        dev.add(shape, name=name, color=cq.Color(0.8, 0.8, 0.8, 0.35))
    else:
        dev.add(shape, name=name, color=cq.Color(*RGB[col]))
asm.add(dev, name="abs_unit", loc=cq.Location((CX, 0, 0)))

os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
asm.save(os.path.join(OUT, "bike_abs_assembly.step"))
asm.export(os.path.join(OUT, "bike_abs_assembly.glb"))
for name, (shape, _) in {**device_parts, "drive_ring_200T": wheel_parts["drive_ring_200T"]}.items():
    cq.exporters.export(shape, os.path.join(OUT, "parts", f"{name}.step"))
    tol = 0.2 if name == "axial_spring" else 0.05
    cq.exporters.export(shape, os.path.join(OUT, "parts", f"{name}.stl"), tolerance=tol, angularTolerance=0.3)

# 질량 확인
fw_vol = flywheel.val().Volume() + ramp_follow.val().Volume()
print("flywheel+follower mass g (steel)", round(fw_vol * 7.85e-3, 1))
bb = asm.toCompound().BoundingBox()
print("assembly bbox mm", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
hb = housing.union(housing_cover).val().BoundingBox()
print("housing bbox mm", round(hb.xlen, 1), round(hb.ylen, 1), round(hb.zlen, 1))
