# 12-26 사용자 질문 "네모칸에서 원통을 빼면 모서리 쪽에 공간이 남잖아": 드럼을 내리면 무엇이 걸리는지 앞에서 본 단면 (y=180 코일, y=420 드럼 모터, y=600 송풍기)
import os, glob, numpy as np, trimesh, matplotlib, math
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for f in font_manager.findSystemFonts():
    if "NanumGothic.ttf" in f: font_manager.fontManager.addfont(f); plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name(); break
D = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(D, "out", "parts")
CX, CZ, R = 300.0, 538.0, 278.0
KEY = {"compressor_R290": "#D62728", "evaporator": "#72B7B2", "condenser": "#E45756", "ebox": "#9467BD", "hp_module_lower": "#9D755D", "hp_module_upper": "#9D755D",
       "fan_housing_rear": "#54A24B", "fan_housing_front": "#54A24B", "drum_motor": "#FF7F0E", "plinth_filter_cassette": "#E377C2", "aux_condenser": "#8C564B", "roller_bracket_1": "#7F7F7F", "roller_bracket_2": "#7F7F7F"}
names = [os.path.basename(f)[:-4] for f in glob.glob(PD + "/*.stl") if not os.path.basename(f).startswith("FAST")]
skip_big = {"evaporator", "condenser", "drum_rear_head"}
M = {}
for n in names:
    m = trimesh.load(os.path.join(PD, n + ".stl"))
    M[n] = m
def need(n, ys):   # 그 단면에서 부품 윗면이 드럼 원 (내린 뒤) 과 처음 닿는 내림량
    pass
fig, axs = plt.subplots(1, 3, figsize=(20, 9))
out = {}
for ax, y in zip(axs, (180.0, 420.0, 600.0)):
    worst = []
    for n, m in M.items():
        b = m.bounds
        if not (b[0][1] <= y <= b[1][1]) or b[0][2] > 330 or n.startswith("drum") or n in ("base_pan", "side_panel_L", "side_panel_R"):
            continue
        if n in skip_big:
            x0, z0, x1, z1 = b[0][0], b[0][2], b[1][0], b[1][2]; segs = [np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]])]
        else:
            try: s = m.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
            except Exception: s = None
            if s is None: continue
            segs = [e[:, [0, 2]] for e in s.discrete]
        c = KEY.get(n, "#CCCCCC")
        for e in segs:
            ax.fill(e[:, 0], e[:, 1], color=c, alpha=0.8 if n in KEY else 0.25, lw=0.3, ec="k" if n in KEY else "#999999")
            # 드럼 원 (지름 556 + 틈 4) 이 Δ 만큼 내려올 때 처음 닿는 Δ
            for x, z in e:
                dx = abs(x - CX)
                if dx < R + 4:
                    zb = CZ - math.sqrt((R + 4) ** 2 - dx ** 2)
                    worst.append((zb - z, n))
    worst.sort(); dmin = worst[0] if worst else (None, None)
    out[y] = dmin
    th = np.linspace(0, 2 * np.pi, 400)
    for d, ls, col in ((0, "-", "#1f77b4"), (60, "--", "#ff7f0e"), (120, ":", "#d62728")):
        ax.plot(CX + R * np.cos(th), CZ - d + R * np.sin(th), ls, color=col, lw=2, label=f"드럼 {'지금' if d == 0 else f'{d} mm 내림'}")
    ax.plot([0, 600, 600, 0, 0], [0, 0, 850, 850, 0], "k-", lw=1)
    ax.set_xlim(-10, 610); ax.set_ylim(0, 860); ax.set_aspect("equal")
    ax.set_title(f"앞에서 본 단면 y = {int(y)} mm\n처음 닿는 부품: {dmin[1]} (지금 여유 {dmin[0]:.0f} mm)", fontsize=12)
    ax.legend(loc="upper right", fontsize=9)
for n, c in KEY.items():
    axs[0].plot([], [], color=c, lw=8, label=n)
axs[0].legend(loc="upper left", fontsize=8, ncol=1)
fig.suptitle("드럼을 내리면 아래 모서리·가운데에서 먼저 닿는 부품 (hp10 CAD)", fontsize=15)
fig.tight_layout(); fig.savefig(os.path.join(D, "out", "airflow", "corner_study.png"), dpi=110)
print(out)
