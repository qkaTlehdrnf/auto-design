"""호주 표시 용량 (2027-01-02). 시작 함수율 90 % 는 완전 건조 무게 기준이라 (인증, 정부 2016-11 보고서; 2021년판 본문 미확인) 우리 표준 상태 식으로 79.2 %. 23 °C 55 %, 79.2 -> 0 %. python3 run22.py <번호>"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); F=b.c(FpC=1.5,Q=340.,fanW=130.)
J=[(f"{w}kg {h:.0f}Hz {n}",dict(load=w,X0=.792,hzr=h,sk=dict(s,**L),cfg=F)) for w,h,s,n in((15.,45.,b.S0,"센서 맞음"),(15.,45.,b.SB,"센서 +1.5"),(17.,45.,b.SB,"센서 +1.5"),(17.,55.7,b.SB,"센서 +1.5"))]
if __name__=="__main__":
    i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run22_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","water_kg","max_Tc","max_in","hz_mean","trips","maxW")},flush=True)
