"""래치(2단 롤러 방아쇠) 검증: 힘 계산 + 풀림 동작(준정적 기구 해석) + 풀림 시간 추정 + 영상/그래프.
치수는 ../cad/latch_geom.py 하나만 씀 (CAD 와 같은 값). 실행: python latch_sim.py  -> 같은 폴더에 결과.
"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly
from shapely.geometry import Point, box, Polygon
from shapely.ops import unary_union, nearest_points
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad"))
from latch_geom import *   # noqa

plt.rcParams["font.family"] = ["NanumGothic", "Noto Sans CJK KR", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
TOL = 1e-4   # 겹침 판정 (mm^2)

# ---------- 2D 단면 형상 (XZ, 잠긴 자세) ----------
circ = lambda c, r: Point(c).buffer(r, 64)
S1 = unary_union([box(P1[0], S1_Z0, 29, S1_Z1), circ(P1, 3.5), box(28, S1_Z0, R1C[0], S1_Z1), circ(R1C, 2.5)])
R1 = circ(R1C, R1_R)
SEAR1 = unary_union([S1, R1])
POST = box(TAIL_X0, TAIL_Z0, TAIL_X1, TAIL_Z1)
PLATES = unary_union([circ(P2, 5), circ(R2C, 4), box(P2[0], 55, R2C[0], 60)])
R2 = circ(R2C, R2_R)
BODY = box(ANCHOR[0], ANCHOR[2], ANCHOR[1], ANCHOR[3])
TOOTH_P = Polygon(TOOTH)
TOP = box(-20, BOX_Z_IN[1], 80, BOX_Z_IN[1] + 5)

rot = lambda g, a, o: affinity.rotate(g, a, origin=o, use_radians=True)
mv = lambda g, s: affinity.translate(g, xoff=s)
hit = lambda a, b: a.intersection(b).area > TOL

def sear2_parts(phi):
    return rot(POST, phi, P2), rot(PLATES, phi, P2), rot(R2, phi, P2)

def sear1_blocked(psi, phi):
    post, _, _ = sear2_parts(phi)
    return hit(rot(SEAR1, psi, P1), post)

def min_psi(phi, lo):
    """sear2 자세 phi 에서 1단 레버가 꼬리와 겹치지 않는 최소 각 (스프링이 눌러 내림)."""
    if not sear1_blocked(lo, phi):
        return lo
    a, b = lo, 1.2
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if sear1_blocked(m, phi) else (a, m)
    return b

def min_phi(s, lo):
    """앵커 행정 s 에서 2단 롤러가 톱니/앵커와 겹치지 않는 최소 각 (톱니가 밀어 올림)."""
    tooth, body = mv(TOOTH_P, s), mv(BODY, s)
    def blocked(phi):
        _, plates, r2 = sear2_parts(phi)
        return hit(r2, tooth) or hit(r2, body) or hit(plates, body)
    if not blocked(lo):
        return lo
    a, b = lo, 1.5
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if blocked(m) else (a, m)
    return b

def contact_moment_on_sear1(psi, phi):
    """꼬리가 1단 롤러를 미는 힘의 방향으로 본 P1 모멘트 부호(+ = 들어 올림 = 스스로 풀림)."""
    post, _, _ = sear2_parts(phi)
    c = np.array(affinity.rotate(Point(R1C), psi, origin=P1, use_radians=True).coords[0])
    p_post, _ = nearest_points(post, Point(c))
    n = c - np.array(p_post.coords[0])
    n = n / (np.linalg.norm(n) + 1e-12)
    r = c - np.array(P1)
    return float(r[0] * n[1] - r[1] * n[0]), n

# ---------- 1. 힘 계산 ----------
h_tail = R1C[1] - P2[1]                       # 꼬리 접촉 높이 (P2 기준)
F1 = F_CABLE * E2 / h_tail                    # 1단 롤러 하중
Lt = TRIG_X - P1[0]
statics = dict(cable_N=F_CABLE, e2_mm=E2, sear2_open_moment_Nmm=F_CABLE * E2, tail_arm_mm=h_tail,
               R1_load_N=round(F1, 1), R2_load_N=F_CABLE, P2_pin_load_N=F_CABLE,
               trigger_arm_mm=Lt, trigger_force_nominal_N=round(SEAR_SPRING_NMM / Lt, 2),
               note="1단은 사점(힘선이 P1 통과)이라 케이블 하중의 영향은 e1 오차 x F1 만큼만 생김")

# ---------- 2. 풀림 동작 (준정적) ----------
corner_z = TAIL_Z1
need_lift = corner_z - R1C[1] + 0.1            # R1 중심이 꼬리 모서리보다 0.1 위로
psi_rel = math.asin(need_lift / (R1C[0] - P1[0]))
pin_travel = Lt * math.sin(psi_rel) + TRIG_GAP
frames, log = [], []
for psi in np.linspace(0, psi_rel, 36):       # A단계: 트리거가 1단 레버를 들어 올림
    frames.append(dict(stage="A", s=0.0, phi=0.0, psi=float(psi), pin=float(Lt * math.sin(psi))))
phi, psi_cur, jam = 0.0, psi_rel, False
min_margin = 1e9
for s in np.linspace(0, STROKE, 81):          # B단계: 앵커가 +X 로 4 mm
    phi = min_phi(float(s), phi)
    psi_need = min_psi(phi, psi_rel)
    if psi_need > psi_rel + 1e-6:
        mom, _ = contact_moment_on_sear1(psi_need - 1e-4, phi)
        if mom <= 0:
            jam = True
    psi_cur = max(psi_rel, psi_need)
    post, plates, r2 = sear2_parts(phi)
    s1 = rot(SEAR1, psi_cur, P1)
    zmax = max(g.bounds[3] for g in (post, plates, r2, s1))
    min_margin = min(min_margin, BOX_Z_IN[1] - zmax)
    frames.append(dict(stage="B", s=float(s), phi=float(phi), psi=float(psi_cur), pin=float(Lt * math.sin(psi_rel))))
    log.append(dict(s=round(float(s), 3), phi_deg=round(math.degrees(phi), 2), psi_deg=round(math.degrees(psi_cur), 2), top_clearance=round(BOX_Z_IN[1] - zmax, 2)))
for _ in range(15):
    frames.append(dict(frames[-1]))

# 풀림 끝에서 롤러가 톱니 위로 완전히 벗어났는지
_, _, r2_end = sear2_parts(phi)
clear_tooth = r2_end.distance(mv(TOOTH_P, STROKE))
kin = dict(trip_R1_lift_mm=round(need_lift, 2), trip_sear1_angle_deg=round(math.degrees(psi_rel), 2),
           trigger_pin_travel_incl_gap_mm=round(pin_travel, 3), sear2_final_angle_deg=round(math.degrees(phi), 1),
           sear1_max_angle_deg=round(math.degrees(max(f["psi"] for f in frames)), 1),
           min_top_clearance_mm=round(min_margin, 2), roller_clear_of_tooth_at_end_mm=round(clear_tooth, 2),
           jam_detected=jam)

# ---------- 3. 풀림 시간 추정 (앵커 + 레버 관성, 케이블이 4 mm 동안 800 N -> 0) ----------
RHO = 7.85e-6      # kg/mm^3
m_anchor = (BODY.area * 10 + TOOTH_P.area * 2 * TOOTH_Y) * RHO + 0.003    # + 배럴/케이블 일부 3 g
m2 = (POST.area * 2 * PLATE_Y[1] + PLATES.area * 2 * 3.0) * RHO + 0.004   # 2단 레버 + 롤러 4 g
I2 = m2 * 0.010 ** 2                                                     # 회전 반경 약 10 mm 가정
Bs = np.array([f["s"] for f in frames if f["stage"] == "B"]) / 1000.0
Bphi = np.array([f["phi"] for f in frames if f["stage"] == "B"])
dphids = np.gradient(Bphi, Bs)
t, s, v, dt = 0.0, 0.0, 0.0, 1e-6
while s < STROKE / 1000 and t < 0.05:
    k = float(np.interp(s, Bs, dphids))
    m_eff = m_anchor + I2 * k ** 2
    F = F_CABLE * (1 - s / (STROKE / 1000))
    v += F / m_eff * dt; s += v * dt; t += dt
release = dict(anchor_mass_g=round(m_anchor * 1000, 1), sear2_mass_g=round(m2 * 1000, 1), release_time_ms=round(t * 1000, 2),
               note="트리거 이후 앵커가 4 mm 가는 시간만. 감지-트리거 지연은 sim3d 에서 따로.")

# ---------- 그림: 방아쇠 힘 vs 케이블 장력 ----------
T = np.linspace(0, F_CABLE, 50)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for e1, ls, lab in ((0.07, "--", "사점 오차 +0.07 mm (공차 3σ)"), (0.0, "-", "사점 오차 0 (설계값)"), (-0.07, ":", "사점 오차 -0.07 mm (공차 3σ)")):
    Ft = (SEAR_SPRING_NMM - T * E2 / h_tail * e1) / Lt
    ax.plot(T, Ft, ls, lw=2, label=lab)
ax.set_xlabel("케이블 장력 (N)"); ax.set_ylabel("트리거에 필요한 힘 (N)")
ax.set_title("방아쇠 힘이 브레이크 세기에 거의 안 변함 (1단 사점 설계)")
ax.set_ylim(0, 3); ax.grid(alpha=.3); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(HERE, "trigger_force.png"), dpi=150); plt.close(fig)

# ---------- 그림: 풀림 중 각도 ----------
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot([l["s"] for l in log], [l["phi_deg"] for l in log], lw=2, label="2단 레버 각 (톱니가 밀어 올림)")
ax.plot([l["s"] for l in log], [l["psi_deg"] for l in log], lw=2, label="1단 레버 각")
ax.set_xlabel("앵커 이동 (mm)"); ax.set_ylabel("각도 (도)"); ax.grid(alpha=.3); ax.legend()
ax.set_title("풀림 동작: 앵커 4 mm 이동 동안 레버 각도")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "release_angles.png"), dpi=150); plt.close(fig)

# ---------- 영상 ----------
def draw(ax, f):
    ax.clear()
    ax.add_patch(plt.Rectangle((-18, 42), 86, BOX_Z_IN[1] - 42, fc="#f4f4f4", ec="#999", lw=1))
    ax.add_patch(plt.Rectangle((RIB_X[0], 42), RIB_X[1] - RIB_X[0], P2[1] + 5 - 42, fc="#ddd", ec="#bbb", lw=.8, ls="--"))
    def poly(g, fc, a=1.0, ec="k"):
        for p in getattr(g, "geoms", [g]):
            ax.add_patch(MplPoly(np.array(p.exterior.coords), closed=True, fc=fc, ec=ec, lw=.8, alpha=a))
    s, phi, psi = f["s"], f["phi"], f["psi"]
    poly(mv(BODY, s), "#4caf50"); poly(mv(TOOTH_P, s), "#2e7d32")
    ax.plot([ANCHOR[1] + s, 72], [48, 48], "k-", lw=1.5)
    post, plates, r2 = sear2_parts(phi)
    poly(plates, "#e57373", .55); poly(post, "#c62828"); poly(r2, "#ffb300")
    poly(rot(S1, psi, P1), "#1e88e5"); poly(rot(R1, psi, P1), "#ffb300")
    pin_top = S1_Z0 - TRIG_GAP + f["pin"] + (TRIG_GAP if f["pin"] > 0 else 0)
    ax.add_patch(plt.Rectangle((TRIG_X - 1.5, 42), 3, pin_top - 42, fc="#8e24aa", ec="k", lw=.8))
    for c in (P1, P2):
        ax.add_patch(plt.Circle(c, 1.2 if c == P1 else 2.0, fc="w", ec="k", lw=1))
    ax.annotate("", xy=(74, 48), xytext=(66, 48), arrowprops=dict(arrowstyle="->", lw=2, color="k"))
    ax.text(66, 49.5, f"케이블 {int(F_CABLE)} N", fontsize=8)
    ax.text(TRIG_X + 2, 44, "트리거 핀", fontsize=8, color="#8e24aa")
    ax.text(P1[0] - 3, 74, "1단 레버", fontsize=8, color="#1e88e5")
    ax.text(43, 66, "2단 레버", fontsize=8, color="#c62828")
    ax.text(11, 41, "옆판(분홍)과 지지 리브(점선)는 톱니 바깥쪽 평면에 있음", fontsize=7, color="#666")
    ax.text(52 + s, 45.5, "앵커", fontsize=8, color="w")
    st = "1) 트리거 핀이 1단 레버를 들어 올림" if f["stage"] == "A" else "2) 2단 레버가 들리며 앵커가 풀림"
    ax.set_title(f"{st}\n앵커 이동 {s:.2f} mm, 2단 각 {math.degrees(phi):.1f}°, 1단 각 {math.degrees(psi):.1f}°", fontsize=10)
    ax.set_xlim(10, 76); ax.set_ylim(40, 83); ax.set_aspect("equal"); ax.set_xlabel("X (mm)"); ax.set_ylabel("Z (mm)")

import imageio.v2 as imageio
fig, ax = plt.subplots(figsize=(7.2, 5.2))
imgs = []
for f in frames:
    draw(ax, f); fig.canvas.draw()
    imgs.append(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy())
draw(ax, frames[0]); fig.savefig(os.path.join(HERE, "latch_latched.png"), dpi=150)
draw(ax, frames[-1]); fig.savefig(os.path.join(HERE, "latch_released.png"), dpi=150)
plt.close(fig)
imageio.mimsave(os.path.join(HERE, "latch_release.gif"), imgs[::2], duration=0.08, loop=0)
imageio.mimsave(os.path.join(HERE, "latch_release.mp4"), imgs, fps=20, macro_block_size=8)

out = dict(statics=statics, kinematics=kin, release=release, log=log)
json.dump(out, open(os.path.join(HERE, "latch_sim.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(dict(statics=statics, kinematics=kin, release=release), ensure_ascii=False, indent=1))
