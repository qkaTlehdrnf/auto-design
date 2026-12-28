"""압축기 회전수별 인버터·PFC·보조 전원 손실 (230 V), 성능·QA 재계산용. 실행: python3 loss_map.py <압축기 표 폴더> -> loss_map.json
손실 식은 chip_calc.py 그대로 사용. 압축기 권선 사양이 없어 전류는 '정격 전압에 닿는 회전수' 두 가지로 범위를 잡음. 측정값 아님."""
import json, math, os, sys, io, contextlib
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
src = open(os.path.join(D, "chip_calc.py"), encoding="utf-8").read().split("# ---------- 3.")[0]
g = {"__name__": "cc", "__file__": os.path.join(D, "chip_calc.py")}
exec(compile(src, "chip_calc", "exec"), g)
igbt, pfc, M = g["igbt"], g["pfc"], g["M"]["IPW60R099P7"]
VB, FAN_DRUM = 385.0, 155.5                      # 모터 입력 (팬 80.5 + 드럼 75), sim_inv 의 PMOT
FD_INV = 2 * g["SM"]["STGIPQ3H60T (IGBT)"](.35, 16000)["total"]   # 팬·드럼 인버터: PMOT 에 이미 포함인지 미확인
AUX = (.4 + 2.5 + 1.6 + 1.5 + .4) / .85            # 제어·표시·구동 전원·IPM 팬·릴레이, 펌프 제외
res = {}
for f in (35, 45, 55, 66, 72):
    t = json.load(open(os.path.join(sys.argv[1], f"table_inv7_t23_{f}.json")))
    P = float(np.median([r[3]["W"] for r in t if r[4] and r[2] == 0 and 34 <= r[0] <= 42 and r[1] >= .8]))
    r = {}
    for nm, fb in (("전류 작음 (90 Hz 에서 전압 한계의 80 %)", None), ("전류 큼 (120 Hz 에서 전압 한계)", 120.0)):
        m = 1.15 * f / (fb or 90) * (.8 if fb is None else 1); m = min(m, 1.15)
        I = P / (3 * m * VB / 2 / math.sqrt(2) * .95)
        inv = igbt(I, 6000, .95, .055, .95, .047, 425e-6, 10, 300, m=m, dpwm=.55)["total"]
        q = pfc(230, P + inv + FAN_DRUM, *M)["total"]
        r[nm] = dict(m=round(m, 2), I_Arms=round(I, 2), inv_W=round(inv, 1), pfc_W=round(q, 1), sum_W=round(inv + q, 1))
    res[f"{f} Hz"] = dict(comp_W=round(P), **r)
SEC, base, w = 1.567, .915, .24 * 169.7 / 60 + .76 * 88.6 / 60
e = lambda W: round((base + W * w / 1000) / SEC * 100, 1)
# 라벨: 서버 에코(문턱 60 °C) 두 부하의 평균 압축기 전력 = 에너지/시간 - 모터 입력. 대부분 45 Hz 이므로 45 Hz 의 m 을 씀
Pavg = {"7 kg": 1445 / (169.7 / 60) - FAN_DRUM, "3.5 kg": 747 / (88.6 / 60) - FAN_DRUM}
def loss(P, m):
    I = P / (3 * m * VB / 2 / math.sqrt(2) * .95); inv = igbt(I, 6000, .95, .055, .95, .047, 425e-6, 10, 300, m=m, dpwm=.55)["total"]
    return inv, pfc(230, P + inv + FAN_DRUM, *M)["total"]
L = {k: [sum(loss(P, m)) for m in (.46, .43)] for k, P in Pavg.items()}
lo, hi = [(.24 * 169.7 * L["7 kg"][i] + .76 * 88.6 * L["3.5 kg"][i]) / (.24 * 169.7 + .76 * 88.6) for i in (0, 1)]
xs = np.array([200., 300, 400, 500]); inv45 = np.polyfit(xs, [loss(x, .445)[0] for x in xs], 1); pf = np.polyfit(xs + FAN_DRUM, [pfc(230, x + FAN_DRUM, *M)["total"] for x in xs], 2)
res["요약"] = dict(avg_comp_W={k: round(v) for k, v in Pavg.items()}, inv_pfc_W=(round(lo, 1), round(hi, 1)), aux_supply_W=round(AUX, 1), fan_drum_inv_W=round(FD_INV, 1), limit_W_for_C=round((.6 * SEC - base) / w * 1000, 1),
    fit_inv_45Hz="%.4f*Pcomp%+.2f" % tuple(inv45), fit_pfc_230V="%.3e*Pbus^2%+.4f*Pbus%+.2f" % tuple(pf),
    loss_at_300W=[round(float(x), 1) for x in loss(300, .445)],
    EEI_inv_pfc=(e(lo), e(hi)), EEI_plus_aux=(e(lo + AUX), e(hi + AUX)), EEI_plus_aux_and_fan_drum_inv=(e(lo + AUX + FD_INV), e(hi + AUX + FD_INV)),
    EEI_plus_aux_fan55=(e(lo + AUX - 16), e(hi + AUX - 16)), EEI_all_fan55=(e(lo + AUX + FD_INV - 16), e(hi + AUX + FD_INV - 16)))
json.dump(res, open(os.path.join(D, "loss_map.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False, indent=1))
