# 12-27 (max_tasks_per_child=1: 효율 패치가 다음 경우로 새지 않게) QA 끝 판정 + eco 회전수 찾기: 손실 넷 있음/없음, 데우기 49 / 52 / 56.3 Hz, 140·114 g, 0.70·0.66, 10·5 kg
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"; SQ = "/mnt/project-files/dryer24/perf/cmp_qa/simq"
def one(c):
    nm, L, cf, eis, hw, low = c
    sys.path.insert(0, HP10); sys.path.insert(0, SQ); os.chdir(HP10)
    import sim2q as sim2, perf_air as PA, hx2
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    if eis is not None:
        orig = hx2.Comp.run
        def run(self, *a, **k):
            r = orig(self, *a, **k); f = r["eis"] / eis
            Wel2 = r["Wel"] * f; r["h2"] += 0.92 * (Wel2 - r["Wel"]) / r["m"]; r["Wsh"] *= f; r["Wel"] = Wel2; r["eis"] = eis; return r
        hx2.Comp.run = run; sim2.Comp.run = run
    kw = dict(aux_nat=0.001, f_leak=0.02, UA_duct=1.5, fan_pf=0.85) if low else dict(aux_nat=0.004)
    r = sim2.run(nm, load=L, hz_warm=hw, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, charge_f=cf, tmax=420*60, **kw)
    cv = lambda v: float(v) if hasattr(v, "item") else v
    return dict(name=nm, L=L, g=round(140*cf), eis=eis, hw=hw, low=low, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]),
                final_moist=cv(r["final_moist_mean_pct"]), condensate_kg=cv(r["condensate_kg"]), water_removed_kg=cv(r["water_removed_kg"]))
C = []
for low, hw in ((False, 49.0), (True, 52.0), (True, 56.3)):
    if True:
        for e, g in ((None, 140), (None, 114), (0.66, 140), (0.66, 114)):
            for L in (10.0, 5.0):
                C.append((f"{'손실넷' if low else '기본'} {hw}Hz {g}g eis{e} {L:.0f}kg", L, g/140, e, hw, low))
if __name__ == "__main__":
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:
        out = []
        for o in ex.map(one, C):
            out.append(o); print(o, flush=True)
            json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/endqa_rest.json", "w"), indent=1, ensure_ascii=False)
