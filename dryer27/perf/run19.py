"""성능 01-01 23:5x: 인증 287절 Normal 끝 평균 1.6 % (완전 건조) 를 겨냥 (끝 판정 Xend+0.5 %p 라 목표 1.1 %). 데운 뒤 45 -> 49 Hz 로 가운데 구간 줄이기"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.,regain=0.04,T_amb=23.9,RH_amb=0.50); F=b.c(FpC=1.5,Q=340.,fanW=130.)
rg=0.04; X0=(0.575-rg)/(1+rg); XE=(0.011-rg)/(1+rg)
J=[]
for hr in (45.,49.):
    for sk,sn in ((b.S0,"센서 맞음"),(b.SB,"센서 +1.5")):
        J.append((f"미국 8.45 lb 면폴리 끝 약 1.6% 55.7/{hr:g} Hz {sn}",dict(load=3.833*(1+rg),X0=X0,Xend=XE,hzw=55.7,hzr=hr,sk=dict(sk,**L),cfg=F)))
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run19_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","maxW")},flush=True)
