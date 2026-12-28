# 12-26 10 kg: 7 cc 유지, QA 진동 조건 안의 회전수 (45/49/65 rps) x 풍량 300/350, 드럼 모터 120 W (전력 150 W)
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
def one(c):
    nm, d, kw = c
    import sim2, perf_air as PA
    sim2.DESIGN.update(d)
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = sim2.DESIGN.get("Vd", 7.0); sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    if "q" in kw: kw["fan_rpm"] = PA.rpm_for(kw.pop("q") / 3600)["rpm"]
    try:
        r = sim2.run(nm, tmax=420 * 60, **kw)
        return {k: v for k, v in r.items() if isinstance(v, (int, float, str))} | {"design": d, "kw": {k: v for k, v in kw.items() if k != "fan_rpm"}}
    except Exception as e:
        return dict(name=nm, fail=repr(e))
D7 = dict()
# 12-26 7 cc 유지 (마케팅·성능 합의). QA 진동 조건: 머무는 회전수는 확정 모드 (52.6, 60~61, 69.9, 74.8 Hz) 에서 1배·2배 모두 5 % 이상 -> 45, 49 rps 가능, 55 는 52.6 과 4.4 % 라 불가
C = [("10kg 23C 56.3/45 350 (채택 점 표)", D7, dict(load=10.0, hz_warm=56.3, hz_run=45, q=350, drum_motor_W=150.0)),
     ("5kg 23C 56.3/45 350", D7, dict(load=5.0, hz_warm=56.3, hz_run=45, q=350, drum_motor_W=150.0)),
     ("10kg 35C 45/45 350", D7, dict(load=10.0, hz_warm=45, hz_run=45, q=350, drum_motor_W=150.0, T_amb=35.0, RH_amb=0.40)),
     ("10kg 43C 32.6 350 보조팬", D7, dict(load=10.0, hz_warm=32.6, hz_run=32.6, q=350, drum_motor_W=150.0, T_amb=43.0, RH_amb=0.30)),
     ("10kg 43C 56.3/45 350 (규칙 없음)", D7, dict(load=10.0, hz_warm=56.3, hz_run=45, q=350, drum_motor_W=150.0, T_amb=43.0, RH_amb=0.30)),
     ("7kg 43C 32.6 300 (비교)", D7, dict(load=7.0, hz_warm=32.6, hz_run=32.6, T_amb=43.0, RH_amb=0.30))]
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, C))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run10d.json"), "w"), indent=1, ensure_ascii=False)
    for o in out: print({k: o.get(k) for k in ("name", "time_min", "energy_kWh", "condensate_kg", "max_Pc_bar", "max_Tdis_C", "airflow_m3h", "hz_mean", "fail")}, flush=True)
