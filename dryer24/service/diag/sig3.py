"""새 증발기 (Ø5 2회로, hp10 sim2) 로 다시 낸 냉매 고장 특징표. 서비스 시험 조건: 빈 드럼, 45 Hz 고정, 실내 23 / 35 °C 에서 데워진 뒤.
충전량 140 g 과 114 g 을 각각 정상으로 놓고 고장을 넣는다. 조금씩 옮겨 가며 (연속법) 푼다. 실행: python3 sig3.py <hp10 폴더> <out.json>"""
import sys, json, os
from multiprocessing import Pool
HP, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
AIR = {"실내 23": (31.0, 0.012, 23.0), "실내 35": (41.0, 0.019, 35.0)}
CH = {"정상": [1], "정상 충전 +4%": [1.036], "냉매 -15%": [.85], "냉매 -30%": [.85, .7], "냉매 -45%": [.85, .7, .55]}
CAP = {"모세관 막힘 (안지름 -10%)": [.95, .9], "모세관 막힘 (안지름 -20%)": [.95, .9, .85, .8]}
FAN = {"정상 풍량 -10%": [.9], "풍량 -35%": [.9, .78, .65]}
EV = {"증발기 한 회로 막힘": [.6, .3, .1]}
def job(a):
    base, k, kind, name, seq = a; sys.path.insert(0, HP); os.chdir(HP); sys.dont_write_bytecode = True
    import sim2 as S
    Ta, wa, Tam = AIR[k]; orig = S.solve_coil; cf = [None]
    def sc(c, mode, *x, **y):
        if c is S.EV and cf[0] is not None: y["circ_frac"] = [1.0, cf[0]]
        return orig(c, mode, *x, **y)
    S.solve_coil = sc
    c = S.Cycle2(base, S.DESIGN["cap_D"], S.DESIGN["cap_L"]); c.comp.n = 45.0; M0, D0 = c.M, c.D
    try:
        for q in [1] + seq:
            if kind == "ch": c.M = M0 * q
            if kind == "cap": c.D = D0 * q
            if kind == "ev" and q < 1: cf[0] = q
            ma = q if kind == "fan" else 1
            for _ in range(5):
                r = c.solve((Ta, wa, .09 * ma, Tam, False, 1.0, 1.0, 230.0)); ok = max(map(abs, r["resid"])) < .02
                if ok: break
    except Exception as e: return base, k, name, dict(ok=False, err=repr(e)[:120])
    f = lambda v: round(float(v), 1)
    return base, k, name, dict(ok=bool(ok), Te=f(r["Te"]), Tc=f(r["Tc"]), Tdis=f(r["T2"]), SH=f(r["SH"]), SC=f(r["SC"]), W=f(r["Wel"]), Tair_in=Ta, Tair_out=f(r["cond"]["Ta_out"]), Tliq=f(r["T3_liq"]))
if __name__ == "__main__":
    J = [(b, k, kd, n, s) for b in (140, 114) for k in AIR for kd, T in (("ch", CH), ("cap", CAP), ("fan", FAN), ("ev", EV)) for n, s in T.items()]
    out = {}
    with Pool(4) as po:
        for b, k, n, r in po.imap_unordered(job, J): out.setdefault(str(b), {}).setdefault(n, {})[k] = r
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    print("충전 고장 실내 | 풀림 과열 응축-들어온공기 토출-응축 입출공기차 액관-공기 전력")
    for b in out:
        for n in [*CH, *CAP, *FAN, *EV]:
            for k in AIR:
                r = out[b][n][k]
                print(b, n, k, "|", r["ok"], *( [r["SH"], round(r["Tc"] - r["Tair_in"], 1), round(r["Tdis"] - r["Tc"], 1), round(r["Tair_out"] - r["Tair_in"], 1), round(r["Tliq"] - r["Tair_in"], 1), r["W"]] if "SH" in r else [r.get("err")]))
