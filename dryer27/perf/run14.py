"""성능 01-01 22:4x: run12 미국 시험의 끝 목표 -4 % -> -1 % (DOE D2 허용 2 % 이하, 센서 여유 3 %p). 잠금 60 그대로"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); S=dict(b.S0,**L); B=dict(b.SB,**L); F=b.c(FpC=1.5,Q=340.,fanW=130.)
U=dict(b.U,Xend=-.01)
J=[("미국 340 끝 -1 %",dict(**U,sk=S,cfg=F)),("미국 340 센서 +1.5 끝 -1 %",dict(**U,sk=B,cfg=F))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run14_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
