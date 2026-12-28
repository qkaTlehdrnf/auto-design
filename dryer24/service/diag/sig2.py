"""sig.py 에서 안 풀린 점을 풀린 점에서 조금씩 옮겨 가며 (연속법) 다시 푼다. 실내 23, 35 °C."""
import sys, json, time
sys.path.insert(0, sys.argv[1]); from multiprocessing import Pool
AIR = {"실내 23": (31.0, 0.012, 23.0), "실내 35": (41.0, 0.019, 35.0)}
def chain(a):
    import sim2 as S
    k, name, seq = a; Ta, wa, Tam = AIR[k]
    c = S.Cycle2(140 * .85, S.DESIGN["cap_D"], S.DESIGN["cap_L"]); c.comp.inverter = True; c.comp.em0 = .93; c.comp.n = 45.0
    r0 = c.comp.run; ev = [1.0]
    def r2(*x, **y):
        r = r0(*x, **y); r["h2"] = x[2] + (r["h2"] - x[2]) / ev[0]; r["m"] *= ev[0]; return r
    c.comp.run = r2; out = []
    for lab, ch, ma, e in seq:
        c.M = .14 * ch; ev[0] = e
        for _ in range(3):
            r = c.solve((Ta, wa, .09 * ma, Tam, False, 1.0, 1.0, 230.0)); ok = max(map(abs, r["resid"])) < .02
            if ok: break
        if lab: out.append((k, lab, dict(ok=bool(ok), Te=round(float(r["Te"]), 1), Tc=round(float(r["Tc"]), 1), Tdis=round(float(r["T2"]), 1), SH=round(float(r["SH"]), 1), SC=round(float(r["SC"]), 1), W=round(float(r["Wel"])), Tair_evap=round(float(r["evap"]["Ta_out"]), 1), Tair_out=round(float(r["cond"]["Ta_out"]), 1), Tair_in=Ta, Tliq=round(float(r["T3_liq"]), 1), Pc=round(float(r["Pc"]) / 1e5, 1))))
    return out
if __name__ == "__main__":
    J = []
    for k in AIR:
        J += [(k, "a", [("", .85, 1, 1), ("", .92, 1, 1), ("정상", 1, 1, 1), ("정상 충전 +4%", 1.036, 1, 1)]),
              (k, "b", [("", .85, 1, 1), ("", .85, .9, 1), ("", .93, .9, 1), ("정상 풍량 -10%", 1, .9, 1), ("", 1, .78, 1), ("풍량 -35%", 1, .65, 1)]),
              (k, "c", [("", .85, 1, 1), ("", .85, 1, .85), ("", .85, 1, .7), ("압축기 체적효율 -30%", 1, 1, .7)])]
    with Pool(4) as po: R = po.map(chain, J, chunksize=1)
    d = json.load(open("sig.json"))
    for o in R:
        for k, f, r in o: print(k, f, r); d.setdefault(f, {})[k] = r
    json.dump(d, open("sig.json", "w"), indent=1, ensure_ascii=False, default=float)
