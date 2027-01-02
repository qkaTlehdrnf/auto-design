"""27인치 한국 R: 짐마다 세탁 전력 따로 (전장 wash_power.md), 돌림 비율, 담금 (안 돎) 시간. python3 kr2.py"""
import numpy as np
def kr2(dT,Pf=172,Ph=192,du=.60,t_rot=120,t_soak=0,dPW=0,soak=2.2,free=6.8,keep=.9,cap=25.0):
    R=[]
    for m,P in ((cap,Pf),(cap/2,Ph),(cap/2,Ph)):
        vw=soak*m+free
        e=(vw*1.163+m*.39)*dT+(P-dPW)*du*(t_rot+27)/60+5*t_soak/60+40+30*m/25+30*(t_rot+t_soak)/120
        R.append(e/m)
    return round(sum(R)/3,1)
def lim(L,**k):
    for d in np.arange(0,15,.1):
        if kr2(d,**k)>L: return round(d-.1,1)
    return 15
C={'150 W 가정 (앞 셈)':dict(Pf=150,Ph=150,t_rot=150),
 '전장 가운데 172/192 W, 120분 돎':dict(),
 '전장 가운데, 150분 돎':dict(t_rot=150),
 '전장 나쁜 쪽 238/268 W, 120분':dict(Pf=238,Ph=268),
 '0 $ 안: 0.48 + PFC 쉼 −9 W, 150분 돎 (두드림 같음)':dict(du=.48,dPW=9,t_rot=150),
 '0 $ 안 + 담금 30분 (안 돎)':dict(du=.48,dPW=9,t_rot=150,t_soak=30),
 '0 $ 안 + 담금 60분':dict(du=.48,dPW=9,t_rot=150,t_soak=60),
 '0 $ 안, 나쁜 쪽 W, 150분 + 담금 30':dict(Pf=238,Ph=268,du=.48,dPW=9,t_rot=150,t_soak=30)}
if __name__=='__main__':
    for n,k in C.items(): print(f"{n}: 찬물 R {kr2(0,**k)}, R33 +{lim(33,**k)} K, R35 +{lim(35,**k)} K, 38.3 +{lim(38.3,**k)} K, 두드림 {round(k.get('du',.6)*k.get('t_rot',120))}")
