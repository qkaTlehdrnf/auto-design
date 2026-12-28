"""철 레일 손실, 분기 구간 일부 고착, 비틀림+경사로 형상과 저크, 썰매 제동, 발사체 이탈, 출구 공기 하중, 코일 여유."""
from common import *
D=json.load(open('results.json'));out={}
m=sorted([(d['gap'],-d['F']) for d in D['iron_map'] if d['kind']=='gap' or(d['kind']=='th' and d['th']==.4)]);gx,gf=np.array(m).T;gf=gf*(M*V*V/R/8)/np.interp(.05,gx,gf)
Fg=lambda x:8*np.interp(x,np.r_[gx,2.],np.r_[gf,0])
# 레일 철손 (적층 0.1 / 0.35 mm, 펄스 전이 길이 0.3 m, 방향성 불리 계수 5)
al={}
for d in(1e-4,3.5e-4):
    T=.3/V;qe=2*d**2/12/5e-7*(2.0/T)**2*T*5;qh=300.;al[f'{d*1e3:.2f}mm']=dict(eddy_J_m3=qe,hyst_J_m3=qh,drag_kN=(qe+qh)*.4*1.6/1e3,power_MW=(qe+qh)*.4*1.6*V/1e6,ratio=(qe+qh)*.64/39.7e6)
out['rail_loss']=al;out['rail_mass_t']=.4*1.6*7650*2*np.pi*R/1e3
# 고착: 8 m 짜리 후퇴 레일 6개 중 k번째가 안 움직임
st=[]
for k in range(-1,6):
    s=0;x=vx=0.;mn=9;dt=2e-5
    while s<150:
        ss=s+np.arange(-3.5,4,1.);i=(ss//8).astype(int);dr=np.where((ss>=0)&(ss<48),np.where(i==k,0,.8),0)
        gp=np.where(ss<0,.05,.05+x+ss**2/2/R+dr);mn=min(mn,gp[ss>0].min() if (ss>0).any() else 9)
        vx+=-np.mean([Fg(q) for q in gp])/M*dt+(V*V/R*np.mean(ss<0))*dt;x+=vx*dt;s+=V*dt
    st.append(dict(stuck=k+1,drift_mm=x*1e3,angle_mrad=vx/V*1e3,min_gap_mm=mn*1e3))
out['stuck']=st;print(*st,sep='\n')
# 비틀림(힘 없는 직선 구간): 2 t m2 롤 관성(추정)
Lt=300.;Tt=Lt/V;out['twist']=dict(L=Lt,T_ms=Tt*1e3,peak_rate_dps=90*1.875/Tt,peak_acc_rad_s2=np.pi/2*5.77/Tt**2,torque_MNm=2000*np.pi/2*5.77/Tt**2/1e6)
# 경사로: 클로소이드 100 + 원호 + 클로소이드 100, 총 30도
Lc=100.;La=R*np.radians(30)-Lc;ds=.1;s=np.arange(0,2*Lc+La,ds);k=np.interp(s,[0,Lc,Lc+La,2*Lc+La],[0,1/R,1/R,0]);th=np.cumsum(k)*ds;X=np.cumsum(np.cos(th))*ds;Z=np.cumsum(np.sin(th))*ds
out['ramp']=dict(L=s[-1],arc=La,dx=X[-1],dz=Z[-1],end_deg=np.degrees(th[-1]),jerk_m_s3=V**3/R/Lc,rise_ms=Lc/V*1e3,speed_loss=G*Z[-1]/V)
# 제동: 500/900 g, 레일 없는 직관, 발사체는 9 m 전진해야 요람에서 빠짐(꼬리 -5 -> 요람 앞끝 +4)
br={}
for n in(500,900):
    a=n*G;t=np.sqrt(2*9/a);L=V*V/2/a;tt=L/V
    br[n]=dict(stop_m=L,force_MN=MS*a/1e6,shear_MPa=MS*a/(8*2*1.)/1e6,free_ms=t*1e3,free_m=V*t,transit_ms=tt*1e3,drop_mm=.5*G*np.cos(np.pi/6)*(tt-t)**2*1e3,Al_plate_dT=.5*MS*V*V/(L*2*1.*.03)/2.43e6)
out['brake']=br
L_tube=br[500]['stop_m']+30;zmuz=Z[-1]+L_tube*.5;out['site']=dict(tube_m=L_tube,rise_m=zmuz,branch_total_m=50+Lt+s[-1]+L_tube)
# 출구
rho=1.225*np.exp(-600/8500)*1.0;q=.5*rho*V**2;A0=np.pi*.16;out['exit']=dict(q_MPa=q/1e6,axial_kN=q*A0*.1,axial_g=q*A0*.1/MV/G,entry_ms=10/V*1e3)
out['exit']['axial_kN']=q*A0*.1/1e3
# 셔터: 구멍 1.6 m, 열림 to초, 통과 후 닫힘. 임계 유량 236 kg/s/m2, 관(지름 3 m) 분기부 차단밸브로 링과 분리
An=np.pi*.8**2;V_tube=np.pi*1.5**2*out['site']['branch_total_m'];sh=[]
for op in(.05,.2,1.):
    mass=230*An*(op/2+.05+op/2);p=mass*287*293/V_tube;sh.append(dict(open_s=op,air_kg=mass,front_m=min(1700*op/2,9e9),tube_Pa=p,ring_Pa_if_no_valve=mass*287*293/(D['spinup']['baseline']['gas_vol_m3']+V_tube),pump_min_100m3s=V_tube/100*np.log(p/10)/60))
out['shutter']=sh
# 코일 여유: REBCO Je 1000 A/mm2 @20 K 20 T 이상, 지수 0.6 (Molodyk 2021), 권선 중 테이프 비율 0.4 가정
Is=D['dynamics']['I_needed_MA']*1e6;Jp=Is/.09**2/1e6;Bp=8.2;cap=1000*(20/Bp)**.6*.4;lng=2*2*(8+.57)
out['coil']=dict(I_MA=Is/1e6,J_pack=Jp,B_peak=Bp,J_cap=cap,frac_Ic=Jp/cap,mass_t=lng*.0081*8500/1e3,E_MJ=4.4e6*8*(Is/1.8e6)**2/1e6,onboard_kW=4.4e6*8*(Is/1.8e6)**2/268/1e3,dump_J_per_kg=4.4e6*8*(Is/1.8e6)**2/(lng*.0081*8500))
out['loss_of_sled_TNT_t']=.5*M*V*V/4.184e9
save('ramp_exit',out);print(json.dumps({k:v for k,v in out.items() if k!='stuck'},indent=0,default=lambda x:round(float(x),4)))
fig,ax=plt.subplots(1,2,figsize=(12,3.6));xb=[0,50+Lt];
ax[0].plot([-300,350],[0,0],color=C[0],label='분기와 비틀림 (힘 없음)');ax[0].plot(350+X,Z,color=C[1],label='경사로 (450 g)');x1=350+X[-1]
ax[0].plot([x1,x1+L_tube*np.cos(np.pi/6)],[Z[-1],zmuz],color=C[2],label='직선 발사관 (썰매 제동)');ax[0].set_aspect('equal');ax[0].set(xlabel='수평 거리 (m)',ylabel='높이 (m)',title='분기 이후 경로',ylim=(-60,620));ax[0].legend(loc='upper left')
t=np.r_[0,50/V,(50+Lt)/V,(50+Lt)/V+s/V]*1e3;ax[1].plot(np.r_[-30,0,0+4,t[2:3],t[3:]],np.r_[450,450,0,0,k*V*V/G],color=C[0]);ax[1].set(xlabel='방출 뒤 시간 (ms)',ylabel='옆 가속 (g)',title='발사체가 느끼는 옆 가속');fig.tight_layout();fig.savefig('s4_ramp.png')
