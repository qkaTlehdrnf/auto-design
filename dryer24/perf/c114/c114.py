# 12-26 보조 팬 늘 최소 (약 40 m3/h = 0.013 kg/s) 의 건조 영향: sim2 aux_nat 0.004 (꺼짐 자연) 대 0.013, 285 m3/h, 드럼 70 W
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, L, an = c
    sys.path.insert(0, HP10); os.chdir(HP10)
    import sim2, perf_air as PA
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    r = sim2.run(nm, load=L, hz_warm=49, hz_run=45, fan_rpm=PA.rpm_for(285 / 3600)["rpm"], drum_motor_W=70.0, aux_nat=0.004, charge_f=an, tmax=420 * 60)
    return {k: r.get(k) for k in ("name", "time_min", "energy_kWh", "max_Pc_bar", "condensate_kg")}
C = [(f"{L:.0f}kg charge {an:.3f}", L, an) for L in (10.0, 5.0) for an in (114/140,)]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: out = list(ex.map(one, C))
    out = [{k: (float(v) if hasattr(v, "item") else v) for k, v in o.items()} for o in out]
    json.dump(out, open("/mnt/project-files/dryer24/perf/c114/c114.json", "w"), indent=1, ensure_ascii=False)
    for o in out: print(o, flush=True)
