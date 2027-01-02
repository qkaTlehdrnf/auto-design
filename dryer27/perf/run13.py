"""성능 01-01 22:3x: run12 + 데우기 잠금 문턱 60 -> 61.5 °C (warm_C). 미국 시험 여유 보기"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.,warm_C=61.5); S=dict(b.S0,**L); B=dict(b.SB,**L); F=b.c(FpC=1.5,Q=340.,fanW=130.)
J=[("미국 340 잠금 61.5",dict(**b.U,sk=S,cfg=F)),("미국 340 센서 +1.5 잠금 61.5",dict(**b.U,sk=B,cfg=F)),("17kg 340 센서 +1.5 잠금 61.5",dict(load=17.,sk=B,cfg=F))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run13_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
