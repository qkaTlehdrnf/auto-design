# 12-31 40판 팬 기다림 독립 확인 (인증 104절). SIMQ_ROBUST=1
# 12-27 묶음 C: 조용히 40 Hz 상한, 코스 시간표 (1·2.5·3·5·6·10 kg), 섬세 2 kg 40 Hz, 처음 20 분 신호
# 공통: QA 끝 판정, 누설 2 %, 보조 날개 0.001, 덕트 2.9, 송풍 92 W, 55.7 Hz 데우기 → 45 Hz. 패치 finally, 프로세스 경우마다 새로
import sys, os, json; sys.dont_write_bytecode=True
from concurrent.futures import ProcessPoolExecutor
HP10 = "/mnt/project-files/dryer24/hp10"; SQ = "/tmp/sim/simq22"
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
        sx = kw.pop('shell_x', 0.0)
        if sx:
            o0 = hx2.Comp.run
            def run2(self, *a, **k):
                r = o0(self, *a, **k); r["h2"] -= sx * r["Wel"] / r["m"]; return r
            hx2.Comp.run = run2
        a = dict(load=L, hz_warm=55.7, hz_run=45, fan_rpm=PA.rpm_for(285/3600)["rpm"], drum_motor_W=70.0, charge_f=g/140, tmax=420*60,
                 aux_nat=0.001, f_leak=0.02, UA_duct=2.9, fan_pf=92.0/101.8, trace=True)
        a.update(kw)
        if 'flow' in a: a['fan_rpm'] = PA.rpm_for(a.pop('flow') / 3600)['rpm']
        try:
            r, log = sim2.run(nm, **a)
        except Exception as ex:
            print("재시도",repr(ex)[:200],flush=True); a["dt"] = 1.0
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
SL = (45.0 - 22.0) / 300.0
D = dict(R, lock_after=600.0, cap62=True, hz_warm=49.0, hz_run=49.0, tin_lim=45.0, tmax=150*60)
DD = dict(D, tin_tgt=44.0, dis_UA=0.5, ctrl_W=7.5, RH_amb=0.40)
B = dict(R, lock_after=600.0, cap62=True, dis_UA=0.5, ctrl_W=7.5, RH_amb=0.40)
S = dict(hz_start=22.0, start_rate=(49.0 - 22.0) / 120.0)
S40 = dict(hz_start=22.0, start_rate=(40.0 - 22.0) / 60.0, hz_warm=40.0, hz_run=40.0)
S49 = dict(hz_start=22.0, start_rate=(49.0 - 22.0) / 120.0)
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
D=dict(D35, T_amb=35.0, aux_room=-99.0, start_lim=True, **E, **FW, **FINE, **WD)
G=dict(AK, T_amb=31.0, amb_ramp=(0.0, 30.0, 37.0))
C=[("섬세 35 D5",2.0,140,None,dict(D,vent_d=.05)),("섬세 31→37 D5",2.0,140,None,dict(G,vent_d=.05)),("섬세 35 D10",2.0,140,None,dict(D,vent_d=.10)),("섬세 31→37 D10",2.0,140,None,dict(G,vent_d=.10))]
N=dict(D,vent_d=1e-6,dt=5.0,dtc=45.0,tmax=240*60)
H28=dict(hz_warm=22.0,hz_run=22.0)
E_=[("없음 35 지금 제어",N),("없음 35 22.0Hz",dict(N,**H28)),("없음 35 22.0Hz 바람200",dict(N,flow=200,**H28)),("없음 35 40Hz 바람200",dict(N,flow=200)),
 ("없음 35 22.0 바람170",dict(N,flow=170,**H28)),("없음 35 22.0 바람230",dict(N,flow=230,**H28)),
 ("팬 식힘 약",dict(N,UA_cab=8.0,UA_duct=4.0,shell_x=0.07,**H28)),("팬 식힘 강",dict(N,UA_cab=10.0,UA_duct=6.0,shell_x=0.17,**H28)),("바람330",dict(N,flow=330,**H28)),("팬 식힘 약 드럼45W",dict(N,UA_cab=8.0,UA_duct=4.0,shell_x=0.07,drum_motor_W=45.0,**H28))]
E_+=[('바람250',dict(N,flow=250,**H28)),('바람230 드럼45',dict(N,flow=230,drum_motor_W=45.0,**H28)),('토출관 3 W/K',dict(N,dis_UA=3.0,**H28)),('토출관 1.5 바람250',dict(N,dis_UA=1.5,flow=250,**H28))]
E_+=[('다시켜기 -6',dict(N,restart_dT=6.0,**H28)),('다시켜기 -8',dict(N,restart_dT=8.0,**H28)),('다시켜기 -10',dict(N,restart_dT=10.0,**H28)),('다시켜기 -8 토출관1.5',dict(N,restart_dT=8.0,dis_UA=1.5,**H28))]
E_+=[('쉴때130 -3',dict(N,off_flow=130,**H28)),('쉴때130 -6',dict(N,off_flow=130,restart_dT=6.0,**H28)),('쉴때200 -6',dict(N,off_flow=200,restart_dT=6.0,**H28)),('쉴때130 -6 켤때250',dict(N,off_flow=130,flow=250,restart_dT=6.0,**H28))]
E_+=[('토출관3 -3',dict(N,dis_UA=3.0,**H28)),('토출관3 -8',dict(N,dis_UA=3.0,restart_dT=8.0,**H28)),('토출관4 -5 40Hz',dict(N,dis_UA=4.0,restart_dT=5.0)),('토출관3 나쁜제품',dict(N,dis_UA=3.0,restart_dT=8.0,**H28))]
V=dict(vent_d=1e-6,dt=5.0,dtc=45.0)
LV=dict(live_cap_hz=22.0,restart_dT=8.0)
Q9=dict(Q23,RH_amb=0.40,drum_motor_W=106.0,drum_heat_f=0.8,tmax=420*60,aux_room=30.5,**V)
E_+=[('토출관2 -8',dict(N,dis_UA=2.0,restart_dT=8.0,**H28)),('섬세 29→35 토출관3',dict(AK,T_amb=29.0,amb_ramp=(0.0,30.0,35.0),dis_UA=3.0,**V,**LV)),('섬세 31→37 토출관3',dict(AK,T_amb=31.0,amb_ramp=(0.0,30.0,37.0),dis_UA=3.0,**V,**LV)),
 ('섬세 29→35 나쁜 토출관2.5',dict(AK,T_amb=29.0,amb_ramp=(0.0,30.0,35.0),dis_UA=2.5,**V,**LV)),
 ('기본 35 나쁜 토출관3',dict(Q9,T_amb=35.0,dis_UA=3.0)),('기본 43 나쁜 토출관3',dict(Q9,T_amb=43.0,RH_amb=.30,dis_UA=3.0)),('기본 35 나쁜 그냥',dict(Q9,T_amb=35.0,dis_UA=0.5)),('기본 23 토출관3',dict(Q9,T_amb=23.0,RH_amb=.55,dis_UA=3.0)),('기본 23 지금',dict(Q9,T_amb=23.0,RH_amb=.55,dis_UA=0.5))]
XK={r["name"]:r["kw"] for r in _j.load(open("/mnt/project-files/dryer24/perf/cmp_qa/r1231x.json"))}
NEW=dict(tin_lim=60.0,tin_fw=True,h67=True,tc_off=1.5,tmax=420*60,aux_room=30.5,drum_motor_W=106.0,drum_heat_f=0.8,aux_ma=1e-6,aux_nat=1e-6)
B43=dict(XK["누설 0.02 23C 10kg"]);B43.update(NEW,T_amb=43.0,RH_amb=0.50)
HV=dict(live_cap_hz=22.0)
E_=[('섬세 35 나쁨',dict(N,**H28)),('섬세 29→35',dict(AK,T_amb=29.0,amb_ramp=(0.0,30.0,35.0),**V,**HV)),('섬세 31→37 나쁨',dict(AK,T_amb=31.0,amb_ramp=(0.0,30.0,37.0),**V,**HV)),('기본 43 50% 나쁨',B43),('기본 43 30% 나쁨',dict(B43,RH_amb=.30)),('기본 35 나쁨',dict(B43,T_amb=35.0,RH_amb=.40)),('섬세 31→37',dict(AK,T_amb=31.0,amb_ramp=(0.0,30.0,37.0),**V,**HV))]
E_+=[('섬세 35 나쁨 센서',dict(N,**H28,tc_off=1.5))]
E_+=[('섬세 35 나쁨 한도45.2',dict(N,**H28,tin_lim=45.2)),('섬세 35 나쁨 한도45.0',dict(N,**H28,tin_lim=45.0)),('섬세 31→37 나쁨 한도45.2',dict(AK,T_amb=31.0,amb_ramp=(0.0,30.0,37.0),**V,**HV,tin_lim=45.2)),('섬세 35 한도45.2',dict(N,**H28,tin_lim=45.2))]
E_+=[('섬세 35 나쁨 관1.5',dict(N,**H28,dis_UA=1.5)),('섬세 35 나쁨 관1.0',dict(N,**H28,dis_UA=1.0)),('섬세 35 나쁨 바람310',dict(N,**H28,flow=310)),('섬세 31→37 나쁨 관1.5',dict(AK,T_amb=31.0,amb_ramp=(0.0,30.0,37.0),**V,**HV,dis_UA=1.5))]
HD=dict(drum_motor_W=64.0,drum_heat_f=0.8)
E_+=[('섬세 35 나쁨 드럼열',dict(N,**H28,**HD)),('섬세 35 나쁨 드럼열 관1.5',dict(N,**H28,**HD,dis_UA=1.5)),('섬세 35 드럼열',dict(N,**H28,**HD)),('섬세 29→35 나쁨 드럼열',dict(AK,T_amb=29.0,amb_ramp=(0.0,30.0,35.0),**V,**HV,**HD))]
import time; T0=time.time()
k=int(sys.argv[1]); nm,kw=E_[k]
if len(sys.argv)>2: kw=dict(kw,tmax=float(sys.argv[2])*60)
o=one((nm,10.0 if "기본" in nm else 2.0,*((114,0.66 if "기본" in nm else 0.60) if "나쁨" in nm else (140,None)),kw)); json.dump(o,open(f"/tmp/sim/i{k}.json","w"),ensure_ascii=False); print({a:b for a,b in o.items() if a not in("trace","kw")},flush=True)
