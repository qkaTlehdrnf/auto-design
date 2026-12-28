"""비상 접촉: 노출 시간과 마찰열 (개념 계산, 시험 근거 없음). 실행 python3 expose.py"""
import numpy as np, json
M,V,P,C,LL=13600.,2100.,150e6,2*np.pi*3200,4610.   # kg, m/s, 기계 동력, 링 둘레, 차로 구간 길이
F=18.7e6; A=2*.150*8.0; krc=40*7850*500.            # 받침 2줄 면적, 강철 k*rho*c
E=.5*M*V*V; T=E/P; f=LL/C; TB=122.                   # 일정 동력 가속(손실 무시), 비상 제동 122 s(r3/safety)
t15=T*(1-(1500/V)**2)
o=dict(E_GJ=E/1e9,가속_s=T,차로비율=f,가속중_차로_s=T*f,가속중_1500이상_s=t15,그중_차로_s=t15*f,이송한번_s=LL/V)
for n,s in [('가속+제동 전체',T+TB),('차로 구간(틈 항상 넓음)',(T+TB)*f),('차로 구간(이송 때만 넓음)',LL/V)]:
    o['허용 전원상실률/h, 발사당 1e-5: '+n]=1e-5*3600/s
o['열']=[]
for mu in (.02,.05,.1,.3):
    for nm,k in (('평균0.19F',.19),('최대0.33F',.33),('끝 최대0.55F',.55)):
        q=mu*k*F*V/A; o['열'].append(dict(mu=mu,경우=nm,발열_MW=mu*k*F*V/1e6,레일표면_한번통과_K=2*.9*q*np.sqrt(8/V/(np.pi*krc)),열_0p8s_MJ=mu*k*F*V*.8/1e6,감속_g=mu*k*F/M/9.81))
json.dump(o,open('expose.json','w'),ensure_ascii=False,indent=1)
for k,v in o.items():
    if k!='열': print(k,'%.3g'%v)
for h in o['열']: print({k:(v if isinstance(v,str) else float('%.3g'%v)) for k,v in h.items()})
