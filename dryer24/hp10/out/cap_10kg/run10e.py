# 12-26 성능 요청: 보조 전력을 사양값으로 (송풍기 300 m3/h 에서 90 W, 드럼 모터 운전 평균 70 W, 제어 4 W). QA: 끝 시간이 반복되는지 (23 vs 43 C) 확인
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
def one(c):
    nm, kw = c
    import sim2, perf_air as PA
    q = kw.pop("q", 300); kw["fan_rpm"] = PA.rpm_for(q / 3600)["rpm"]
    fan_target = kw.pop("fan_W_spec", None)
    if fan_target:   # 송풍기 전력을 사양값으로: 곡선의 전력에 비율을 곱함
        r0 = sim2.run(nm, tmax=5 * 60, **kw); kw["fan_pf"] = fan_target / max(1.0, r0["fan_W"])
    r = sim2.run(nm, tmax=420 * 60, **kw)
    keep = ("name", "load_kg", "time_min", "energy_kWh", "condensate_kg", "max_Pc_bar", "max_Tdis_C", "airflow_m3h", "fan_W", "hz_mean", "final_moist_mean_pct", "final_moist_max_pct")
    return {k: r.get(k) for k in keep} | {"kw": {k: v for k, v in kw.items() if k != "fan_rpm"}, "trips": r.get("trips")}
S = dict(fan_W_spec=90.0, drum_motor_W=70.0, ctrl_W=4.0, hz_warm=56.3, hz_run=45.0)
C = [("10kg 23C 사양 전력", dict(load=10.0, **S)),
     ("5kg 23C 사양 전력", dict(load=5.0, **S)),
     ("10kg 23C 옛 가정 (드럼 150)", dict(load=10.0, hz_warm=56.3, hz_run=45.0, drum_motor_W=150.0)),
     ("10kg 43C 사양 전력 규칙 32.6", dict(load=10.0, T_amb=43.0, RH_amb=0.3, fan_W_spec=90.0, drum_motor_W=70.0, ctrl_W=4.0, hz_warm=32.6, hz_run=32.6)),
     ("10kg 35C 사양 전력 규칙 45", dict(load=10.0, T_amb=35.0, RH_amb=0.4, fan_W_spec=90.0, drum_motor_W=70.0, ctrl_W=4.0, hz_warm=45.0, hz_run=45.0)),
     ("10kg 23C 사양 전력 seed 1", dict(load=10.0, seed=1, **S)),
     ("10kg 23C 사양 전력 seed 2", dict(load=10.0, seed=2, **S))]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, C))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run10e.json"), "w"), indent=1, ensure_ascii=False)
    for o in out: print({k: o.get(k) for k in ("name", "time_min", "energy_kWh", "fan_W", "hz_mean", "max_Pc_bar", "final_moist_mean_pct")}, flush=True)
