import json,numpy as np
from params import *
# 1) 전지 온도와 출력 (평균 정상상태)
def array(cosi,deg,qE=237.,Fe=0.28):
    T=320.
    for _ in range(200):
        eta=ETA_CELL*(1+TC*(T-301.15))*deg
        q=ALPHA_CELL*S0*cosi-eta*PACK*S0*cosi+2*Fe*qE*0.85
        T=(q/((EPS_F+EPS_B)*SB))**.25
    return A_ARR*PACK*eta*S0*cosi*F_MISC,T
out={}
for n,c,d in [('BOL 수직',1,1),('5년 수직',1,DEG5),('5년 31도 12월',np.cos(np.radians(31.2))*1.033,DEG5)]:
    P,T=array(c,d); it=P*ETA_CONV-P_BUS-P_PUMP
    out[n]=dict(P_arr_kW=P/1e3,T_C=T-273.15,P_IT_kW=it/1e3)
# 2) 방열판 핀 효율, 튜브
def fin(p,t2=0.0006,k=150.,T=318.):
    m=np.sqrt(2*4*EPS_R*SB*T**3/(k*t2)); x=m*(p-0.008)/2; return np.tanh(x)/x
out['fin_eta']={f'{int(p*1000)}mm':fin(p) for p in (.06,.09,.12,.18)}
mdot=.725; cp=4950.; rho=560.; mu=1.0e-4; kf=.42; D=D_HDR   # 날개당 루프 하나 (두 루프 병렬)
v=mdot/(rho*np.pi*D*D/4); Re=rho*v*D/mu; Pr=mu*cp/kf; Nu=.023*Re**.8*Pr**.4; h=Nu*kf/D
Lr=2*(RD_L+3); dp=.020*(Lr/D)*rho*v*v/2+NPAN*2*1.5*rho*v*v/2
nhp=int(RD_L/HP_P)*2*2; qhp=(P_TDP/ETA_CONV+P_PUMP+P_BUS)/nhp
out['loop']=dict(v=v,Re=Re,h=h,dp_kPa=dp/1e3,dT_loop=(P_TDP/ETA_CONV+P_PUMP+P_BUS)/(4*mdot*cp),pump_NH3_W=4*mdot/rho*(dp+60e3)/.35,n_heatpipe=nhp,q_per_pipe_W=qhp,QL_Wm=qhp/2*.5*(HP_L/2+.075))
m1=2*mdot*1.25/1.45; v1=m1/(rho*np.pi*D*D/4); dp1=dp*(v1/v)**2
out['loop'].update(dp_one_loop_kPa=dp1/1e3,pump_NH3_one_loop_W=2*m1/rho*(dp1+60e3)/.35,pump_water_W=177/6e4*18.4*6894.8/.35)
out['EP_eff']=float(np.cos(np.radians(EP_G))*np.cos(np.radians(EP_B)))
# 3) 질량표 (현재 최선 추정, 여유)
W28=S0*ETA_CELL*PACK*A_ARR
rad_area=A_RAD
rm=dict(facesheet=2*.0003*2700,heatpipe=.26/HP_P,core_adh=.88,coating=.45)
rad_kgm2=sum(rm.values())
M=[ # 이름, kg, 여유, 질량중심 x,y,z (전개)
('태양전지 날개 4장 (71 W/kg)',W28/71,.20,(0,0,0)),
('날개 회전 힌지와 고정구',160,.20,(-1.0,0,0)),
('전지 가장자리 봉지 (160 V)',A_ARR*PACK*.15,.25,(0,0,0)),
('방열 패널 2날개',rad_kgm2*rad_area,.25,(-4,0,0)),
('방열판 헤더, 회전 이음, 전개기구',4*(RD_L+1)*4.9+(NPAN+1)*8*2.2+60+4*(RD_L+.4)*2*np.pi*.0739*.002*1600+60,.25,(-4,0,0)),
('펌프, 열교환기, 배관, 냉각수 (암모니아 4대, 물 4대, 우회 밸브)',350,.20,(-5.0,0,0)),
('공기 냉각용 저온 회로 (펌프 4대, 열교환기 2, 헤더 40 m, 이음 24, 덕트)',150,.25,(-4.5,0,0)),
('연산 랙 (GB300 NVL72급, 액랭 개조)',1580,.15,(-3.6,0,0)),
('랙 압력용기와 차폐 (10 mm Al 등가)',560,.15,(-3.6,0,0)),
('전력변환, 분배 (150 kW급)',190,.20,(-1.3,0,0)),
('배터리 40 kWh',CAP/118,.10,(-1.3,0,0)),
('1차 구조 (FEA 모델 + 이음쇠 15%)',954*1.15,.15,(-3.9,0,0)),
('자세제어 (100 Nms 휠 4, 자기토커 등)',110,.10,(-5.8,0,0)),
('전기추진 (홀 4기 280 mN, PPU, 짐벌, 탱크)',190,.15,(-4.2,0,0)),
('화학추진 (재진입 110 N 4기, RCS 5 N 12기, 조압식)',125,.15,(-6.9,0,0)),
('레이저 통신 4기, RF, 비행컴퓨터',190,.15,(-6.6,0,0)),
('랙 발사 고정틀',150,.20,(-3.4,0,0)),
('분리 장치 (2,624 mm 볼트 연결면용, 저충격)',110,.20,(0.2,0,0)),
('배선, 단열재',230,.25,(-3.6,0,0)),
]
dry=sum(m*(1+c) for _,m,c,_ in M); cbe=sum(m for _,m,_,_ in M)
g0=9.80665
a=RE+ALT
def hoh(r1,r2): return abs(np.sqrt(MU/r1)-np.sqrt(MU/r2))   # 저추력 나선
dv=dict(궤도올림_350_600=hoh(RE+350e3,a),유지와_회피_5년=60.,하강_600_300=hoh(a,RE+300e3))
dvE=sum(dv.values()); Isp=EP_ISP; eff=out['EP_eff']
r1=RE+300e3; rp=RE+50e3; dvC=np.sqrt(MU/r1)*(1-np.sqrt(2*rp/(r1+rp))); IspC=225.
mC=dry*(np.exp(dvC*1.15/(IspC*g0))-1)+40.   # RCS와 저고도 자세유지 40 kg
mE=(dry+mC)*(np.exp(dvE*1.15/(Isp*g0*eff))-1)
wet=dry+mC+mE
F=EP_N*EP_F*eff
out['mass']=dict(cbe=cbe,dry=dry,prop_EP=mE,prop_chem=mC,launch=wet,rad_kgm2=rad_kgm2,rad_break=rm,dv=dv,dv_reentry=dvC,raise_days=wet*dv['궤도올림_350_600']/F/86400,F9_margin=1-wet/13800,launch_sys10=wet+.1*cbe,launch_sys20=wet+.2*cbe,W_per_kg_IT=P_TDP/wet,items=[(n,m,c) for n,m,c,_ in M])
# 4) 관성, 중력경사 안정
Ix=Iy=Iz=0; mt=sum(m*(1+c) for _,m,c,_ in M); xc=sum(m*(1+c)*p_[0] for _,m,c,p_ in M)/mt
for n,m,c,p_ in M:
    m*=1+c; dx=p_[0]-xc
    if '날개 4장' in n: ly=10.5; iy2=ly*ly/12; z=(np.linspace(WG_Z0,WG_Z0+WG_L,99)**2).mean(); s=(0,iy2,z)
    elif '방열' in n: s=(3.,(np.linspace(RD_Y0,RD_Y0+RD_L,99)**2).mean(),0)
    else: s=(1.0,.4,.4)
    X=s[0]+dx*dx; Ix+=m*(s[1]+s[2]); Iy+=m*(X+s[2]); Iz+=m*(X+s[1])
n=np.sqrt(MU/a**3)
Mall=sum(m*(1+c)*p_[0] for _,m,c,p_ in M)+mE*(-5.55)+mC*(-6.9)
out['attitude']=dict(xcg=xc,xcg_wet=Mall/(mt+mE+mC),H_LVLH_Nms=n*Ix,rcs_spinup_kg=n*Ix/1.2/(g0*220),Ix=Ix,Iy=Iy,Iz=Iz,stable=bool(Ix>Iy>Iz),gg_1deg_Nm=3*n*n*(Iy-Iz)*np.sin(np.radians(1)),srp_31deg_Nm=4.54e-6*1.3*A_ARR*np.sin(np.radians(31))*abs(xc)*0.5)
json.dump(out,open('sizing.json','w'),ensure_ascii=False,indent=1,default=float)
print(json.dumps(out,ensure_ascii=False,indent=1,default=float))
