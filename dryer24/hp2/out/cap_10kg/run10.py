# 12-26 10 kg 사전 크기 잡기: 지금 히트펌프 (7 cc, 140 g, 증발기 3열·응축기 4열) 로 10 kg 이 얼마나 걸리는지, 회전수·풍량 올리면 얼마나 줄어드는지
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import sim2, perf_air as PA
def one(c):
    nm, kw = c
    try:
        r = sim2.run(nm, tmax=420 * 60, **kw)
        return {k: r[k] for k in ("name", "load_kg", "time_min", "energy_kWh", "kWh_per_kg", "condensate_kg", "max_Tdis_C", "max_Pc_bar", "airflow_m3h", "fan_W", "hz_mean") if k in r} | {"kw": {k: v for k, v in kw.items() if k != "fan_rpm"}, "rpm": kw.get("fan_rpm")}
    except Exception as e:
        return dict(name=nm, fail=repr(e))
r300 = PA.rpm_for(300 / 3600)["rpm"]; r350 = PA.rpm_for(350 / 3600)["rpm"]
C = [("7kg ref 55/45 300", dict(load=7.0)),
     ("10kg 55/45 300", dict(load=10.0)),
     ("10kg 65/55 300", dict(load=10.0, hz_warm=65, hz_run=55)),
     ("10kg 72/56 350", dict(load=10.0, hz_warm=72, hz_run=56, fan_rpm=r350, drum_motor_W=150.0)),
     ("10kg 72/72 350", dict(load=10.0, hz_warm=72, hz_run=72, fan_rpm=r350, drum_motor_W=150.0)),
     ("5kg 55/45 300", dict(load=5.0)),
     ("5kg 72/56 350", dict(load=5.0, hz_warm=72, hz_run=56, fan_rpm=r350, drum_motor_W=150.0))]
with ProcessPoolExecutor(4) as ex:
    out = list(ex.map(one, C))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run10.json"), "w"), indent=1, ensure_ascii=False)
for o in out: print(o, flush=True)
