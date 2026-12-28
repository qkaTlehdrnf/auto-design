import sys, os, json
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"; SQ = "/mnt/project-files/dryer24/perf/cmp_qa/simq"
def one(arg):
    st, du = arg
    sys.path.insert(0, HP10); sys.path.insert(0, SQ); os.chdir(HP10)
    import sim2q as sim2, perf_air as PA, hx2
    dfl = list(sim2.Cycle2.__init__.__defaults__); dfl[0] = 7.0; sim2.Cycle2.__init__.__defaults__ = tuple(dfl)
    orig = hx2.Comp.run; eis = 0.66
    def run(self, *a, **k):
        r = orig(self, *a, **k); f = r["eis"] / eis
        Wel2 = r["Wel"] * f; r["h2"] += 0.92 * (Wel2 - r["Wel"]) / r["m"]; r["Wsh"] *= f; r["Wel"] = Wel2; r["eis"] = eis; return r
    hx2.Comp.run = run
    try:
        r = sim2.run("43C 40Hz 고정", load=10.0, hz_warm=40.0, hz_run=40.0, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, charge_f=114/140,
                     tmax=420*60, aux_nat=0.001, f_leak=0.02, UA_duct=2.9, fan_pf=92.0/101.8, T_amb=43.0, RH_amb=0.30, aux_ok=False,
                     no_slow=True, no_trip=True, snap_t=st, warm_gate=True, dis_UA=du)
    finally:
        hx2.Comp.run = orig
    cv = lambda v: float(v) if hasattr(v, "item") else v
    return dict(snap={k: (round(cv(v), 2) if isinstance(cv(v), float) else cv(v)) for k, v in sim2.SNAP.items()},
                time_min=cv(r["time_min"]), max_Tc=cv(r["max_Tc_C"]), max_Tdis=cv(r.get("max_Tdis_C")), max_Pc=cv(r["max_Pc_bar"]))
if __name__ == "__main__":
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex:
        out = list(ex.map(one, [(3600.0, 3.0), (3600.0, 0.5)]))
    json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/snap43_suct.json", "w"), indent=1, ensure_ascii=False)
    print(out)
