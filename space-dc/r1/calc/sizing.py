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
for n,c,d in [('BOL 수직',1,1),('5년 수직',1,DEG5),('5년 31도',np.cos(np.radians(31)),DEG5)]:
    P,T=array(c,d); it=P*ETA_CONV-P_BUS-P_PUMP
    out[n]=dict(P_arr_kW=P/1e3,T_C=T-273.15,P_IT_kW=it/1e3)
# 2) 방열판 핀 효율, 튜브
def fin(p,t2=0.0006,k=150.,T=318.):
    m=np.sqrt(2*4*EPS_R*SB*T**3/(k*t2)); x=m*(p-0.008)/2; return np.tanh(x)/x
out['fin_eta']={f'{int(p*1000)}mm':fin(p) for p in (.06,.09,.12,.18)}
p=.09; mdot=1.45; cp=4950.; rho=560.; mu=1.0e-4; kf=.42; D=.004
ntube=int(RD_L/p); v=mdot/ntube/(rho*np.pi*D*D/4); Re=rho*v*D/mu; Pr=mu*cp/kf
Nu=.023*Re**.8*Pr**.4; h=Nu*kf/D; f=.316*Re**-.25; dp=f*(6/D)*rho*v*v/2
q=750*p*1.0; dTfilm=q/(h*np.pi*D)
Dm=.045; vm=mdot/(rho*np.pi*Dm**2/4); dpm=.018*(2*RD_L/Dm)*rho*vm*vm/2
Pp=2*(dp+dpm+60e3)*mdot/rho/.35
out['loop']=dict(v=v,Re=Re,h=h,dp_tube_kPa=dp/1e3,dp_manifold_kPa=dpm/1e3,dT_film=dTfilm,dT_loop=(P_TDP/ETA_CONV)/(2*mdot*cp),pump_W_both=Pp,n_tube_per_wing=ntube)
# 3) 질량표 (현재 최선 추정, 여유)
W28=S0*ETA_CELL*PACK*A_ARR
rad_area=A_RAD
rm=dict(facesheet=2*.0003*2700,tube=(np.pi*(.0028**2-.002**2)*2700+.10)/p, core_adh=1.0,coating=.45,bumper_strip=.35,ammonia=.12)
rad_kgm2=sum(rm.values())
M=[ # 이름, kg, 여유, 질량중심 x,y,z (전개)
('태양전지 날개 4장 (85 W/kg)',W28/85,.20,(0,0,0)),
('날개 회전 힌지와 고정구',160,.20,(-1.0,0,0)),
('방열 패널 2날개',rad_kgm2*rad_area,.25,(-4,0,0)),
('방열판 전개기구와 매니폴드',4*RD_L*2.2*1.3+90,.25,(-4,0,0)),
('펌프, 열교환기, 배관, 냉각수',210,.20,(-5.0,0,0)),
('연산 랙 (GB300 NVL72급, 액랭 개조)',1300,.15,(-3.6,0,0)),
('랙 압력용기와 차폐 (10 mm Al 등가)',560,.15,(-3.6,0,0)),
('전력변환, 분배 (150 kW급)',190,.20,(-1.3,0,0)),
('배터리 25 kWh',25000/118,.10,(-1.3,0,0)),
('1차 구조',0.12*7000,.15,(-3.9,0,0)),
('자세제어 (100 Nms 휠 4, 자기토커 등)',110,.10,(-5.8,0,0)),
('전기추진 (홀 6기, PPU, 탱크)',150,.15,(-4.2,0,0)),
('재진입용 화학추진 (건조)',70,.15,(-6.9,0,0)),
('레이저 통신 4기, RF, 비행컴퓨터',190,.15,(-6.6,0,0)),
('배선, 단열재',230,.25,(-3.6,0,0)),
]
dry=sum(m*(1+c) for _,m,c,_ in M); cbe=sum(m for _,m,_,_ in M)
g0=9.80665
a=RE+ALT
def hoh(r1,r2): return abs(np.sqrt(MU/r1)-np.sqrt(MU/r2))   # 저추력 나선
dv=dict(궤도올림_350_600=hoh(RE+350e3,a),유지와_회피_5년=60.,하강_600_300=hoh(a,RE+300e3))
dvE=sum(dv.values()); Isp=2000.; eff=np.cos(np.pi/4)
r1=RE+300e3; rp=RE+50e3; dvC=np.sqrt(MU/r1)*(1-np.sqrt(2*rp/(r1+rp))); IspC=225.
mC=dry*(np.exp(dvC*1.15/(IspC*g0))-1)
mE=(dry+mC)*(np.exp(dvE*1.15/(Isp*g0*eff))-1)
wet=dry+mC+mE
F=4*.17*eff
out['mass']=dict(cbe=cbe,dry=dry,prop_EP=mE,prop_chem=mC,launch=wet,rad_kgm2=rad_kgm2,rad_break=rm,dv=dv,dv_reentry=dvC,raise_days=wet*dv['궤도올림_350_600']/F/86400,F9_margin=1-wet/13800,W_per_kg_IT=P_TDP/wet,items=[(n,m,c) for n,m,c,_ in M])
# 4) 관성, 중력경사 안정
Ix=Iy=Iz=0; mt=sum(m*(1+c) for _,m,c,_ in M); xc=sum(m*(1+c)*p_[0] for _,m,c,p_ in M)/mt
for n,m,c,p_ in M:
    m*=1+c; dx=p_[0]-xc
    if '날개 4장' in n: lx,ly,lz=0,10.5,2*WG_L+2*WG_Z0; iy2=ly*ly/12; z=(np.linspace(WG_Z0,WG_Z0+WG_L,99)**2).mean(); s=(0,iy2,z)
    elif '방열' in n: s=(3.,(np.linspace(RD_Y0,RD_Y0+RD_L,99)**2).mean(),0)
    else: s=(1.0,.4,.4)
    X=s[0]+dx*dx; Ix+=m*(s[1]+s[2]); Iy+=m*(X+s[2]); Iz+=m*(X+s[1])
n=np.sqrt(MU/a**3)
out['attitude']=dict(xcg=xc,Ix=Ix,Iy=Iy,Iz=Iz,stable=bool(Ix>Iy>Iz),gg_1deg_Nm=3*n*n*(Iy-Iz)*np.sin(np.radians(1)),srp_31deg_Nm=4.54e-6*1.3*A_ARR*np.sin(np.radians(31))*abs(xc)*0.5)
json.dump(out,open('sizing.json','w'),ensure_ascii=False,indent=1,default=float)
print(json.dumps(out,ensure_ascii=False,indent=1,default=float))
