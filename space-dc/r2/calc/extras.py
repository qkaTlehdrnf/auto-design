import json,numpy as np
from params import *
S=json.load(open('sizing.json')); Y=json.load(open('../orbit/yearsim.json')); o={}
# 미소운석 천공 (Gruen 1985 행성간 플럭스, 지구 차폐, 단일벽 Cour-Palais)
def grun(m): return 3.15576e7*((2.2e3*m**.306+15)**-4.38+1.3e-9*(m+1e11*m**2+1e27*m**4)**-.36+1.3e-16*(m+1e6*m**2)**-.85)
def dc(t_cm,V=20.,rp=1.0,rt=2.7,BH=95,C=5.1):   # 1.8*p = t
    return (t_cm/1.8/(5.24*BH**-.25*(rp/rt)**.5*(V/C)**(2/3)))**(18/19)
sh=(1+np.cos(np.arcsin(RE/(RE+ALT))))/2
def hits(t,A): d=dc(t); return d*10,grun(np.pi/6*d**3)*sh*A*5
nhp=S['loop']['n_heatpipe']
for F in (1,3,10):   # 우주쓰레기 몫을 모르므로 운석 플럭스 배수로 민감도
    d,N=hits(.13,nhp*HP_L*HP_OD*2); f=N*F/nhp
    d2,N2=hits(.55,4*(RD_L+1)*.036*2); n=N2*F   # 루프 하나의 헤더 관 노출면
    o[f'천공 x{F}']=dict(히트파이프_상실_개=N*F,히트파이프_상실_비율=1-np.exp(-f),헤더_임계_mm=d2,헤더_루프당_천공=n,P_두루프_모두_상실=(1-np.exp(-n))**2,P_루프_하나이상_상실=1-np.exp(-2*n))
# 방사선: 150 rad/년, HBM 정정불가 44~50 rad/건
o['HBM_UECC_days']=365.25/(150/np.array([44,50])*72)
# 전개 상태 1차 진동수 (외팔보)
def f1(EI,ml,L): return 3.516/(2*np.pi)*np.sqrt(EI/(ml*L**4))
EIb=2*120e9*np.pi*.0739**3*.002; I=dict((a,b*(1+c)) for a,b,c in S['mass']['items']); g=lambda k:sum(v for a,v in I.items() if k in a); mr=(g('방열 패널')+g('방열판 헤더'))/2/RD_L
o['방열판_전개_Hz']=f1(EIb,mr,RD_L); EIa=2*120e9*np.pi*.0443**3*.0015; ma=(g('날개 4장')+g('봉지'))/4/WG_L
o['전지날개_전개_Hz']=f1(EIa,ma,WG_L)
W=S['mass']['launch']; av=(Y['L24_deg1.0']['IT_mean_kW']+Y['L24_deg0.88']['IT_mean_kW'])/2
gh=72*8766*5*av/(P_TDP/1e3)
o['배터리_132kW_식중_유지_kg']=(P_TDP/ETA_CONV+P_BUS+P_PUMP)*.35/.4/118
o['평균연산_kW']=av; o['발사비_$_kWyr']=74e6/av/5; o['발사비_$_GPUh']=74e6/gh; o['GPUh_5yr']=gh
o['발사비 1$/GPUh 가 되는 단가_$_kg']=gh/W; o['kg_per_kW']=W/av
o['150kg_발사체_위성_kW']=150*P_TDP/W/1e3
print(json.dumps(o,ensure_ascii=False,indent=1,default=lambda x:np.asarray(x).tolist())); json.dump(o,open('extras.json','w'),ensure_ascii=False,indent=1,default=lambda x:np.asarray(x).tolist())
