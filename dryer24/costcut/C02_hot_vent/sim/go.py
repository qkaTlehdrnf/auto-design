import sys, os, json, time
from concurrent.futures import ProcessPoolExecutor, as_completed
HP10="/mnt/project-files/dryer24/hp10"; SQ="/tmp/sim/simq"
def one(c):
    nm,L,g,eis,kw=c; t0=time.time()
    sys.dont_write_bytecode=True
    sys.path.insert(0,HP10); sys.path.insert(0,SQ); os.chdir(HP10)
    import sim2q as sim2, perf_air as PA, hx2
    dfl=list(sim2.Cycle2.__init__.__defaults__); dfl[0]=7.0; sim2.Cycle2.__init__.__defaults__=tuple(dfl)
    if eis is not None:
        orig=hx2.Comp.run
        def run(self,*a,**k):
            r=orig(self,*a,**k); f=r["eis"]/eis; W=r["Wel"]*f; r["h2"]+=0.92*(W-r["Wel"])/r["m"]; r["Wsh"]*=f; r["Wel"]=W; r["eis"]=eis; return r
        hx2.Comp.run=run
    a=dict(load=L,hz_warm=55.7,hz_run=45,fan_rpm=PA.rpm_for(285/3600)["rpm"],drum_motor_W=70.0,charge_f=g/140,tmax=420*60,aux_nat=0.001,f_leak=0.02,UA_duct=2.9,fan_pf=92.0/101.8,trace=True); a.update(kw)
    try: r,log=sim2.run(nm,**a)
    except Exception as ex:
        import traceback; return dict(name=nm,error=traceback.format_exc()[-600:])
    cv=lambda v: float(v) if hasattr(v,"item") else v
    k=("time_min","energy_kWh","final_moist_mean_pct","max_Tc_C","max_Pc_bar","max_Tdis_C","max_drum_in_C","max_cloth_C","condensate_kg","water_removed_kg","Cw_pct","hz_mean","trips")
    return dict(name=nm,wall=round(time.time()-t0),**{x:cv(r.get(x)) for x in k},trace=[{q:(round(cv(v),2) if isinstance(cv(v),float) else cv(v)) for q,v in e.items() if q in("t","Tin","Tout","Xm","Tc","hz","W","aux")} for e in log][::5])
R=dict(warm_gate=True,law31=True,rule1227=True,latch64=True,ramp_up=1/60,oil_mode="stop",oil_period=1800.0)
Q=dict(R,lock_after=600.0,cap62=True,dis_UA=0.5,ctrl_W=7.5,pt_snap=True,aux_room=30.5)
M10=dict(drum_motor_W=106.0,drum_heat_f=0.8)
H43=dict(Q,T_amb=43.0,RH_amb=0.30,**M10); H35=dict(Q,T_amb=35.0,RH_amb=0.45,**M10); H23=dict(Q,T_amb=23.0,RH_amb=0.55,**M10)
S={'a':[("43 지금 (보조 팬)",10.0,140,None,H43),("43 배기 H 3%",10.0,140,None,dict(H43,vent_h=0.03)),("43 배기 D 5%",10.0,140,None,dict(H43,vent_d=0.05)),("43 배기 D 10%",10.0,140,None,dict(H43,vent_d=0.10))],
   'b':[("43 나쁜 쪽 지금",10.0,114,0.66,H43),("43 나쁜 쪽 D5",10.0,114,0.66,dict(H43,vent_d=0.05)),("43 충전+5% D5",10.0,147,None,dict(H43,vent_d=0.05)),("43 D7",10.0,140,None,dict(H43,vent_d=0.07)),("35 지금",10.0,140,None,H35),("35 D5",10.0,140,None,dict(H35,vent_d=0.05)),("43 습도50 D5",10.0,140,None,dict(H43,RH_amb=0.5,vent_d=0.05)),("43 습도50 지금",10.0,140,None,dict(H43,RH_amb=0.5)),("23 지금",10.0,140,None,H23),("43 막힌창 (열리지 않음)",10.0,140,None,dict(H43,vent_d=1e-6))],
   'c':[('없음 43 나쁜 쪽',10.0,114,0.66,dict(H43,vent_d=1e-6)),('없음 43 습도50',10.0,140,None,dict(H43,RH_amb=0.5,vent_d=1e-6)),('없음 35',10.0,140,None,dict(H35,vent_d=1e-6)),('없음 43 충전+5% 나쁨',10.0,147,None,dict(H43,vent_d=1e-6,foul_c=0.85))],
   't':[("t",10.0,140,None,dict(H43,tmax=600,vent_d=0.05))]}
if __name__=="__main__":
    w,k=sys.argv[1],int(sys.argv[2]); o=one(S[w][k]); json.dump(o,open(f"/tmp/sim/{w}{k}.json","w"),ensure_ascii=False); print({a:v for a,v in o.items() if a!="trace"},flush=True)
