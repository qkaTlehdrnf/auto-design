# 12-26 고지대 2,000 m 어림: 밀도 0.79 -> 해수면 sim2 에서 질량 풍량을 0.79 배 (부피 300 의 질량 = 해수면 237 m3/h) 로 돌려 비율만 씀
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"
def one(c):
    nm, L, q, Ta = c
    sys.path.insert(0, HP10); os.chdir(HP10)
    import sim2, perf_air as PA
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    r = sim2.run(nm, load=L, hz_warm=49, hz_run=45, T_amb=Ta, fan_rpm=PA.rpm_for(q / 3600)["rpm"], drum_motor_W=70.0, tmax=420 * 60)
    return {k: r.get(k) for k in ("name", "time_min", "energy_kWh", "max_Pc_bar", "max_Tdis_C", "airflow_m3h", "fan_W")}
C = [(f"{L:.0f}kg {Ta:.0f}C q{q}", L, q, Ta) for L in (10.0, 5.0) for q in (300, 237) for Ta in (23.0,)]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: out = list(ex.map(one, C))
    json.dump(out, open("/mnt/project-files/dryer24/perf/alt/alt.json", "w"), indent=1, ensure_ascii=False)
    for o in out: print(o, flush=True)
