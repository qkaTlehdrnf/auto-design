"""27인치 건조기 성능: 24인치 성능 부서 모델 (perf/cmp_qa/simq/sim2q.py) 을 그대로 쓰고 형상·풍량·압축기만 바꾼다 (원본은 고치지 않음)."""
import os, sys
os.environ["SIMQ_EVAP"]="2"
HP10="/mnt/project-files/dryer24/hp10"; SQ="/mnt/project-files/dryer24/perf/cmp_qa/simq"
sys.path[:0]=[SQ,HP10]
def setup(Lf=256., Vd=7.0, nc_e=2, cap_D=1.4e-3, cap_L=1.8, charge=140., Q=285., fanW=None, rows_c=4, nE=8, nC=7, FpC=1.81, rows_e=3):
    import sim2q as s, perf_air as PA
    from hx2 import Coil
    s.EV=Coil("evap",rows_e,nE,150./nE,58.6/3,2.54,Lf,Do=5.0,Di=4.6,nseg=8,ncirc=nc_e)
    s.CO=Coil("cond",rows_c,nC,150.0/nC,76.8/4,FpC,Lf,Do=5.0,Di=4.6,nseg=8)
    d=list(s.Cycle2.__init__.__defaults__); d[0]=Vd; s.Cycle2.__init__.__defaults__=tuple(d)
    s.DESIGN.update(charge_g=charge,cap_D=cap_D,cap_L=cap_L,Vd=Vd)
    W=fanW if fanW else 92.0*(Q/285.)
    PA.operate=lambda rpm,**k: dict(Q_m3h=Q,elec_W=W)
    PA.rpm_for=lambda *a,**k: dict(rpm=0)
    return s
def dry(load,X0=.60,Xend=0.,drum=None,drum24=False,hzw=55.7,hzr=45.,tmax=540,**cfg):
    import time
    sk=dict((k,cfg.pop(k)) for k in list(cfg) if k in("T_amb","RH_amb","aux_room"))
    s=setup(**cfg)
    if drum is None: drum=max(35.,106.*(load/10.)**0.85*(1. if drum24 else (321/278.)**.5))
    r=s.run("x",load=load,X0=X0,Xend=Xend,hz_warm=hzw,hz_run=hzr,fan_rpm=1,drum_motor_W=drum,tmax=tmax*60,aux_nat=.001,f_leak=.02,
            UA_duct=2.9 if drum24 else 3.3,UA_cab=6.0 if drum24 else 7.5,drum_heat_f=.8,rule1227=True,**sk)
    return {k:r[k] for k in("time_min","energy_kWh","final_moist_mean_pct","final_moist_p95_pct","condensate_kg","Cw_pct","max_Tc_C","max_drum_in_C","max_Pc_bar","hz_mean","trips","wall_s")}|dict(drum_W=round(drum),load=load)
