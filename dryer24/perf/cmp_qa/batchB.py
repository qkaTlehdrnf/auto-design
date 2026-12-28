# 12-27 묶음 B: 데우기 끝 판정 문 (warm_gate), 방 25·28 C, 함수율로 한 번 내리기, 조용히 코스, 5 kg 140 분 방법
# 공통: QA 끝 판정, 누설 2 %, 보조 날개 0.001, 덕트 2.9, 송풍 92 W, 55.7 Hz 데우기 → 45 Hz. 패치 finally, 프로세스 경우마다 새로
import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"; SQ = "/mnt/project-files/dryer24/perf/cmp_qa/simq"
def one(c):
    nm, L, g, eis, kw = c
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
        a = dict(load=L, hz_warm=55.7, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, charge_f=g/140, tmax=420*60,
                 aux_nat=0.001, f_leak=0.02, UA_duct=2.9, fan_pf=92.0/101.8, trace=True)
        a.update(kw)
        r, log = sim2.run(nm, **a)
    finally:
        hx2.Comp.run = orig
    cv = lambda v: float(v) if hasattr(v, "item") else v
    dry = [e for e in log if e.get("Tc") is not None]
    return dict(name=nm, L=L, g=g, eis_used=eis if eis else "식(약 0.70)", kw=kw, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]),
                final_moist=cv(r["final_moist_mean_pct"]), hz_mean=cv(r.get("hz_mean")), max_Tc=cv(r["max_Tc_C"]),
                Tc_first10=round(max([e["Tc"] for e in dry[:10]] or [0]), 1), Tc_mid=round(dry[len(dry)//2]["Tc"], 1) if dry else None, trips=r.get("trips"))
C = [("문 있음 140g 0.66 10kg", 10.0, 140, 0.66, dict(warm_gate=True)),
     ("문 있음 140g 10kg", 10.0, 140, None, dict(warm_gate=True)),
     ("방25 문없음 140g 10kg", 10.0, 140, None, dict(T_amb=25.0)),
     ("방25 문있음 140g 10kg", 10.0, 140, None, dict(T_amb=25.0, warm_gate=True)),
     ("방28 문없음 140g 10kg", 10.0, 140, None, dict(T_amb=28.0)),
     ("방28 문있음 140g 10kg", 10.0, 140, None, dict(T_amb=28.0, warm_gate=True)),
     ("함수율20%에 49Hz 140g 10kg", 10.0, 140, None, dict(warm_gate=True, drop_at=0.20, drop_hz=49.0)),
     ("함수율15%에 49Hz 140g 10kg", 10.0, 140, None, dict(warm_gate=True, drop_at=0.15, drop_hz=49.0)),
     ("함수율10%에 49Hz 140g 10kg", 10.0, 140, None, dict(warm_gate=True, drop_at=0.10, drop_hz=49.0)),
     ("조용히 49Hz 140g 10kg", 10.0, 140, None, dict(hz_warm=49.0, warm_gate=True)),
     ("조용히 45Hz 140g 10kg", 10.0, 140, None, dict(hz_warm=45.0, warm_gate=True)),
     ("모듈벽PE 140g 5kg", 5.0, 140, None, dict(UA_duct=2.3, warm_gate=True)),
     ("모듈벽PE 114g 5kg", 5.0, 114, None, dict(UA_duct=2.3, warm_gate=True)),
     ("모듈벽PE 114g 10kg", 10.0, 114, None, dict(UA_duct=2.3, warm_gate=True))]
if __name__ == "__main__":
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:
        out = []
        for o in ex.map(one, C):
            out.append(o); print(o, flush=True)
            json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/batchB.json", "w"), indent=1, ensure_ascii=False)
