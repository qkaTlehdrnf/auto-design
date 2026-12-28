# 12-26 사용자 요청 "유로를 그림으로": hp10 CAD STL 로 옆 단면 (x=300) + 입체. 공기 유로 부품만 색, 나머지는 회색
import sys, os, glob, json, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
D = os.path.dirname(os.path.abspath(__file__)); PD = os.path.join(D, "out", "parts"); OUT = os.path.join(D, "out", "airflow")
for f in font_manager.findSystemFonts():
    if any(k in f for k in ("NanumGothic", "NotoSansCJK", "NotoSansKR", "Noto Sans CJK")):
        font_manager.fontManager.addfont(f); plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name(); break
FLOW = {  # 부품: (색, 이름)
    "drum_shell": ("#4C78A8", "드럼"), "drum_rear_head": ("#4C78A8", "드럼"),
    "lint_filter": ("#F58518", "① 린트 필터"), "lint_housing": ("#F58518", "① 린트 필터"),
    "plinth_filter_cassette": ("#E45756", "② 바닥 필터 카세트"), "plinth_sponge": ("#E45756", "② 바닥 필터 카세트"),
    "evaporator": ("#72B7B2", "③ 증발기 (제습)"), "condenser": ("#D62728", "④ 응축기 (가열)"),
    "hp_module_lower": ("#9D755D", "모듈 통로"), "hp_module_upper": ("#9D755D", "모듈 통로"),
    "fan_housing_front": ("#54A24B", "⑤ 송풍기"), "fan_housing_rear": ("#54A24B", "⑤ 송풍기"), "fan_impeller_FC170x80": ("#54A24B", "⑤ 송풍기"),
    "rear_duct": ("#B279A2", "⑥ 뒤 덕트 (위로)"),
}
SKIP3D = {"evaporator", "condenser", "drum_rear_head"}   # 면이 수십만 개 -> 상자로
names = [os.path.basename(f)[:-4] for f in glob.glob(PD + "/*.stl")]
meshes = {n: trimesh.load(os.path.join(PD, n + ".stl")) for n in names}
# 공기 길 (y, z) 중심선: 드럼 가운데 -> 앞 아래 린트 필터 -> 바닥 카세트로 내려감 -> 뒤로 (증발기·응축기) -> 송풍기 -> 뒤 덕트 위로 -> 드럼 뒷판
PATH = [(330, 560), (120, 420), (74, 330), (60, 250), (60, 150), (174, 150), (258, 150), (420, 150), (598, 150), (615, 300), (615, 700), (560, 700), (450, 600)]
def side():
    fig, ax = plt.subplots(figsize=(11, 12))
    for n, m in meshes.items():
        try: s = m.section(plane_origin=[300, 0, 0], plane_normal=[1, 0, 0])
        except Exception: s = None
        if s is None: continue
        c, lab = FLOW.get(n, ("#BBBBBB", None)); fl = n in FLOW
        for e in s.discrete:
            ax.fill(e[:, 1], e[:, 2], color=c, alpha=0.85 if fl else 0.35, lw=0.3, ec=("k" if fl else "#888888"), zorder=3 if fl else 1)
    p = np.array(PATH); ax.plot(p[:, 0], p[:, 1], color="#1f1f1f", lw=3, zorder=5, alpha=0.7)
    for a, b in zip(PATH[:-1], PATH[1:]):
        ax.annotate("", xy=((a[0] + 3 * b[0]) / 4, (a[1] + 3 * b[1]) / 4), xytext=a, arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#1f1f1f", mutation_scale=22), zorder=6)
    T = [((300, 640), "드럼 (빨래 습기를 머금은 공기)"), ((88, 300), "① 린트 필터\n(문 아래 앞)"), ((25, 120), "② 바닥 필터\n카세트·스펀지"),
         ((174, 40), "③ 증발기\n(식혀 물을 뺌)"), ((305, 40), "④ 응축기\n(다시 데움)"), ((470, 40), "모듈 안 통로 (드럼 밑)"),
         ((600, 40), "⑤ 송풍기"), ((625, 450), "⑥ 뒤 덕트\n(위로)"), ((470, 760), "드럼 뒷판 구멍으로\n뜨거운 마른 공기")]
    for (x, y), t in T: ax.text(x, y, t, fontsize=11, ha="center", zorder=7, bbox=dict(fc="white", ec="#666666", alpha=0.85, boxstyle="round,pad=0.3"))
    ax.set_xlim(-40, 700); ax.set_ylim(-10, 880); ax.set_aspect("equal")
    ax.set_xlabel("깊이 y (mm, 왼쪽이 문 쪽 앞)"); ax.set_ylabel("높이 z (mm)")
    ax.set_title("10 kg 건조기 옆 단면 (가운데 x = 300 mm에서 자름): 공기 유로", fontsize=14)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "airflow_side.png"), dpi=130); plt.close(fig)
def box_faces(b):
    (x0, y0, z0), (x1, y1, z1) = b
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    return [v[[0, 1, 2, 3]], v[[4, 5, 6, 7]], v[[0, 1, 5, 4]], v[[2, 3, 7, 6]], v[[1, 2, 6, 5]], v[[0, 3, 7, 4]]]
def iso():
    fig = plt.figure(figsize=(12, 12)); ax = fig.add_subplot(projection="3d")
    for b, a in [(((0, 0, 0), (600, 647, 850)), 0.04)]:
        ax.add_collection3d(Poly3DCollection(box_faces(b), facecolor="#CCCCCC", edgecolor="#777777", alpha=a, lw=0.6))
    seen = set()
    for n, m in meshes.items():
        fl = n in FLOW
        if not fl: continue
        c, lab = FLOW[n]
        if n in SKIP3D:
            if n == "drum_rear_head": continue
            pc = Poly3DCollection(box_faces(m.bounds), facecolor=c, edgecolor="k", alpha=0.75, lw=0.3)
        else:
            mm = m if len(m.faces) < 20000 else m.convex_hull
            if n in ("drum_shell", "hp_module_upper", "hp_module_lower", "rear_duct"): al = 0.18
            else: al = 0.8
            pc = Poly3DCollection(mm.vertices[mm.faces], facecolor=c, edgecolor="none", alpha=al)
        ax.add_collection3d(pc)
        if lab not in seen:
            seen.add(lab); ax.plot([], [], [], color=c, lw=8, label=lab)
    p = np.array([(300, y, z) for y, z in PATH]); ax.plot(p[:, 0], p[:, 1], p[:, 2], color="k", lw=3)
    for a, b in zip(p[:-1], p[1:]):
        d = b - a; ax.quiver(*(a + 0.55 * d), *(0.2 * d), color="k", arrow_length_ratio=0.9, lw=2)
    ax.set_xlim(0, 650); ax.set_ylim(-20, 680); ax.set_zlim(0, 850); ax.set_box_aspect((600, 670, 850))
    ax.view_init(elev=18, azim=-58); ax.set_xlabel("폭 x"); ax.set_ylabel("깊이 y (앞 0)"); ax.set_zlabel("높이 z")
    ax.legend(loc="upper left", fontsize=11); ax.set_title("10 kg 건조기 안의 공기 유로 (본체는 반투명, 드럼·모듈·덕트는 옅게)", fontsize=14)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "airflow_3d.png"), dpi=120); plt.close(fig)
side(); (iso() if "--3d" in sys.argv else None); print("ok")
