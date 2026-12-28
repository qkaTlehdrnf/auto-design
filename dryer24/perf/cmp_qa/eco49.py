# 12-27 손실 넷 (누설 2 %, 보조 자연 방열 0.001, 덕트 1.5, 송풍 85 %) + eco 데우기 49 Hz, 10/5 kg, 114/140 g, 효율 식(0.70)·0.66
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, L, cf, eis, hw = c
    sys.path.insert(0, HP10); os.chdir(HP10)
    import sim2, perf_air as PA, hx2
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    if eis is not None:
        orig = hx2.Comp.run
        def run(self, *a, **k):
            r = orig(self, *a, **k); f = r["eis"] / eis
            Wel2 = r["Wel"] * f; r["h2"] += 0.92 * (Wel2 - r["Wel"]) / r["m"]; r["Wsh"] *= f; r["Wel"] = Wel2; r["eis"] = eis; return r
        hx2.Comp.run = run; sim2.Comp.run = run
    r = sim2.run(nm, load=L, hz_warm=hw, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, aux_nat=0.001, f_leak=0.02, UA_duct=1.5, fan_pf=0.85, charge_f=cf, tmax=420*60)
    cv = lambda v: float(v) if hasattr(v, "item") else v
    return dict(name=nm, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]), hz_mean=cv(r.get("hz_mean")), final_moist=cv(r["final_moist_mean_pct"]), max_drum_in_C=cv(r["max_drum_in_C"]))
C = [(f"{L:.0f}kg {g}g eis{e} warm{hw}", L, g/140, e, hw) for hw in (49.0, 56.3) for e, g in ((None,140),(None,114),(0.66,114)) for L in (10.0, 5.0)]
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: out = list(ex.map(one, C))
    json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/eco49.json", "w"), indent=1, ensure_ascii=False)
    for o in out: print(o, flush=True)
