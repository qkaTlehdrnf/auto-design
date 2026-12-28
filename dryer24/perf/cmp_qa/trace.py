# 12-27 QA 비교용: sim2 10 kg, 23 C, 285 m3/h, 7 cc, UA_cab 6.0, 드럼 70 W, 30분 간격 상태값
import sys, os, json
HP10 = "/mnt/project-files/dryer24/hp10"; sys.path.insert(0, HP10); os.chdir(HP10)
import sim2, perf_air as PA
dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
r, log = sim2.run("10kg qa-cmp", load=10.0, hz_warm=49, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0,
                  aux_nat=0.004, UA_cab=6.0, tmax=420*60, trace=True)
cv = lambda v: float(v) if hasattr(v, "item") else v
out = dict(res={k: cv(v) for k, v in r.items() if not isinstance(v, dict)} | {"audit_kWh": r["audit_kWh"]},
           every30=[{k: (round(cv(v), 3) if isinstance(cv(v), float) else v) for k, v in e.items()} for e in log if int(round(e["t"])) % 30 == 0],
           every1=[{k: cv(v) for k, v in e.items()} for e in log])
json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/sim2_10kg_trace.json", "w"), indent=1, ensure_ascii=False)
print(out["res"]["time_min"], out["res"]["energy_kWh"])
