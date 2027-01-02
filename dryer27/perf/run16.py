"""성능 01-01 22:5x: 미국 시험 끝 목표를 완전 건조 기준으로 (2 % = 표준 상태 -4.67 %). 여유 둔 1 % (= -5.61 %) 도. 입구 규칙, 340 m3/h"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); F=b.c(FpC=1.5,Q=340.,fanW=130.)
J=[]
for xe,nm in ((-.0467,"완전 건조 2 %"),(-.0561,"완전 건조 1 %")):
    for sk,sn in ((b.S0,"센서 맞음"),(b.SB,"센서 +1.5")):
        J.append((f"미국 340 끝 {nm} {sn}",dict(**dict(b.U,Xend=xe),sk=dict(sk,**L),cfg=F)))
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run16_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62")},flush=True)
