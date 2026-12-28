# 12-26 검토안 (본 설계 hp10 은 그대로): 넓고 얇은 히트펌프 모듈로 드럼을 내려 높이 줄이기. 앞에서 본 단면 (y = 180, 코일 자리)
import os, sys, numpy as np, trimesh, matplotlib, math
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib import font_manager
for f in font_manager.findSystemFonts():
    if "NanumGothic.ttf" in f: font_manager.fontManager.addfont(f); plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name(); break
HP = "/mnt/project-files/dryer24/hp10/out/parts"; OUT = os.path.dirname(os.path.abspath(__file__))
CX, CZ, R = 300.0, 538.0, 278.0
DZ = float(sys.argv[1]) if len(sys.argv) > 1 else 54.0
C = {"compressor_R290": "#D62728", "ebox": "#9467BD", "hp_module_lower": "#9D755D", "hp_module_upper": "#9D755D", "drum_motor": "#FF7F0E",
     "plinth_filter_cassette": "#E377C2", "water_tank": "#17BECF", "tank_housing": "#17BECF", "aux_condenser": "#8C564B"}
def sect(ax, y, shift=None):
    for n in os.listdir(HP):
        if not n.endswith(".stl") or n.startswith("FAST"): continue
        nm = n[:-4]
        if nm in ("evaporator", "condenser", "drum_rear_head"): continue
        m = trimesh.load(os.path.join(HP, n)); b = m.bounds
        if not (b[0][1] <= y <= b[1][1]): continue
        try: s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
        except Exception: s = None
        if s is None: continue
        dz = (shift or {}).get(nm, 0.0)
        if dz is None: continue
        for e in s.discrete:
            ax.fill(e[:, 0], e[:, 2] + dz, color=C.get(nm, "#BBBBBB"), alpha=0.85 if nm in C else 0.3, lw=0.3, ec="k" if nm in C else "#999")
fig, axs = plt.subplots(1, 2, figsize=(17, 11))
# 지금
ax = axs[0]; sect(ax, 180.0)
ax.add_patch(Rectangle((174.5, 70), 256, 150, fc="#72B7B2", ec="k", alpha=0.9)); ax.text(302, 145, "증발기 앞면\n256 x 150\n(2.2 m/s)", ha="center", fontsize=10)
ax.add_patch(Circle((CX, CZ), R, fill=False, ec="#1f77b4", lw=2.5)); ax.text(CX, CZ, "드럼 Ø556\n113 L", ha="center", fontsize=12)
ax.set_title("지금 (hp10): 높이 850, 문 중심 z530", fontsize=14)
# 검토안
ax = axs[1]
shift = {"ebox": None, "hp_module_lower": None, "hp_module_upper": None, "plinth_filter_cassette": None}
for nm in ("water_tank", "tank_housing", "top_panel", "control_fascia", "drum_shell", "front_felt_seal", "lint_housing", "lint_filter"): shift[nm] = -DZ
sect(ax, 180.0, shift)
cx0, cx1 = 40.0, 440.0; ch = 384.0 * 100 / (cx1 - cx0)   # 같은 앞면 넓이 384 cm2
ax.add_patch(Rectangle((cx0 - 15, 33), cx1 - cx0 + 30, 70 - 33 + ch + 30, fc="#9D755D", ec="k", alpha=0.35))
ax.add_patch(Rectangle((cx0, 70), cx1 - cx0, ch, fc="#72B7B2", ec="k", alpha=0.9)); ax.text((cx0 + cx1) / 2, 70 + ch / 2 - 10, f"증발기 앞면 {cx1 - cx0:.0f} x {ch:.0f}\n(같은 넓이, 2.2 m/s)", ha="center", fontsize=10)
# 오른쪽 위 모서리 빈 자리 (드럼 + 틈 6 mm 바깥, 옆판 안쪽 x584, 윗판 아래): 기울인 쐐기형 전기함 후보
_top = 850 - DZ - 22; _xs = np.linspace(330, 584, 200); _zd = (CZ - DZ) + np.sqrt(np.clip((R + 6) ** 2 - (_xs - CX) ** 2, 0, None))
_m = _zd < _top; _poly = np.vstack([np.c_[_xs[_m], _zd[_m]], [[584, _top], [_xs[_m][0], _top]]])
ax.fill(_poly[:, 0], _poly[:, 1], color="#9467BD", alpha=0.75, ec="k")
_area = np.trapezoid(np.clip(_top - _zd, 0, None), _xs) / 100.0
ax.text(520, _top - 40, f"전기함 후보 자리\n(모서리 쐐기 {_area:.0f} cm²,\n기판을 기울여 넣음)", ha="center", fontsize=9)
ax.add_patch(Circle((CX, CZ - DZ), R, fill=False, ec="#1f77b4", lw=2.5)); ax.text(CX, CZ - DZ, f"드럼 Ø556 그대로\n{DZ:.0f} mm 내림", ha="center", fontsize=12)
ax.plot([0, 600], [850 - DZ, 850 - DZ], "r--", lw=1.5); ax.text(10, 855 - DZ, f"새 높이 {850 - DZ:.0f}", color="r", fontsize=12)
ax.add_patch(Circle((CX, CZ), R, fill=False, ec="#bbbbbb", lw=1, ls=":"))
ax.set_title(f"검토안 (넓고 얇은 모듈): 높이 {850 - DZ:.0f}, 문 중심 z{530 - DZ:.0f}", fontsize=14)
for a in axs:
    a.plot([0, 600, 600, 0, 0], [0, 0, 850, 850, 0], "k-", lw=0.8); a.set_xlim(-10, 610); a.set_ylim(0, 870); a.set_aspect("equal"); a.set_xlabel("폭 x (mm)")
axs[0].set_ylabel("높이 z (mm)")
for n, c in (("압축기", "#D62728"), ("전기함", "#9467BD"), ("모듈 하우징", "#9D755D"), ("드럼 모터", "#FF7F0E"), ("물통", "#17BECF"), ("바닥 필터 카세트", "#E377C2")):
    axs[0].plot([], [], color=c, lw=8, label=n)
axs[0].legend(loc="upper left", fontsize=10)
fig.suptitle("앞에서 본 단면 (y = 180 mm, 코일 자리): 드럼 아래 모듈을 넓고 얇게 바꾸면", fontsize=15)
fig.tight_layout(); fig.savefig(os.path.join(OUT, f"lowprofile_{int(DZ)}.png"), dpi=110); print("ok")
