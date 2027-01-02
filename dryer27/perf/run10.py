"""막힌 필터 (인증 19:5x 부탁). 24인치 팬·필터 식 (perf_air.operate) 의 풍량 비를 27인치에 그대로 씀: 막힘 80 % 0.837, 95 % 0.345. 드럼 입구 규칙 57 감속·60 정지"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); S=dict(b.S0,**L); H=dict(run3.H,tc_off=0.,**L); q=lambda r,w:dict(FpC=1.5,Q=354.*r,fanW=160.*w)
J=[("17kg 23C 막힘 95 %",dict(load=17.,sk=S,cfg=b.c(**q(.345,.571)))),("17kg 35C 막힘 95 %",dict(load=17.,sk=H,cfg=b.c(**q(.345,.571)))),("17kg 23C 막힘 80 %",dict(load=17.,sk=S,cfg=b.c(**q(.837,.914)))),("17kg 35C 막힘 80 %",dict(load=17.,sk=H,cfg=b.c(**q(.837,.914))))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run10_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","aux_min","maxW")},flush=True)
