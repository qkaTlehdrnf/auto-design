"""비상 받침(미끄럼) 열, 비접촉 받침 비교, 링 안 비상 제동, 빈 썰매 제동 구간. 개념 수준."""
import numpy as np,json,sys
sys.path.insert(0,'.')
from coil_loss import X,Y,PE
R=1000.;V=2100.;M=9800.;MS=4630.;G=9.80665;MU0=4e-7*np.pi;FC=M*V*V/R;o={}
ph=lambda g:np.interp(g,X,Y)
# --- 1 받침 레일: 마찰 0.02 (Montgomery 자료를 정리한 AFIT 논문의 고 Pv 점근값, 시험은 550 m/s까지라 외삽)
mu=.02;W=.3;Ls=8.;e=np.sqrt(40*7850*650);td=Ls/V
dT=lambda N:2*(.9*mu*N*V/(W*Ls))*np.sqrt(td/np.pi)/e       # 레일 표면, 마찰열 90%가 레일로 간다고 가정(고정된 쪽)
o['slipper']=dict(area_m2=W*Ls,dT_full_load=dT(FC),heat_GW=mu*FC*V/1e9,decel_g=mu*FC/M/G,half_speed_km=R*np.log(2)/mu/1e3,half_speed_laps=R*np.log(2)/mu/6283.,half_speed_s=R/mu/V,load_for_900K_MN=900/dT(1e6),wear_mm_to_half=.1*.75*.5*M*V*V/1.2e6/7850/(W*Ls)*1e3)
# 바깥 받침에 닿았을 때 하중(정상 간격 65, 받침까지 25 -> 간격 90)
o['touch_load_MN']={f'{n}_of_{N}':float((FC-FC*(1-n/N)**PE*ph(.09)/ph(.065))/1e6) for N in (8,12,16) for n in (0,1,2,3,4)}
o['touch_load_MN']['all']=FC/1e6
# --- 2 비접촉 받침
A=8*1.0;Bneed=np.sqrt(2*MU0*FC/A);o['noncontact']=dict(face_m2=A,B_needed_T=Bneed,halbach_1T_MN=1**2/(2*MU0)*A/1e6*.8,pm_mass_kg=8*1*.08*7500)
rho=2.8e-8;lam=2.;k=2*np.pi/lam;f=V/lam;d=np.sqrt(rho/(np.pi*f*MU0));LD=V*MU0*d/2/rho;o['noncontact'].update(skin_mm=d*1e3,lift_drag=LD,drag_kN=FC/LD/1e3,power_MW=FC/LD*V/1e6)
# --- 3 링 안 비상 제동
def brake(P,Fcap,strips=0.,lsm=True,rail=54e3,amax=3*G,dt=.05,track=False):
    v=V;s=t=0.;E=dict(lsm=0.,rail=0.,strip=0.);h=[];vc=2*1.7e-6/(MU0*.003);mx=0
    while v>30 and t<3000:
        fr=rail*(v/V)**1.5;fs=strips*(v/V)**3.5*2/(v/vc+vc/v)
        fl=min(P/v,Fcap,max(amax*M-fr-fs,0)) if lsm else 0.
        a=(fr+fs+fl)/M;mx=max(mx,a);E['lsm']+=fl*v*dt;E['rail']+=fr*v*dt;E['strip']+=fs*v*dt;v-=a*dt;s+=v*dt;t+=dt;h.append((t,v,a/G))
    return dict(t_s=t,laps=s/6283.2,v_end=v,a_max_g=mx/G,**{'E_'+k_+'_GJ':x/1e9 for k_,x in E.items()}),np.array(h)
B={}
cs={'선형 모터 역추진 150 MW':(150e6,240e3,0,True),'모터 절반(75 MW)':(75e6,120e3,0,True),'모터 + 저항 띠':(150e6,240e3,143e3,True),'정전, 저항 띠만':(0,0,143e3,False),'정전, 띠 없음':(0,0,0,False)}
H={}
for n,(P,F,st,l) in cs.items():
    B[n],H[n]=brake(P,F,st,l)
o['ring_brake']=B
m=2*.3*.003*4430;o['strip']=dict(kg_per_m=m,dT_K=max(B[n]['E_strip_GJ'] for n in B)*1e9/6283.2/m/560,total_t=m*6283/1e3)
o['ring_dump_heat']=dict(steel_t_for_200K=21.6e9/(500*200)/1e3,water_t_for_50K=21.6e9/(4186*50)/1e3)
# --- 4 빈 썰매 제동
def arr(a,L): return dict(stop_m=V*V/2/(a*G),v_at_end=float(np.sqrt(max(V*V-2*a*G*L,0))),force_MN=MS*a*G/1e6)
o['arrestor']={'500g_450m':arr(500,450),'절반고장_250g_450m':arr(250,450),'1000m 분리 제동로_500g':arr(500,1000),'1000m 분리 제동로_절반고장':arr(250,1000)}
dv=lambda a,L=8.:dict(t_ms=np.sqrt(2*L/(a*G))*1e3,s_m=V*np.sqrt(2*L/(a*G)))
o['clear']={'500g':dv(500),'250g':dv(250)};s=np.array([50,100,150,200.]);o['spur_offset_m']={int(q):q*q/2/R for q in s}
o['tangent_wall']=dict(dist_m=.846,v_perp=np.sqrt(2*V*V/R*.846),E_perp_MJ=.5*M*2*V*V/R*.846/1e6)
json.dump(o,open('brake.json','w'),indent=1,ensure_ascii=False,default=float);print(json.dumps(o,indent=1,ensure_ascii=False,default=float))
import pickle;pickle.dump(H,open('/tmp/brakeH.pkl','wb'))
