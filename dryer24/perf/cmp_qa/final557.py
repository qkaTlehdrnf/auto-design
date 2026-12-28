# 12-27 정식: QA 끝 판정, 데우기 55.7 Hz (점 표) → 응축 60 °C 넘으면 45 Hz, 누설 2 %, 보조 날개 (자연 0.001), 덕트 2.9 W/K, 송풍 92 W
# 효율 패치는 함수 안에서 걸고 finally 로 되돌림, 프로세스도 경우마다 새로 (PERF-110)
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"; SQ = "/mnt/project-files/dryer24/perf/cmp_qa/simq"
def one(c):
    nm, L, cf, eis, hw, X0 = c
    sys.path.insert(0, HP10); sys.path.insert(0, SQ); os.chdir(HP10)
    import sim2q as sim2, perf_air as PA, hx2
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    orig = hx2.Comp.run
    try:
        if eis is not None:
            def run(self, *a, **k):
                r = orig(self, *a, **k); f = r["eis"] / eis
                Wel2 = r["Wel"] * f; r["h2"] += 0.92 * (Wel2 - r["Wel"]) / r["m"]; r["Wsh"] *= f; r["Wel"] = Wel2; r["eis"] = eis; return r
            hx2.Comp.run = run
        op = PA.rpm_for(285 / 3600); fan_pf = 92.0 / 101.8   # sim2 285 m3/h 기본 101.8 W
        r, log = sim2.run(nm, load=L, hz_warm=hw, hz_run=45, fan_rpm=op["rpm"], drum_motor_W=70.0, charge_f=cf, tmax=420*60, X0=X0,
                          aux_nat=0.001, f_leak=0.02, UA_duct=2.9, fan_pf=fan_pf, trace=True)
        eis_used = hx2.Comp.run is not orig and eis
    finally:
        hx2.Comp.run = orig
    cv = lambda v: float(v) if hasattr(v, "item") else v
    dry = [e for e in log if e.get("Tc") is not None]
    iw = next((i for i, e in enumerate(dry) if e["Tc"] - 1.0 > 60), None)   # sim2: Tc-1 (센서) 가 60 C 를 처음 넘으면 데우기 끝 (되돌아가지 않음)
    warm_share = round(100 * (iw if iw is not None else len(dry)) / max(len(dry), 1), 1)
    return dict(name=nm, L=L, g=round(140*cf), eis_used=eis_used if eis_used else "식(약 0.70)", hw=hw, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]),
                final_moist=cv(r["final_moist_mean_pct"]), condensate_kg=cv(r["condensate_kg"]), fan_W=cv(r["fan_W"]), hz_mean=cv(r.get("hz_mean")), max_Tc=cv(r["max_Tc_C"]), warm_share_pct=warm_share, X0=X0)
C = [(f"55.7Hz {g}g eis{e} {L:.0f}kg", L, g/140, e, 55.7, 0.60) for e, g in ((None,140),(None,114),(0.66,140),(0.66,114)) for L in (10.0, 5.0)]
C += [(f"55.7Hz {g}g eisNone 3lb DOE", 1.361, g/140, None, 55.7, 0.575) for g in (140, 114)]
if __name__ == "__main__":
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:
        out = []
        for o in ex.map(one, C):
            out.append(o); print(o, flush=True)
            json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/final557.json", "w"), indent=1, ensure_ascii=False)
