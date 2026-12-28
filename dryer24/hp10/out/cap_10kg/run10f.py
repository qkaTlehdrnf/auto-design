# 12-26 QA 확정: 정풍량 목표 285 m3/h (300 과 비교). 송풍 전력은 300 에서 90 W, 세제곱 법칙 (285 면 약 77 W). 드럼 70 W, 제어 5 W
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
S = dict(drum_motor_W=70.0, ctrl_W=5.0, hz_warm=56.3, hz_run=45.0)
C = [("10kg 23C 285", dict(load=10.0, q=285, fan_W_spec=90.0 * (285 / 300) ** 3, **S)),
     ("5kg 23C 285", dict(load=5.0, q=285, fan_W_spec=90.0 * (285 / 300) ** 3, **S)),
     ("10kg 23C 300", dict(load=10.0, q=300, fan_W_spec=90.0, **S)),
     ("5kg 23C 300", dict(load=5.0, q=300, fan_W_spec=90.0, **S))]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, C))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run10f.json"), "w"), indent=1, ensure_ascii=False)
    for o in out: print({k: o.get(k) for k in ("name", "time_min", "energy_kWh", "fan_W", "hz_mean", "max_Pc_bar", "final_moist_mean_pct")}, flush=True)
