# 12-27 묶음 C: 조용히 40 Hz 상한, 코스 시간표 (1·2.5·3·5·6·10 kg), 섬세 2 kg 40 Hz, 처음 20 분 신호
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
        try:
            r, log = sim2.run(nm, **a)
        except Exception as ex:
            a["dt"] = 1.0
            try:
                r, log = sim2.run(nm, **a)
            except Exception as ex2:
                return dict(name=nm, error=repr(ex2))
    finally:
        hx2.Comp.run = orig
    cv = lambda v: float(v) if hasattr(v, "item") else v
    dry = [e for e in log if e.get("Tc") is not None]
    tw = [{k: (round(cv(v),2) if isinstance(cv(v), float) else cv(v)) for k, v in e.items() if k in ("t","Tin","Tout","Xm","Tc","W","aux","hz","comp")} for e in log]
    return dict(trace=tw, name=nm, L=L, g=g, eis_used=eis if eis else "식(약 0.70)", kw=kw, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]),
                final_moist=cv(r["final_moist_mean_pct"]), hz_mean=cv(r.get("hz_mean")), max_Tc=cv(r["max_Tc_C"]),
                Tc_first10=round(max([e["Tc"] for e in dry[:10]] or [0]), 1), Tc_mid=round(dry[len(dry)//2]["Tc"], 1) if dry else None, trips=r.get("trips"), oil_n=r.get("oil_n"), max_drum_in=cv(r["max_drum_in_C"]), max_Pc=cv(r["max_Pc_bar"]),
                at20={k: round(cv(next((e for e in log if abs(e["t"] - 20) < 0.01), {}).get(k) or 0), 2) for k in ("Tin", "Tout", "Tc", "W", "cond_gh")},
                at10={k: round(cv(next((e for e in log if abs(e["t"] - 10) < 0.01), {}).get(k) or 0), 2) for k in ("Tin", "Tout", "Tc")})
G = dict(warm_gate=True, law31=True, T_amb=43.0, RH_amb=0.30)
R = dict(warm_gate=True, law31=True, rule1227=True, latch64=True, ramp_up=1/60, oil_mode="stop", oil_period=1800.0)
H43 = dict(T_amb=43.0, RH_amb=0.30); H35 = dict(T_amb=35.0, RH_amb=0.40); H30 = dict(T_amb=30.0, RH_amb=0.50)
SL = (45.0 - 28.2) / 300.0
C = [("A 튐잠금 43C 센서바름", 10.0, 114, 0.66, dict(R, **H43)),
     ("A 튐잠금 43C 센서낮음-10", 10.0, 114, 0.66, dict(R, amb_bias=-10.0, **H43)),
     ("A 튐잠금 35C", 10.0, 114, 0.66, dict(R, **H35)),
     ("A 튐잠금 30C", 10.0, 114, 0.66, dict(R, **H30)),
     ("B 60초·10분 43C 센서바름", 10.0, 114, 0.66, dict(R, lock60=True, **H43)),
     ("B 60초·10분 43C 센서낮음-10", 10.0, 114, 0.66, dict(R, lock60=True, amb_bias=-10.0, **H43)),
     ("B 60초·10분 35C", 10.0, 114, 0.66, dict(R, lock60=True, **H35)),
     ("B 60초·10분 30C", 10.0, 114, 0.66, dict(R, lock60=True, **H30)),
     ("A 5kg 43C 센서낮음-10", 5.0, 114, 0.66, dict(R, amb_bias=-10.0, **H43)),
     ("A 느린기동5분 43C 센서낮음-10", 10.0, 114, 0.66, dict(R, amb_bias=-10.0, start_rate=SL, **H43)),
     ("A 느린기동5분 30C", 10.0, 114, 0.66, dict(R, start_rate=SL, **H30)),
     ("더마름-4 1kg", 1.0, 140, None, dict(warm_gate=True, Xend=-0.04)),
     ("더마름-4 2.5kg", 2.5, 140, None, dict(warm_gate=True, Xend=-0.04)),
     ("더마름-4 5kg", 5.0, 140, None, dict(warm_gate=True, Xend=-0.04)),
     ("더마름-4 6kg", 6.0, 140, None, dict(warm_gate=True, Xend=-0.04)),
     ("더마름-4 10kg", 10.0, 140, None, dict(warm_gate=True, Xend=-0.04)),
     ("합성다림질+12 3kg 시작50", 3.0, 140, None, dict(warm_gate=True, X0=0.50, Xend=0.12))]
if __name__ == "__main__":
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:
        out = []
        for o in ex.map(one, C):
            out.append(o); print({k:v for k,v in o.items() if k!="trace"}, flush=True)
            json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/r1227b.json", "w"), indent=1, ensure_ascii=False)
