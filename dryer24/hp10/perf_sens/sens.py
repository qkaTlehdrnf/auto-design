# 12-27 설계: sim2 손실 가정 민감도 (10 kg, 23 °C, 285 m3/h, 7 cc, 140 g, 성능 cmp_qa 조건). python3 sens.py <이름>
import sys, os, json
HP10 = "/mnt/project-files/dryer24/hp10"; sys.path.insert(0, HP10); os.chdir(HP10)
import sim2, perf_air as PA
dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
base = dict(load=10.0, hz_warm=49, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, aux_nat=0.004, UA_cab=6.0, tmax=420*60)
V = {"base": {}, "leak2": dict(f_leak=0.02), "auxnat1": dict(aux_nat=0.001), "duct15": dict(UA_duct=1.5), "fan85": dict(fan_pf=0.85),
     "warm563": dict(hz_warm=56.3), "warm563all": dict(hz_warm=56.3, f_leak=0.02, aux_nat=0.001, UA_duct=1.5, fan_pf=0.85), "all": dict(f_leak=0.02, aux_nat=0.001, UA_duct=1.5, fan_pf=0.85)}
n = sys.argv[1]
if n == "auxliq": sim2.DESIGN["aux_pos"] = "liquid"; kw = {}
else: kw = V[n]
r = sim2.run(n, **(base | kw))
out = {k: (float(v) if hasattr(v, "item") else v) for k, v in r.items() if not isinstance(v, dict)}
out["audit_kWh"] = r.get("audit_kWh")
json.dump(out, open(f"{HP10}/perf_sens/{n}.json", "w"), ensure_ascii=False, indent=1, default=float)
print(n, out.get("time_min"), out.get("energy_kWh"))
