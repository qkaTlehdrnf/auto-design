"""미국 시험 80분 (01-02 11:5x UTC, 코디네이터 물음): 끝 평균 1.6 % (완전 건조, 인증 287절) 로 run20 과 같은 조건에 풍량·응축기·회전수를 한계까지. 실제 안이 아니라 상한을 봄 (전류·특허·자리 무시). python3 run24.py <번호>"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.,regain=0.04,T_amb=23.9,RH_amb=0.50)
rg=0.04; X0=(0.575-rg)/(1+rg); XE=(0.011-rg)/(1+rg); R=b.C.get("rows_c",5)
Q3=130.*(390/340.)**3
K=lambda sk,hr,**f: dict(load=3.833*(1+rg),X0=X0,Xend=XE,hzw=55.7,hzr=hr,sk=dict(sk,**L),cfg=b.c(FpC=1.5,**f))
J=[("풍량 390, 49 Hz 센서 맞음",K(b.S0,49.,Q=390.,fanW=Q3)),
(f"응축기 {R+2}열, 49 Hz 센서 맞음",K(b.S0,49.,Q=340.,fanW=145.,rows_c=R+2)),
(f"풍량 390 + 응축기 {R+2}열 + 55.7 Hz 센서 맞음",K(b.S0,55.7,Q=390.,fanW=Q3*1.1,rows_c=R+2)),
(f"풍량 390 + 응축기 {R+2}열 + 55.7 Hz 센서 +1.5",K(b.SB,55.7,Q=390.,fanW=Q3*1.1,rows_c=R+2))]
i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run24_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","max_Tc","max_in","hz_mean","trips","min_over62","maxW","aux_min")},flush=True)
