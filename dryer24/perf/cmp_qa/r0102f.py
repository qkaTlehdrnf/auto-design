# 12-31 40판 팬 기다림 독립 확인 (인증 104절). SIMQ_ROBUST=1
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
Q43 = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, pt_snap=True, T_amb=43.0, RH_amb=0.30, tmax=120*60)
F40 = dict(live_C=32.0, live_min=5.0, live_cap_hz=40.0, fw40=True, aux_room=99.0)
X = dict(start_lim=True, off_alt=True, fw40_off=4.0)
E = dict(tin_tgt=46.0, tin_lim=46.0, amb_bias=-1.2)
Q23 = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, pt_snap=True, RH_amb=0.45)
# 01-01 41판 초안 2 독립 확인 나머지 (r0101a 가 끊겨 못 한 것 + 코디 03:30 더할 것)
import json as _j
AK = _j.load(open("/mnt/project-files/dryer24/perf/cmp_qa/r1231u.json"))[5]["kw"]
WD = dict(warm_dK=12.0)
# 01-02 원가 C02-b: 보조 응축기와 관을 없앰 (환기 팬은 남김) -> aux_ma·aux_nat ~0
XK = {r["name"]: r["kw"] for r in _j.load(open("/mnt/project-files/dryer24/perf/cmp_qa/r1231x.json"))}
M10 = dict(drum_motor_W=106.0, drum_heat_f=0.8); M5 = dict(drum_motor_W=64.0, drum_heat_f=0.8)
NEW = dict(tin_lim=60.0, tin_fw=True, h67=True, tc_off=1.5, tmax=420*60, aux_room=30.5)
NOC = dict(aux_ma=1e-6, aux_nat=1e-6)
C = []
DL = dict(D35, aux_room=-99.0, start_lim=True, **E, **FW, **FINE, **WD)
# 01-02 C02 창 안: 보조 응축기 없음 + 방 30.5 °C 넘으면 응축기 뒤로 방 공기 5 % (같은 양 내보냄), 모든 코스 같은 문턱
VW = dict(vent_d=0.05, aux_live=True)
# 01-02 C02-b 조건부 (전담 3-3): 섬세만 최저 22 Hz (점 표 밖, 식 이어 씀) + 토출관 열 흘림 1.5 W/K (모든 코스, 하드웨어)
LO = dict(hz_lo=22.0, stop_cap_hz=22.0)
DU = dict(dis_UA=1.5)
C = []
C.append(("C02b 섬세 35C 22Hz 토출1.5 114g 0.66", 2.0, 114, 0.66, dict(DL, T_amb=35.0, **NOC, **LO, **DU)))
C.append(("C02b 섬세 35C 22Hz 토출1.5 114g 0.60", 2.0, 114, 0.60, dict(DL, T_amb=35.0, **NOC, **LO, **DU)))
C.append(("C02b 섬세 31→37 22Hz 토출1.5 114g 0.66", 2.0, 114, 0.66, dict(AK, T_amb=31.0, amb_ramp=(0.0, 30.0, 37.0), live_cap_hz=22.0, **NOC, **LO, **DU)))
B10 = dict(XK["누설 0.02 23C 10kg"], **NEW); B5 = dict(XK["누설 0.02 23C 5kg"], **NEW)
C.append(("C02b EU 23C 10kg 140g 토출1.5", 10.0, 140, None, dict(B10, **M10, **NOC, **DU)))
C.append(("C02b EU 23C 5kg 140g 토출1.5", 5.0, 140, None, dict(B5, **M5, **NOC, **DU)))
for L in (4.0, 6.0):
    MM = M5 if L <= 5 else dict(drum_motor_W=85.0, drum_heat_f=0.8)
    C.append((f"지금 23C {L:g}kg 140g", L, 140, None, dict(B10, **MM)))
    C.append((f"C02b 23C {L:g}kg 140g 토출1.5", L, 140, None, dict(B10, **MM, **NOC, **DU)))
C.append(("C02b 35C 6kg 114g 0.66 토출1.5", 6.0, 114, 0.66, dict(B10, drum_motor_W=85.0, drum_heat_f=0.8, T_amb=35.0, RH_amb=0.40, **NOC, **DU)))
if __name__ == "__main__":
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:
        out = []
        for o in ex.map(one, C):
            out.append(o); print({k:v for k,v in o.items() if k not in ("trace","kw")}, flush=True)
            json.dump(out, open("/mnt/project-files/dryer24/perf/cmp_qa/r0102f.json", "w"), indent=1, ensure_ascii=False)
