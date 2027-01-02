"""성능 01-01 23:0x: 미국 부록 D2 시험 천 (면·폴리 반반) 흡습 0.04 로, 끝을 완전 건조 기준 1.0 / 1.5 %. 8.45 lb = 3.833 kg 완전 건조, 시작 57.5 %. 입구 규칙, 340 m3/h"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.,regain=0.04,T_amb=23.9,RH_amb=0.50); F=b.c(FpC=1.5,Q=340.,fanW=130.)
rg=0.04; X0=(0.575-rg)/(1+rg)
J=[]
for bd in (0.010,0.015):
    for sk,sn in ((b.S0,"센서 맞음"),(b.SB,"센서 +1.5")):
        J.append((f"미국 8.45 lb 면폴리 끝 {bd*100:.1f}% {sn}",dict(load=3.833*(1+rg),X0=X0,Xend=(bd-rg)/(1+rg),sk=dict(sk,**L),cfg=F)))
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run17_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62")},flush=True)
