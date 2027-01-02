"""인증 첫 판정 (2027-01-01) 뒤: 24인치 확정 보호 (r1231x 의 Q23 과 같은 인자: 62 C 감속, 64 C 잠금 + 보조 팬, 66 C 정지) 를 켠 계산. run2 는 이 보호가 꺼져 있었음. python3 run3.py <번호>"""
import m27,json,sys,time
P=dict(warm_gate=True,law31=True,rule1227=True,latch64=True,ramp_up=1/60,oil_mode="stop",oil_period=1800.,lock_after=600.,cap62=True,dis_UA=.5,ctrl_W=7.5)
D=dict(Lf=286.,Vd=10.,cap_D=1.5e-3,cap_L=1.5,charge=145.,Q=360.,fanW=118.,rows_c=5)
DOE=dict(load=4.10,X0=.472,Xend=-.04)
H=dict(T_amb=35.,RH_amb=.6,aux_room=30.5)
def v(**k): return dict(D,**k)
J=[("17kg 35C",dict(load=17.,sk=H,cfg=D)),("17kg 23C",dict(load=17.,cfg=D)),("17kg 23C 130g",dict(load=17.,cfg=v(charge=130.))),
("미국 55.7/45",dict(**DOE,cfg=D)),("미국 70/65",dict(**DOE,hzw=70.,hzr=65.,cfg=D)),("미국 풍량 420",dict(**DOE,cfg=v(Q=420.,fanW=118.*(420/360)**3))),("미국 130g",dict(**DOE,cfg=v(charge=130.))),
("10.5kg",dict(load=10.5,cfg=D)),("5.25kg",dict(load=5.25,cfg=D)),("미국 55.7/55.7",dict(**DOE,hzr=55.7,cfg=D))]
def dry(load,cfg,X0=.60,Xend=0.,hzw=55.7,hzr=45.,sk={}):
    s=m27.setup(**cfg); drum=max(35.,106.*(load/10.)**.85*(321/278.)**.5)
    out=s.run("x",load=load,X0=X0,Xend=Xend,hz_warm=hzw,hz_run=hzr,fan_rpm=1,drum_motor_W=drum,tmax=540*60,aux_nat=.001,f_leak=.02,UA_duct=3.3,UA_cab=7.5,drum_heat_f=.8,pt_snap=hzw<56,trace=True,**P,**sk)
    r,log=out; d=[e for e in log if e.get("Tc") is not None]
    g=lambda k:float(r[k])
    return dict(time_min=g("time_min"),kWh=g("energy_kWh"),moist=g("final_moist_mean_pct"),water_kg=g("condensate_kg"),max_Tc=g("max_Tc_C"),max_in=g("max_drum_in_C"),max_Pc=g("max_Pc_bar"),max_Tdis=g("max_Tdis_C"),hz_mean=g("hz_mean"),trips=r["trips"],
        aux_min=sum(1 for e in log if e.get("aux")),maxW=max(float(e["W"]) for e in d if e.get("W")),min_over62=sum(1 for e in d if float(e["Tc"])>62),drum_W=round(drum),wall=r["wall_s"])
if __name__=="__main__":
    i=int(sys.argv[1]); n,k=J[i]
    try: r=dry(**k)
    except Exception:
        import traceback; r=dict(err=traceback.format_exc()[-600:])
    json.dump({n:r},open(f"run3_{i}.json","w"),ensure_ascii=False,default=str); print(n,r,flush=True)
