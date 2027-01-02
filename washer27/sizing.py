"""큰 그림: 탈수 G·잔수율, 모터 토크(벨트 대 직결), 북미 EER/WER 어림, 히터·회로 전류, 드럼 벽 응력. 손계산 수준."""
from spec import *
import json
R={}; g=9.81
R['G']=OM**2*R_DR/1000/g
# DOE 시험천 표준 잔수율 (10 CFR 430 부록 J3 표 8.7, 따뜻한 물·4분): 350 g 33.1, 500 g 28.7, 650 g 26.4 %
R['RMC_std_4min']=28.7+(R['G']-500)/150*(26.4-28.7)
RMC=R['RMC_std_4min']+5   # 실제 기계는 거품·편심 되풀이로 +3~7 %p (가정)
R['RMC_design']=RMC
# EER (부록 J): lb/kWh. 건조 에너지 = (RMC-2%)*0.5 kWh/lb*건조기 사용 0.91 (식은 기억값, 원문 대조 필요), 기계·온수는 kWh/lb
for rm in (RMC,RMC+6):
    dry=(rm-2)/100*0.5*0.91; 
    for mach in (0.018,0.035): R[f'EER_rmc{rm:.0f}_m{mach}']=1/(dry+mach)
R['EER_2028']=5.52; R['WER_2028']=0.77
# 1 드럼 모터: 빨래 젖은 무게 x 팔. 24인치와 같은 식 (뜬 비율 0.45, 팔 0.81R*sin38)
for cap in (9.3,CAP_KR):
    T=cap*3.0*0.45*g*(0.81*R_DR/1000)*0.62; R[f'T_wash_drum_{cap}']=T; R[f'T_wash_motor_{cap}']=T/RATIO/0.95; R[f'P_wash_{cap}']=T*45*2*math.pi/60/0.95
# 회전자 부피 기준 토크: 표면 전단 15 kPa 연속 (축 팬 없이), 회전자 Ø66
for L in (50,80): R[f'T_cont_stack{L}']=2*math.pi*0.033**2*L/1000*15e3
R['T_rms_wash_motor']=R[f'T_wash_motor_{CAP_KR}']*math.sqrt(0.55)     # 돌림 55 %
# 2 탈수: 관성, 공기 마찰(원통 Cf 0.008, 구멍 벽), 실 2, 베어링·벨트 0.8, 물막 1 N.m
for cap in (9.3,CAP_KR):
    J=8.5*.287**2+cap*1.6*.235**2+1.2*.15**2+2.5*.15**2
    r,L=R_DR/1000,(Y_DB-Y_DF)/1000; Tw=0.5*1.2*OM**2*r**4*2*math.pi*L*0.008+2+.8+1
    acc=(1300-400)/240*2*math.pi/60; R[f'J_{cap}']=J; R[f'T_hold_{cap}']=Tw; R[f'P_hold_{cap}']=Tw*OM/0.85; R[f'P_acc_{cap}']=(Tw+J*acc)*OM/0.85
# 3 드럼 벽
for cap in (CAP_KR,):
    m=cap*1.5; A=2*math.pi*R_DR/1000*(Y_DB-Y_DF)/1000; p=m*OM**2*0.235/A; R['p_cloth_kPa']=p/1e3; R['hoop_MPa']=p*R_DR/T_DR/1e6+7750*(OM*R_DR/1000)**2/1e6
# 4 미국 120 V 15 A 콘센트: 연속 12 A = 1,440 W
R['US_heater_W']=1100; R['heat_min_US_9kg_15to40']=(1.9*9.3+5)*4.186*25/1.1/60; R['heat_min_KR_25kg_15to40_2000W']=(1.7*25+6)*4.186*25/2.0/60
for k,v in R.items(): print(f'{k:32s}',round(v,3))
json.dump(R,open('calc/sizing.json','w'),indent=1)
