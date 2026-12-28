# 몸통 NTC 부착 검사: 정전류로 센서를 데워 오름을 잼. 한 덩어리 열 모형. 부품값은 비슷한 품 자료:
#  뜬 센서 (금속 통) TDK M703: 5.7 mW/K, 36 s, 정격 150 mW / 금속에 붙은 고리형 Vishay NTCALUG01A: 13 mW/K, 5 s (100 cm2 알루미늄 판)
import math
R=lambda T:1e4*math.exp(3977*(1/(T+273.15)-1/298.15))
def run(I,d,tau,Ta,ts):
    x=0;out=[];pk=0;dt=.05;n=0
    for t in ts:
        while n*dt<t: p=I*I*R(Ta+x); pk=max(pk,p); x+=dt/tau*(p*1e3/d-x); n+=1
        out.append(x)
    return out,pk*1e3,I*R(Ta)
print("뜸/붙음  방열  시상수 실온  전류   전력최대 전압  15초 20초 60초  60/15")
for I in (1.41e-3,2.5e-3,3.0e-3):
  for nm,d,tau in (("뜸",5.7,36),("뜸",7.5,45),("뜸",4.5,30),("붙음",13,5),("붙음",11,8),("붙음",20,5)):
    for Ta in (18,25,30):
      o,p,v=run(I,d,tau,Ta,(15,20,60)); print(f"{nm}\t{d}\t{tau}\t{Ta}\t{I*1e3:.2f} mA\t{p:.0f} mW\t{v:.0f} V\t{o[0]:.1f}\t{o[1]:.1f}\t{o[2]:.1f}\t{o[2]/o[0]:.2f}")
