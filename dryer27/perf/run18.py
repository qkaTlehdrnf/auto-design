"""성능 01-01 23:2x: run17 (면·폴리, 끝 완전 건조) 에 압축기 데우기 70 / 뒤 65 Hz (전류 한도는 따로). 끝 목표 0.5 % 로 잡아 실제 약 1.0 % 에서 끝나게"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.,regain=0.04,T_amb=23.9,RH_amb=0.50); F=b.c(FpC=1.5,Q=340.,fanW=130.)
rg=0.04; X0=(0.575-rg)/(1+rg)
J=[]
for hw,hr in ((55.7,45.),(70.,65.)):
    for sk,sn in ((b.S0,"센서 맞음"),(b.SB,"센서 +1.5")):
        J.append((f"미국 8.45 lb 면폴리 끝 약 1.0% {hw:g}/{hr:g} Hz {sn}",dict(load=3.833*(1+rg),X0=X0,Xend=(0.005-rg)/(1+rg),hzw=hw,hzr=hr,sk=dict(sk,**L),cfg=F)))
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run18_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","maxW")},flush=True)
