"""여섯 시장 (2027-01-02): 유럽·영국 10.5 / 5.25 kg, 한국 반 부하 8.5 kg. 23 °C 55 %, 60 -> 0 %, 데운 뒤 45 Hz (에너지 쪽). python3 run21.py <번호>"""
import run3,run9b as b,json,sys
L=dict(tin_lim=60.,tin_tgt=59.); F=b.c(FpC=1.5,Q=340.,fanW=130.)
J=[(f"{w}kg {n}",dict(load=w,sk=dict(s,**L),cfg=F)) for w in(10.5,5.25,8.5) for s,n in((b.S0,"센서 맞음"),(b.SB,"센서 +1.5"))]
if __name__=="__main__":
    i=int(sys.argv[1]); n,k=J[i]; r=run3.dry(**k); json.dump({n:r},open(f"run21_{i}.json","w"),ensure_ascii=False,default=str); print(n,{k:r[k] for k in("time_min","kWh","moist","water_kg","max_Tc","max_in","hz_mean","trips","maxW")},flush=True)
