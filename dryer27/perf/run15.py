"""미국 시험 끝 목표 확인: 시작 47.2 % 는 1.575/1.07-1 (완전 건조 기준 57.5 % 를 표준 상태 기준으로). 같은 환산이면 끝 2 % 는 1.02/1.07-1 = -4.67 %. python3 run15.py <번호>"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); F=b.c(FpC=1.5,Q=340.,fanW=130.); U=dict(b.U,Xend=-.0467)
J=[("미국 340 끝 -4.67",dict(**U,sk=dict(b.S0,**L),cfg=F)),("미국 340 끝 -4.67 센서 +1.5",dict(**U,sk=dict(b.SB,**L),cfg=F))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run15_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","water_kg","max_Tc","max_in","trips")},flush=True)
