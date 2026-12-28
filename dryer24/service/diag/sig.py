"""냉매 회로 고장 특징표: 설계 부서 sim2 의 관 단위 사이클 (7 cc 인버터, 45 Hz 고정, 정상 상태) 에 고장을 넣어 센서 6개 값을 구한다.
서비스 시험 조건: 빈 드럼. 순환 공기 상태 3가지 (실내 10 / 23 / 35 °C 에서 데워진 뒤)."""
import sys, json, time
sys.path.insert(0, sys.argv[1])
from multiprocessing import Pool
AIR = {"실내 10": (20.0, 0.0075, 10.0), "실내 23": (31.0, 0.012, 23.0), "실내 35": (41.0, 0.019, 35.0)}
FLT = {"정상": {}, "정상 충전 +4%": dict(ch=1.036), "정상 풍량 -10%": dict(ma=.9), "냉매 -15%": dict(ch=.85), "냉매 -30%": dict(ch=.70), "냉매 -45%": dict(ch=.55), "모세관 막힘 (안지름 -10%)": dict(D=.9), "모세관 막힘 (안지름 -20%)": dict(D=.8),
       "풍량 -35%": dict(ma=.65), "풍량 -55%": dict(ma=.45), "압축기 체적효율 -30%": dict(ev=.7)}
def job(a):
    import sim2 as S
    k, f = a; Ta, wa, Tam = AIR[k]; q = FLT[f]; t = time.time()
    c = S.Cycle2(140 * q.get("ch", 1), S.DESIGN["cap_D"] * q.get("D", 1), S.DESIGN["cap_L"]); c.comp.inverter = True; c.comp.em0 = .93; c.comp.n = 45.0
    if "ev" in q:
        r0 = c.comp.run
        def r2(*x, **y):   # 내부 누설: 유량만 줄고 일은 거의 그대로
            r = r0(*x, **y); m = r["m"] * q["ev"]; r["h2"] = x[2] + (r["h2"] - x[2]) / q["ev"]; r["m"] = m; return r
        c.comp.run = r2
    try:
        for _ in range(4): r = c.solve((Ta, wa, 0.09 * q.get("ma", 1), Tam, False, 1.0, 1.0, 230.0))
        ok = max(map(abs, r["resid"])) < .02
    except Exception as e: return k, f, dict(err=str(e)[:80])
    return k, f, dict(ok=ok, Te=round(r["Te"], 1), Tc=round(r["Tc"], 1), Tdis=round(r["T2"], 1), SH=round(r["SH"], 1), SC=round(r["SC"], 1), W=round(r["Wel"]), Qe=round(r["Qe"]), Pc=round(r["Pc"] / 1e5, 1), Tair_in=Ta, Tair_evap=round(r["evap"]["Ta_out"], 1), Tair_out=round(r["cond"]["Ta_out"], 1), Tliq=round(r["T3_liq"], 1), dt=round(time.time() - t))
if __name__ == "__main__":
    with Pool(4) as po: R = po.map(job, [(k, f) for f in FLT for k in AIR], chunksize=1)
    out = {}
    for k, f, r in R: out.setdefault(f, {})[k] = r; print(k, f, r)
    json.dump(out, open("sig.json", "w"), indent=1, ensure_ascii=False, default=float)
