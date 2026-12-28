# 대책 효과: 바닥판 환기 구멍 면적 (z21, 받침 다리로 바닥과 틈) 을 늘려 멈춤 상태 최악 자리 농도
import leak_sim as L, json, os
out = {}
base = list(L.OPEN_CAB)
for a_cm2 in (0, 20, 50, 100, 200, 400):
    L.OPEN_CAB = base + ([(21, a_cm2 * 1e-4)] if a_cm2 else [])
    for mode in ("stop", "run"):
        c, ce, ze, h, sn = L.run(70, 225.0, mode)
        tb = [L.table(a, b, ze) for a, b in sn]; w = {k: max(t[k] for t in tb) for k in tb[0]}
        out[f"{a_cm2} cm2 {mode}"] = {"최악": max(w.values()), "자리": w, "높이별": {int(z): round(float(L.np.interp(z, L.zc, c) * 100), 3) for z in (25, 40, 60, 100, 150, 200, 300)}}
        print(a_cm2, mode, round(max(w.values()), 3), out[f"{a_cm2} cm2 {mode}"]["높이별"], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sweep_floor_vent.json"), "w"), ensure_ascii=False, indent=1)
