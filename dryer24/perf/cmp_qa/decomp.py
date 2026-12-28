# 12-27 sim2 을 QA 가정으로 하나씩 바꿔 시간 차이 분해 (10 kg, 23 C, 285 m3/h, 7 cc, 140 g, UA_cab 6, 드럼 70 W)
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, kw, shell0 = c
    sys.path.insert(0, HP10); os.chdir(HP10)
    import sim2, perf_air as PA, hx2
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    if shell0:   # 쉘 방열 0: 잃은 0.08 Wel 을 토출 엔탈피에 되돌림 (장부의 shell 항목은 그대로 찍히니 무시)
        orig = hx2.Comp.run
        def run(self, *a, **k):
            r = orig(self, *a, **k); r["h2"] += 0.08 * r["Wel"] / r["m"]; return r
        hx2.Comp.run = run; sim2.Comp.run = run
    base = dict(load=10.0, hz_warm=49, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, aux_nat=0.004, UA_cab=6.0, tmax=420*60)
    base.update(kw)
    r = sim2.run(nm, **base)
    cv = lambda v: float(v) if hasattr(v, "item") else v
    return {k: cv(r.get(k)) for k in ("name", "time_min", "energy_kWh", "max_drum_in_C", "fan_W", "Cw_pct")} | {"audit": r["audit_kWh"]}
FQA = 79 / 101.8
C = [("QA 전부 (누설3·덕트0·쉘0·송풍79W)", dict(f_leak=0.03, UA_duct=0.0, fan_pf=FQA), True),
     ("누설 3 %", dict(f_leak=0.03), False),
     ("덕트 UA 0", dict(UA_duct=0.0), False),
     ("송풍 79 W", dict(fan_pf=FQA), False),
     ("쉘 방열 0", dict(), True)]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: out = list(ex.map(one, C))
    json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/decomp.json", "w"), indent=1, ensure_ascii=False)
    for o in out: print(o, flush=True)
