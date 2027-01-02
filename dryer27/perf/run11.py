"""성능 01-01 21:2x: 풍량 340 m3/h (전장 권고, 입력 깨끗 128~133 W -> 130) 대 354 (160 W). 핀 1.5, 125 g, 센서 맞음"""
import run3,run9b as b,json,sys
F0=dict(FpC=1.5,Q=340.,fanW=130.)
J=[("미국 핀 1.5 풍량 340",dict(**b.U,sk=b.S0,cfg=b.c(**F0))),("17kg 핀 1.5 풍량 340",dict(load=17.,sk=b.S0,cfg=b.c(**F0))),
   ("미국 핀 1.5 풍량 340 센서 +1.5",dict(**b.U,sk=b.SB,cfg=b.c(**F0))),("미국 핀 1.5 풍량 354 입력 148",dict(**b.U,sk=b.S0,cfg=b.c(FpC=1.5,Q=354.,fanW=148.)))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run11_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
