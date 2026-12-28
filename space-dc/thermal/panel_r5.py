"""r5: 뜨거운 구역(물 45 C 계통, 열의 90%)과 저온 구역(공기 계통, 10%)으로 나눈 방열판 능력"""
import json,numpy as np
from panel import *
n=len(ys); nc=int(round(n*P.COLD)); cold,hot=slice(0,nc),slice(nc,n)
def march2(Tin,mdot,E,eta,R,sl):
    T=Tin; w=3*dx*.98; J=list(range(n))[sl]; H=xs>-4; qs=0
    for half,order in((H,J),(~H,J[::-1])):
        for j in order:
            e=E[half,j].mean(); q=600.
            for _ in range(8): Tb=T-q*R; q=eta*(2*P.EPS_R*P.SB*Tb**4-e)
            T-=q*w/(mdot*4950.); qs+=q*w
    return T,2*qs
def cap(E,Tsup,mdot,sl,eta=.9255,R=P.R_HP):
    lo,hi=Tsup-5,Tsup+80
    for _ in range(45):
        m=(lo+hi)/2; To,Q=march2(m,mdot,E,eta,R,sl); lo,hi=(m,hi) if To<Tsup else (lo,m)
    return Q,m
W=dict(Ta=313.,t=np.radians(30),qE=260,al=.22); N=dict(Ta=317.,t=0,qE=237,al=.18); out={}
base=env(317.)
for nm,c,k,one in(('공칭',N,{},0),('한 루프 고장, 공칭',N,dict(mdot=1.25,R=P.R_HP+P.R1_ADD),1),('최악 (31도, 지구복사 260, 5년)',W,{},0),('한 루프 고장, 최악',W,dict(mdot=1.25,R=P.R_HP+P.R1_ADD),1),('히트파이프 5% 상실, 최악',W,dict(eta=.9255*.95),0)):
    E=env(c['Ta'],c['qE'],alpha=c['al'])+(np.mean([sunmap(c['t'],p) for p in ph],0) if c['t']>0 else 0)*c['al']/.18*1.033
    Qh,Ti=cap(E,315.15,k.get('mdot',1.45),hot,k.get('eta',.9255),k.get('R',P.R_HP)); Qc,Tc=cap(E,P.T_COLD+273.15,.13,cold,k.get('eta',.9255),P.R_COLD)
    ov=(P.P_PUMP1 if one else P.P_PUMP)+P.P_BUS
    ith=(Qh-ov)/(1/P.ETA_CONV-P.AIR); itc=Qc/P.AIR; out[nm]=dict(뜨거운_kW=Qh/1e3,저온_kW=Qc/1e3,T_in_C=Ti-273.15,저온_되돌이_C=Tc-273.15,IT한계_뜨거운=ith/1e3,IT한계_저온=itc/1e3,IT_limit_kW=min(ith,itc)/1e3); print(nm,{a:round(float(v),1) for a,v in out[nm].items()})
for nm,c in(('공칭',N),('최악',W)):   # 저온 회로 상실: 주회로 전체를 24 C 공급으로 낮춰 물과 공기를 함께 식힘
    E=env(c['Ta'],c['qE'],alpha=c['al'])+(np.mean([sunmap(c['t'],p) for p in ph],0) if c['t']>0 else 0)*c['al']/.18*1.033
    Q,_=cap(E,P.T_COLD+273.15,1.45,hot); out['저온 회로 상실, '+nm]=dict(Q_kW=Q/1e3,IT_limit_kW=(Q-P.P_PUMP-P.P_BUS)*P.ETA_CONV/1e3); print('저온 회로 상실',nm,out['저온 회로 상실, '+nm])
for x in(.10,.13):
    for nm in('공칭','최악 (31도, 지구복사 260, 5년)'):
        q=out[nm]; h=(q['뜨거운_kW']-(P.P_PUMP+P.P_BUS)/1e3)/(1/P.ETA_CONV-x); c=q['저온_kW']/x; out[f'공기 열 {x*100:.0f}%, {nm}']=dict(IT_limit_kW=min(h,c)); print('공기 열',x,nm,'뜨거운',round(h,1),'저온',round(c,1))
print('저온 구역 면적',P.A_RAD*nc/n); json.dump(out,open('panel_r5.json','w'),ensure_ascii=False,indent=1,default=float)
