# 12-27 (펌웨어 10 kg 점 표대로 데우기 56.3 Hz → 응축 60 °C 넘으면 45 Hz) 압축기 등엔트로피 효율 고정값 (0.66 가운데, 0.62 QA) 으로 sim2 10/5 kg, 114/140 g
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, L, cf, eis = c
    sys.path.insert(0, HP10); os.chdir(HP10)
    import sim2, perf_air as PA, hx2
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    orig = hx2.Comp.run
    if eis is None: hx2.Comp.run = orig
    def run(self, *a, **k):
        r = orig(self, *a, **k); f = r["eis"] / eis
        Wel2 = r["Wel"] * f; r["h2"] += 0.92 * (Wel2 - r["Wel"]) / r["m"]; r["Wsh"] *= f; r["Wel"] = Wel2; r["eis"] = eis; return r
    if eis is not None: hx2.Comp.run = run; sim2.Comp.run = run
    r = sim2.run(nm, load=L, hz_warm=56.3, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, aux_nat=0.004, charge_f=cf, tmax=420*60)
    cv = lambda v: float(v) if hasattr(v, "item") else v
    return dict(name=nm, load=L, charge_g=round(140*cf), eis=eis, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]), max_drum_in_C=cv(r["max_drum_in_C"]), final_moist=cv(r["final_moist_mean_pct"]), hz_mean=cv(r.get("hz_mean")), fan_W=cv(r["fan_W"]), audit={k: cv(v) for k, v in r["audit_kWh"].items()})
C = [(f"{L:.0f}kg {g}g eis{e}", L, g/140, e) for e, g in ((None,140),(None,114),(0.66,140),(0.66,114),(0.62,114)) for L in (10.0, 5.0)]
if __name__ == "__main__":
    with ProcessPoolExecutor(5) as ex: out = list(ex.map(one, C))
    json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/eis.json", "w"), indent=1, ensure_ascii=False)
    for o in out: print(o, flush=True)
