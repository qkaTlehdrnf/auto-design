"""안전 시험 빨래 (인증 321·323절): 표시 최대 무게 + 같은 물, 시작 100 %, 23 °C. 함수율이 내려가는 시각을 남김 (모터가 데워지는 것과 견줄 표). python3 run23.py <번호>"""
import run3,run9b as b,json,sys,m27
L=dict(tin_lim=60.,tin_tgt=59.); F=b.c(FpC=1.5,Q=340.,fanW=130.)
J=[(f"{w:.0f}+{w:.0f}kg {n}",w,s) for w,s,n in((17.,b.SB,"센서 +1.5"),(17.,b.S0,"센서 맞음"),(15.,b.SB,"센서 +1.5"))]
i=int(sys.argv[1]); n,w,s=J[i]
m=m27.setup(**F); drum=max(35.,106.*(w/10.)**.85*(321/278.)**.5)
r,log=m.run("x",load=w,X0=1.,Xend=.4,hz_warm=55.7,hz_run=45.,fan_rpm=1,drum_motor_W=drum,tmax=540*60,aux_nat=.001,f_leak=.02,UA_duct=3.3,UA_cab=7.5,drum_heat_f=.8,pt_snap=True,trace=True,**run3.P,**dict(s,**L))
print(n,r["time_min"],r["condensate_kg"],r["trips"],list(log[len(log)//2].items())[:40],flush=True)
json.dump(dict(name=n,time=float(r["time_min"]),water=float(r["condensate_kg"]),log=log),open(f"run23_{i}.json","w"),ensure_ascii=False,default=float)
