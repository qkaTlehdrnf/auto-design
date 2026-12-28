# NTC 단선 문턱 여유: 당김 저항 1 %, NTC R25 1 %, B 0.75 %, ADC 오차 8/4096 (가정)
from math import exp
ADC=8/4096; TH=.97
def r(t,k=1,b=3977): return 1e4*k*exp(b*(1/(t+273.15)-1/298.15))
def q(t,up,s=0): R=r(t,1+.01*s,3977*(1+.0075*s)); u=up*(1-.01*s); return R/(R+u)+s*ADC
for up in (24900,10000,2200):
    lo=1-ADC-up/1e6     # 단선 + 1 Mohm 누설
    print(f"당김 {up}: -25 °C 최악 {q(-25,up,1):.4f} ({q(-25,up,1)*4096:.0f}), -40 °C 최악 {q(-40,up,1):.4f}, 단선(누설 1 Mohm) 최저 {lo:.4f}",
      "| 0.97 문턱 여유 -25:", round((TH-q(-25,up,1))*4096), "카운트")
for t in (66,90,105): 
    a=q(t,24900); d=abs(q(t+.5,24900)-q(t-.5,24900)); print(t,"°C 비율",round(a,4),"카운트/K",round(d*4096,2),"ADC 오차 온도 ±",round(ADC/d,1))
