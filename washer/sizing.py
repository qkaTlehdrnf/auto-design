"""큰 그림 계산: 탈수 G, 드럼 벽, 모터·풀리, 히터, 물, EU 등급, 유량. 손계산 수준(메시 해석은 fea/)."""
from spec import *
import json
R={}
# 1 G 와 잔수율 (유럽 등급 B: 45~54 %). 
R['G']=OM**2*R_DR/1000/9.81
# 2 드럼 벽: 젖은 빨래 (마른 10 + 물 60 %) 가 벽을 누름
m_wet=16.0; Rl=0.205; A=2*math.pi*R_DR/1000*(Y_DB-Y_DF)/1000
p=m_wet*OM**2*Rl/A; R['p_cloth_kPa']=p/1e3
R['hoop_MPa']=(p*R_DR/T_DR/1e6, 7750*(OM*R_DR/1000)**2/1e6)
# 3 EU: EEI = 100 EW/SCE, A <= 52 (2019/2014 부속서 II 표 1)
SCE=-0.0025*CAP**2+0.0846*CAP+0.392; R['SCE']=SCE; R['E_A_limit']=0.52*SCE; R['E_Aminus10']=0.9*0.52*SCE
A_=-0.0391*CAP+0.6918;B_=-0.0109*CAP+0.3582;R['weights']=(A_,B_,1-A_-B_)
R['water_cap_L']=2.25*CAP+30
# 4 모터: 벨트 비 i, 세탁 48 rpm 토크, 탈수 가속
i=11.5
J=0.5*0+ (5.0*.25**2+ 16*.205**2+ 1.2*.15**2*.5+2.5*.12**2)  # 드럼+젖은 빨래+풀리+스파이더
R['J']=J
T_wash=10*(1+2.0)*0.45*9.81*0.20*0.62   # 젖은 빨래 30 kg, 뜬 비율 0.45, 들어올림 팔 0.2 m*sin(약 38도)
R['T_wash_drum']=T_wash; R['T_wash_motor']=T_wash/i/0.95; R['P_wash_W']=T_wash*48*2*math.pi/60/0.95
acc=(1400-400)/120*2*math.pi/60; drag=2.0+0.9e-4*OM**2   # 씰 2 N.m + 바람·물막 (가정)
R['T_spin_drum']=J*acc+drag; R['P_spin_W']=(J*acc+drag)*OM/0.93; R['P_hold_W']=drag*OM/0.93
R['motor_rpm']=RPM*i
# 5 히터: 주 세탁 물 (빨래 머금는 물 2.2 L/kg + 자유수 3 L)
for L in (10,5,2.5):
    w=2.2*L*0+1.9*L+3.5; 
    for dT in (23,): R[f'heat_kWh_{L}kg_dT{dT}']=(w*4.186+L*1.4+ 9*0.5+8*1.7)*dT/3600
R['heat_min_2000W_60C']=(1.9*10+3.5)*4.186*45/2.0/60; R['heat_min_1000W_40C']=(1.9*10+3.5)*4.186*25/1.0/60
for k,v in R.items(): print(k, v if not isinstance(v,float) else round(v,3))
json.dump(R,open('sizing.json','w'),indent=1)
