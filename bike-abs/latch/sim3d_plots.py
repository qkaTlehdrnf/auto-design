"""3D 감지기 시뮬레이션(sim3d/latch_v2_check.json) 결과 그림."""
import json, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["NanumGothic", "DejaVu Sans"]; plt.rcParams["axes.unicode_minus"] = False
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "..", "sim3d", "latch_v2_check.json")))
SN = {"dry": "마른", "wet": "젖은", "gravel": "자갈", "ice": "빙판"}
lab = [f"{SN[c['surface']]} 노면\n뒤 {c['Trear']}" + (f" + 앞 {c['Tfront']}" if c['Tfront'] else "") for c in D["cases"]]
series = [("none", "장치 없음 (바퀴 잠김)", "#bdbdbd"), ("v1 이전", "이전 래치", "#90caf9"), ("v2 새 래치", "새 래치", "#c62828")]
y = np.arange(len(lab)); h = 0.26
fig, ax = plt.subplots(figsize=(7.6, 4.6))
for i, (k, name, col) in enumerate(series):
    v = [c[k]["dist"] for c in D["cases"]]
    ax.barh(y + (i - 1) * h, v, h, color=col, label=name)
    for yy, vv in zip(y + (i - 1) * h, v):
        ax.text(vv + 0.3, yy, f"{vv:.1f}", va="center", fontsize=7.5)
lo = [min(c["v2 하중이 풀림 쪽(-15%)"]["dist"], c["v2 하중이 잠김 쪽(+15%)"]["dist"]) for c in D["cases"]]
hi = [max(c["v2 하중이 풀림 쪽(-15%)"]["dist"], c["v2 하중이 잠김 쪽(+15%)"]["dist"]) for c in D["cases"]]
ax.errorbar([c["v2 새 래치"]["dist"] for c in D["cases"]], y + h, xerr=[np.array([c["v2 새 래치"]["dist"] for c in D["cases"]]) - lo, np.array(hi) - [c["v2 새 래치"]["dist"] for c in D["cases"]]],
            fmt="none", ecolor="k", capsize=3, lw=1, label="새 래치, 방아쇠 힘 ±15%")
ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=8.5); ax.invert_yaxis()
ax.set_xlabel("25 km/h 에서 정지 거리 (m), 브레이크 토크 N·m"); ax.grid(axis="x", alpha=.3)
ax.legend(fontsize=8, loc="lower right"); ax.set_title("뒷바퀴 제동: 새 래치도 이전과 같은 정지 거리", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "sim3d_distance.png"), dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.6, 3.8))
for k, ls, name in (("v2", "-", "새 래치"), ("none", ":", "장치 없음")):
    r = D["trace"][k]
    t = [q["t"] for q in r]
    ax.plot(t, [q["v"] for q in r], ls, color="#555", lw=1.4, label=f"자전거 속도 ({name})")
    ax.plot(t, [q["wheel"] for q in r], ls, color="#c62828", lw=1.4, label=f"바퀴 둘레 속도 ({name})")
ax.set_xlabel("시간 (s)"); ax.set_ylabel("속도 (km/h)"); ax.grid(alpha=.3); ax.set_xlim(0, max(q["t"] for q in D["trace"]["v2"]) + 0.1)
ax.legend(fontsize=8, ncol=2); ax.set_title("젖은 노면, 뒤 150 N·m: 바퀴가 잠기려 할 때마다 풀었다 다시 잡음", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "sim3d_trace.png"), dpi=150); plt.close(fig)
print("ok")
