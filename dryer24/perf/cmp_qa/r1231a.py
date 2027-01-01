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
        if 'flow' in a: a['fan_rpm'] = PA.rpm_for(a.pop('flow') / 3600)['rpm']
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
    tw = [{k: (round(cv(v),2) if isinstance(cv(v), float) else cv(v)) for k, v in e.items() if k in ("t","Tin","Tout","Xm","Tc","W","aux","hz","comp","res")} for e in log]
    return dict(max_Tdis=cv(r.get('max_Tdis_C')), trace=tw, name=nm, L=L, g=g, eis_used=eis if eis else "식(약 0.70)", kw=kw, time_min=cv(r["time_min"]), energy_kWh=cv(r["energy_kWh"]),
                final_moist=cv(r["final_moist_mean_pct"]), hz_mean=cv(r.get("hz_mean")), max_Tc=cv(r["max_Tc_C"]),
                Tc_first10=round(max([e["Tc"] for e in dry[:10]] or [0]), 1), Tc_mid=round(dry[len(dry)//2]["Tc"], 1) if dry else None, trips=r.get("trips"), oil_n=r.get("oil_n"), max_drum_in=cv(r["max_drum_in_C"]), max_Pc=cv(r["max_Pc_bar"]),
                at20={k: round(cv(next((e for e in log if abs(e["t"] - 20) < 0.01), {}).get(k) or 0), 2) for k in ("Tin", "Tout", "Tc", "W", "cond_gh")},
                at10={k: round(cv(next((e for e in log if abs(e["t"] - 10) < 0.01), {}).get(k) or 0), 2) for k in ("Tin", "Tout", "Tc")})
G = dict(warm_gate=True, law31=True, T_amb=43.0, RH_amb=0.30)
R = dict(warm_gate=True, law31=True, rule1227=True, latch64=True, ramp_up=1/60, oil_mode="stop", oil_period=1800.0)
H43 = dict(T_amb=43.0, RH_amb=0.30); H35 = dict(T_amb=35.0, RH_amb=0.40); H30 = dict(T_amb=30.0, RH_amb=0.50)
SL = (45.0 - 28.2) / 300.0
D = dict(R, lock_after=600.0, cap62=True, hz_warm=49.0, hz_run=49.0, tin_lim=45.0, tmax=150*60)
DD = dict(D, tin_tgt=44.0, dis_UA=0.5, ctrl_W=7.5, RH_amb=0.40)
B = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, RH_amb=0.40)
S = dict(hz_start=28.2, start_rate=(49.0 - 28.2) / 120.0)
S40 = dict(hz_start=28.2, start_rate=(40.0 - 28.2) / 60.0, hz_warm=40.0, hz_run=40.0)
S49 = dict(hz_start=28.2, start_rate=(49.0 - 28.2) / 120.0)
FW = dict(pt_snap=True, fw_end=True, Xend=0.01)
D35 = dict(DD, T_amb=35.0, aux_room=30.5, tin_tgt=45.0, tin_lim=45.0, **S40)
FINE = dict(dt=2.5, dtc=30.0)
BASE = dict(DD, T_amb=29.0, aux_room=30.5, tin_tgt=45.0, tin_lim=45.0, **S49, pt_snap=True, fw_end=True, Xend=0.01, **FINE)
SC = {"A 29→35(0~30분)": dict(amb_ramp=(0.0, 30.0, 35.0)), "B 29→35(20~50분)": dict(amb_ramp=(20.0, 50.0, 35.0)),
      "K 벽장 25→35(0~90분)": dict(T_amb=25.0, amb_ramp=(0.0, 90.0, 35.0))}
LIVE = dict(live_C=33.0, live_min=5.0, live_cap_hz=40.0)
C = []
A = SC["A 29→35(0~30분)"]; B = SC["B 29→35(20~50분)"]
for nm, sc in (("A", A), ("B", B)):
    C += [(f"섬세 {nm} 방33 5분", 2.0, 140, None, dict(BASE, **sc, **LIVE)),
          (f"섬세 {nm} 방33 5분 방센서-2K", 2.0, 140, None, dict(BASE, **sc, **LIVE, amb_bias=-2.0)),
          (f"섬세 {nm} 방33 5분 입구센서-1K", 2.0, 140, None, dict(BASE, **sc, **LIVE, tin_tgt=46.0, tin_lim=46.0)),
          (f"섬세 {nm} 방33 5분 보조팬 고장", 2.0, 140, None, dict(BASE, **sc, **LIVE, aux_ok=False))]
C.append(("섬세 K 벽장 방33 5분", 2.0, 140, None, dict(BASE, **SC["K 벽장 25→35(0~90분)"], **LIVE)))
Q = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, RH_amb=0.40, pt_snap=True)
QB = dict(Q, T_amb=29.0, aux_room=30.5, amb_ramp=(20.0, 50.0, 35.0))
C += [("기본 10kg B 지금", 10.0, 140, None, dict(QB)), ("기본 10kg B 방33 5분 팬", 10.0, 140, None, dict(QB, live_C=33.0, live_min=5.0)),
      ("수건 6kg B 지금", 6.0, 140, None, dict(QB)), ("수건 6kg B 방33 5분 팬", 6.0, 140, None, dict(QB, live_C=33.0, live_min=5.0))]
Q23 = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, pt_snap=True)
for L in (10.0, 5.0):
    C += [(f"23C {L:g}kg 팬 꺼짐", L, 140, None, dict(Q23)), (f"23C {L:g}kg 팬 헛켜짐(처음부터)", L, 140, None, dict(Q23, aux_room=-99.0))]
Q43 = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, pt_snap=True, T_amb=43.0, RH_amb=0.30)
C += [("43C 10kg 시작부터 팬", 10.0, 140, None, dict(Q43, aux_room=30.5)),
      ("43C 10kg 시작판단 거름 + 방33 20분", 10.0, 140, None, dict(Q43, aux_room=99.0, live_C=33.0, live_min=20.0)),
      ("36C 10kg 시작판단 거름 + 방33 20분", 10.0, 140, None, dict(Q, T_amb=36.0, aux_room=99.0, live_C=33.0, live_min=20.0)),
      ("36C 10kg 시작판단 거름 + 방33 5분", 10.0, 140, None, dict(Q, T_amb=36.0, aux_room=99.0, live_C=33.0, live_min=5.0))]
if __name__ == "__main__":
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:
        out = []
        for o in ex.map(one, C):
            out.append(o); print({k:v for k,v in o.items() if k!="trace"}, flush=True)
            json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/r1231a.json", "w"), indent=1, ensure_ascii=False)
