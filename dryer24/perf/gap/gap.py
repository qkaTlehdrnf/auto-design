# 12-26 sim2 대 QA 차이 풀기: 고정 부하·풍량·손실 전도도를 QA 값으로 하나씩 맞춰 남는 차이를 본다
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, kw, qa_fixed = c
    sys.path.insert(0, HP10); os.chdir(HP10)
    import sim2, perf_air as PA
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    q = kw.pop("q", 300); kw["fan_rpm"] = PA.rpm_for(q / 3600)["rpm"]
    if qa_fixed:   # QA: 팬+드럼 155.5 W 합, 인버터·제어 손실 없음
        op = PA.operate(kw["fan_rpm"]); kw.update(drum_motor_W=155.5 - op["elec_W"], inv_loss=False, ctrl_W=0.0)
    r = sim2.run(nm, tmax=420 * 60, **kw)
    return {k: r[k] for k in ("name", "time_min", "energy_kWh", "fan_W", "airflow_m3h")}
C = []
for L in (10.0, 5.0):
    b = dict(load=L, hz_warm=49, hz_run=45)
    C += [(f"{L:.0f}kg A sim2 설계값 350 m3/h 드럼150", dict(b, q=350, drum_motor_W=150.0), False),
          (f"{L:.0f}kg B 300 m3/h 드럼150", dict(b, drum_motor_W=150.0), False),
          (f"{L:.0f}kg C 300 + QA 고정부하 155.5", dict(b), True),
          (f"{L:.0f}kg D C + 손실 UA QA (cab6 duct0)", dict(b, UA_duct=0.0), True)]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: out = list(ex.map(one, C))
    json.dump(out, open("/mnt/project-files/dryer24/perf/gap/gap.json", "w"), indent=1, ensure_ascii=False)
    for o in out: print(o, flush=True)
