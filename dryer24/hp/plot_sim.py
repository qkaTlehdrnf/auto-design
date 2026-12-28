import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
a = np.load("trace_nominal.npy")   # t, Ta(drum in), T1(drum out), T(cloth), X, Te, Tc, Pel, evap kg/h, cond kg/h, aux
fig, ax = plt.subplots(2, 2, figsize=(11, 6.6))
ax[0, 0].plot(a[:, 0], a[:, 1], color="#d2691e", label="Drum inlet air"); ax[0, 0].plot(a[:, 0], a[:, 2], color="#2a6fdb", label="Drum outlet air")
ax[0, 0].plot(a[:, 0], a[:, 3], color="#3a9d5d", label="Laundry"); ax[0, 0].set_title("7 kg cotton: temperatures (C)"); ax[0, 0].legend(frameon=False, fontsize=8)
ax[0, 1].plot(a[:, 0], 100 * (a[:, 4] - 0.07) / 1.07, color="#2a6fdb"); ax[0, 1].axhline(30, color="#c0392b", ls=":", label="30 %: shrinkage rises below this (KSCT 2017)")
ax[0, 1].set_title("Moisture (% of conditioned mass)"); ax[0, 1].legend(frameon=False, fontsize=8)
ax[1, 0].plot(a[:, 0], a[:, 5], color="#2a6fdb", label="Evaporating T"); ax[1, 0].plot(a[:, 0], a[:, 6], color="#d2691e", label="Condensing T")
ax2 = ax[1, 0].twinx(); ax2.plot(a[:, 0], a[:, 7], color="#888", lw=0.8); ax2.set_ylabel("Compressor W", color="#888")
ax[1, 0].set_title("Refrigerant temperatures (C)"); ax[1, 0].legend(frameon=False, fontsize=8, loc="center right")
ax[1, 1].plot(a[:, 0], a[:, 8], color="#3a9d5d", label="Evaporated from laundry"); ax[1, 1].plot(a[:, 0], a[:, 9], color="#2a6fdb", label="Condensed on evaporator")
ax[1, 1].set_title("Water (kg/h)"); ax[1, 1].legend(frameon=False, fontsize=8)
for x in ax.flat: x.set_xlabel("min"); x.grid(alpha=.3)
fig.tight_layout(); fig.savefig("sim_hp.png", dpi=120)
