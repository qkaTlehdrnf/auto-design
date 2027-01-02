"""풍량 340, 송풍 입력 130 W (깨끗할 때 128~133). run11 과 같으나 펌웨어의 드럼 입구 규칙 (57 부터 1 K 에 8 Hz 감속, 60 정지) 을 넣음. python3 run12.py <번호>"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); S=dict(b.S0,**L); B=dict(b.SB,**L); H=dict(run3.H,tc_off=0.,**L); F=b.c(FpC=1.5,Q=340.,fanW=130.)
J=[("미국 340",dict(**b.U,sk=S,cfg=F)),("미국 340 센서 +1.5",dict(**b.U,sk=B,cfg=F)),("17kg 340",dict(load=17.,sk=S,cfg=F)),("17kg 340 센서 +1.5",dict(load=17.,sk=B,cfg=F)),("17kg 35C 340",dict(load=17.,sk=H,cfg=F))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run12_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
