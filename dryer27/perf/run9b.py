"""인증 (18:48 UTC): 센서 맞음 (tc_off 0) 을 기본으로, 125 g, 회로 순서는 CAD 대로. 미국 시험 76분 이하로 줄일 길. fanW 는 핀을 촘촘히 한 몫 어림"""
import run3,run7_cfg as q,json,sys,hx2
import run8_path
C=dict(q.NA,charge=125.); S0=dict(tc_off=0.); SB=dict(tc_off=1.5); U=run3.DOE
def c(**k): return dict(C,**k)
F=dict(FpC=1.5,Q=354.,fanW=160.)   # 전장: 송풍 입력 160 W 이하 -> 풍량을 줄임
J=[("미국 기준",dict(**U,sk=S0,cfg=C)),
("미국 응축기 핀 1.5",dict(**U,sk=S0,cfg=c(FpC=1.5,fanW=167.))),
("미국 데운 뒤도 55.7 Hz",dict(**U,sk=S0,hzr=55.7,cfg=C)),
("미국 핀 1.5 + 55.7 Hz",dict(**U,sk=S0,hzr=55.7,cfg=c(FpC=1.5,fanW=167.))),
("미국 풍량 390",dict(**U,sk=S0,cfg=c(Q=390.,fanW=197.))),
("미국 핀 1.5 + 55.7 Hz 센서 +1.5",dict(**U,sk=SB,hzr=55.7,cfg=c(FpC=1.5,fanW=167.))),
("미국 기준 센서 +1.5",dict(**U,sk=SB,cfg=C)),
("17kg 기준",dict(load=17.,sk=S0,cfg=C)),
("17kg 핀 1.5",dict(load=17.,sk=S0,cfg=c(FpC=1.5,fanW=167.))),
("미국 공기 새기 절반 1 %",dict(**U,sk=dict(S0,f_leak=.01),cfg=C))]
J+=[("미국 핀 1.5 송풍 160",dict(**U,sk=S0,cfg=c(**F))),("미국 핀 1.5 송풍 160 센서 +1.5",dict(**U,sk=SB,cfg=c(**F))),("17kg 핀 1.5 송풍 160",dict(load=17.,sk=S0,cfg=c(**F))),("17kg 35C 핀 1.5 송풍 160",dict(load=17.,sk=dict(run3.H,tc_off=0.),cfg=c(**F)))]
if __name__=="__main__":
    i=int(sys.argv[1]); n,k=J[i]
    if "f_leak" in k["sk"]:
        import m27,sim2q; r0=sim2q.run; f=k["sk"].pop("f_leak"); sim2q.run=lambda *a,**w:r0(*a,**dict(w,f_leak=f))
    r=run3.dry(**k); json.dump({n:r},open(f"run9_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
