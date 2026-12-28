import json,numpy as np
from params import *
S=json.load(open('sizing.json')); Y=json.load(open('../orbit/yearsim.json')); o={}
# 미소운석 천공 (Gruen 1985 행성간 플럭스, 지구 차폐, 단일벽 Cour-Palais)
def grun(m): return 3.15576e7*((2.2e3*m**.306+15)**-4.38+1.3e-9*(m+1e11*m**2+1e27*m**4)**-.36+1.3e-16*(m+1e6*m**2)**-.85)
def dc(t_cm,V=20.,rp=1.0,rt=2.7,BH=95,C=5.1):   # 1.8*p = t
    return (t_cm/1.8/(5.24*BH**-.25*(rp/rt)**.5*(V/C)**(2/3)))**(18/19)
nt=2*200; Atube=nt*6*.0056*2; sh=(1+np.cos(np.arcsin(RE/(RE+ALT))))/2
for nm,t in (('튜브 벽 0.8 + 면재 0.3 mm',.11),('보강띠 0.5 mm 추가',.16)):
    d=dc(t); mm=np.pi/6*d**3; N=grun(mm)*sh*Atube*5; o['운석 '+nm]=dict(d_crit_mm=d*10,hits_5yr=N,P_leak=1-np.exp(-N),P_one_loop_survives=1-(1-np.exp(-N/2))**2)
# 방사선: 150 rad/년, HBM 정정불가 44~50 rad/건
o['HBM_UECC_days']=365.25/(150/np.array([44,50])*72)
# 전개 상태 1차 진동수 (외팔보)
def f1(EI,ml,L): return 3.516/(2*np.pi)*np.sqrt(EI/(ml*L**4))
EIb=2*120e9*np.pi*.0739**3*.002; mr=(1082.8+300)*1.25/2/18
o['방열판_전개_Hz']=f1(EIb,mr,18); EIa=2*120e9*np.pi*.0443**3*.0015; ma=575*24/26*1.2/24
o['전지날개_전개_Hz']=f1(EIa,ma,24)
W=S['mass']['launch']; av=(Y['L24_deg1.0']['IT_mean_kW']+Y['L24_deg0.88']['IT_mean_kW'])/2
gh=72*8766*5*av/(P_TDP/1e3)
o['평균연산_kW']=av; o['발사비_$_kWyr']=74e6/av/5; o['발사비_$_GPUh']=74e6/gh; o['GPUh_5yr']=gh
o['발사비 1$/GPUh 가 되는 단가_$_kg']=gh/W; o['kg_per_kW']=W/av
o['150kg_발사체_위성_kW']=150*P_TDP/W/1e3
print(json.dumps(o,ensure_ascii=False,indent=1,default=lambda x:np.asarray(x).tolist())); json.dump(o,open('extras.json','w'),ensure_ascii=False,indent=1,default=lambda x:np.asarray(x).tolist())
