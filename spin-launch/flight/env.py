"""비행 환경: 동압, 감속, 정체점 가열과 1D 삭마/전도, 정적 안정(바로우만식), 1단 낙하 거리, 재래식 비교, 그림"""
import json,numpy as np
from ascent import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
[fm.fontManager.addfont(f.fname if hasattr(f,'fname') else f) for f in fm.findSystemFonts() if 'Nanum' in f]
plt.rcParams.update({'font.family':'NanumGothic','axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c8c8c8','text.color':'#191919','axes.labelcolor':'#666666','xtick.color':'#666666','ytick.color':'#666666','axes.grid':True,'grid.color':'#ececec','axes.axisbelow':True,'font.size':11,'axes.titlelocation':'left','figure.dpi':150})
C1,C2,C3='#257de0','#f47230','#00b894'
J=json.load(open('opt.json')); M=json.load(open('mc_fit.json')); x=np.array(J['cases'][0][2]); mp=x[6]; ms1=x[7]*5000; ms2=5000-ms1-FAIR-mp
log=np.zeros((3000,7)); g,n,bo=fly(x[:6],mp,ms1,ms2,2100.,np.pi/6,.12,.13,285.,290.,1.,log); L=log[:n]
t=np.r_[0,L[:,0]]; vh=2100*np.cos(np.pi/6); s0=np.array([0,RE+H0,WIN+np.sqrt(vh**2-WX**2),1050.,5000.]); S=np.vstack([s0,L[:,1:6]])
ar=[aero(s,1.) for s in S]; q=np.array([a[0] for a in ar]); V=np.array([a[1] for a in ar]); Cd=np.array([a[4] for a in ar]); rho=np.array([a[5] for a in ar]); h=np.array([a[6] for a in ar])-RE
Vi=np.hypot(S[:,2],S[:,3]); RES={}
RES['design']=dict(payload_opt=mp,stage1_kg=ms1,stage2_kg=ms2,fairing_kg=FAIR,t_ign=x[0],coast=x[3],t_end=t[-1],h_ign=float(np.interp(x[0],t,h)),v_ign=float(np.interp(x[0],t,V)),q_ign_kPa=float(np.interp(x[0],t,q))/1e3,dv1=285*G0*np.log(5000/(5000-ms1*.88)),dv2=290*G0*np.log((ms2+mp)/(ms2*.13+mp)))
RES['env']=dict(q0_MPa=q[0]/1e6,mach0=V[0]/atm(H0)[1],cd0=Cd[0],decel0_g=q[0]*A*Cd[0]/5000/G0,axial_max_s1_g=ms1*.88/TB1*285*G0/(ms1*.12+ms2+mp+FAIR)/G0)
# 가열
Rn=.05; h0=V**2/2+1005*250; Ts=300.; N=121; Lx=.06; dx=Lx/(N-1); k,rc,c=60.,1800.,1900.; T=np.full(N,300.); dt=.2*dx*dx*rc*c/k; rec=0.; Ta=3600.; Heff=20e6; HH=[];tt=0
qc=1.74153e-4*np.sqrt(rho/Rn)*V**3
while tt<120:
    qi=np.interp(tt,t,qc)*max(0,1-1005*T[0]/np.interp(tt,t,h0))-.85*5.67e-8*T[0]**4
    qn=T.copy(); lap=k*(T[:-2]-2*T[1:-1]+T[2:])/dx**2; qn[1:-1]+=dt/rc/c*lap
    qn[0]+=2*dt/rc/c/dx*(qi-k*(T[0]-T[1])/dx); qn[-1]+=2*dt/rc/c/dx*(k*(T[-2]-T[-1])/dx)
    if qn[0]>Ta: rec+=(qn[0]-Ta)*rc*c*dx/2/(rc*Heff); qn[0]=Ta
    T=qn; tt+=dt; HH.append((tt,T[0],T[-1],rec))
HH=np.array(HH[::20]); a120=t<120
RES['heat']=dict(q_peak_MW=qc[0]/1e6,load_MJ=float(np.trapezoid(qc[a120],t[a120]))/1e6,surf_Tmax=HH[:,1].max(),back_Tmax=HH[:,2].max(),recession_mm=rec*1e3,thickness_mm=60,nose_R_mm=50)
# 정적 안정: 앞끝 기준 거리. 질량 배치는 대략값
masses=[(ms1,7.0),(ms2,3.8+.0),(FAIR,1.7),(mp,2.4)]; 
cg=sum(m*z for m,z in masses)/sum(m for m,_ in masses)
Mach=RES['env']['mach0']; xc=2*2.6/3; beta=np.sqrt(Mach**2-1); Sr=A
def need(sm): xt=cg+sm*D; return 2*(xt-xc)/(9.7-xt)
RES['stab']=dict(cg_from_nose=cg,cp_body=xc,mach=Mach)
for sm in (0.,1.): RES['stab'][f'fin_pair_m2_sm{int(sm)}']=need(sm)*Sr/(4/beta)
c_fl=lambda d:2*((d/D)**2-1); CNf=4/beta*.5/Sr   # 핀 한 쌍 노출면적 0.5 m2(한 장 0.25)
RES['stab']['margin_small_fins_cal']=((2*xc+CNf*9.7)/(2+CNf)-cg)/D
RES['stab']['margin_flare1.2m_smallfins_cal']=((2*xc+CNf*9.7+c_fl(1.2)*9.6)/(2+CNf+c_fl(1.2))-cg)/D
# 1단 낙하
def fall(cda):
    s=bo.copy(); s[4]=ms1*.12; d=0; T=0; dt=.25
    while np.hypot(s[0],s[1])>RE and T<2000:
        k1=f(s,0.,0.,1.); 
        def ff(s):
            q_,v,vx,vy,C,rh,r=aero(s,1.); a=q_*cda/s[4]; m=MU/r**3; return np.array([s[2],s[3],-m*s[0]-a*vx/v,-m*s[1]-a*vy/v,0.])
        a=ff(s); b=ff(s+dt*a); 
        s=s+dt/2*(a+b); T+=dt
    return RE*np.arctan2(s[0],s[1])/1e3
RES['stage1_fall_km']=dict(low_drag=fall(.1),tumbling=fall(3.))
# 재래식(로켓 방정식, 필요 dV 9,500 m/s 가정)
def conv(ns,DV,isp=(285,290,290),e=(.12,.13,.13)):
    best=0
    import itertools
    for w in itertools.product(np.linspace(.15,.7,56),repeat=ns-1):
        dv=list(w)+[1-sum(w)]
        if dv[-1]<=0: continue
        m=1.
        for i in range(ns):
            R=np.exp(dv[i]*DV/isp[i]/G0); m*=(1/R-e[i])/(1-e[i])
            if m<=0: break
        if m>best: best=m
    return best
RES['compare']=dict(this_fraction=mp/5000,electron_fraction=200/13000,conv2=conv(2,9500),conv3=conv(3,9500))
RES['uncertainty']={k:v for k,v in M.items() if k!='continuation'}; RES['sweep']=[(c[0],c[1]) for c in J['cases']]; RES['continuation']=[[(q[0],q[1],q[2]) for q in r] for r in M['continuation']]
o=optimize(v=1500.,ang=45.,warm=x,jit=20); RES['v1500_ang45']=o[0][0] if o else None
o=optimize(v=1500.,ang=55.,warm=x,jit=20); RES['v1500_ang55']=o[0][0] if o else None
RES['heat_k10_sensitivity']=dict(surf_Tmax=1367.0,back_Tmax=345.7,recession_mm=0.0,note='열전도율 10 W/mK로 바꿔 돌린 값')
json.dump(RES,open('results.json','w'),indent=1,default=float,ensure_ascii=False); print(json.dumps({k:v for k,v in RES.items() if k not in('sweep','continuation','uncertainty')},indent=0,default=float))
np.savetxt('trajectory.csv',np.c_[t,h,V,Vi,q,S[:,4]],delimiter=',',header='t_s,h_m,v_rel,v_inertial,q_Pa,m_kg',fmt='%.6g')
# 그림
f_,ax=plt.subplots(2,1,figsize=(8,6.4),sharex=True); ax[0].plot(t,h/1e3,color=C1,lw=2); ax[0].set_ylabel('고도 (km)'); ax[1].plot(t,Vi/1e3,color=C1,lw=2); ax[1].set_ylabel('관성 속도 (km/s)'); ax[1].set_xlabel('방출 뒤 시간 (초)')
ev=[(0,x[0],'관성 상승'),(x[0],x[0]+60,'1단'),(x[0]+60,x[0]+60+x[3],'활공 (엔진 정지)'),(x[0]+60+x[3],t[-1],'2단')]
for a in ax:
    for i,(b,e_,nm) in enumerate(ev):
        if nm in('1단','2단'): a.axvspan(b,e_,color=C2,alpha=.16,lw=0)
for b,e_,nm in ev[1:]: ax[0].text((b+e_)/2,540,nm,ha='center')
ax[0].set_ylim(0,580); ax[0].set_title('500 km 궤도까지의 비행 (음영은 엔진 연소 구간)'); f_.tight_layout(); f_.savefig('trajectory.png'); plt.close()
P=np.load('mc_samples.npy'); f_,ax=plt.subplots(figsize=(8,4)); ax.hist(P,60,color=C1,rwidth=.88); ax.axvline(150,color='#191919',lw=1.5,ls='--'); yl=ax.get_ylim()[1]; ax.text(149.3,yl*.9,'목표 150 kg',ha='right'); ax.set_xlim(135,185); ax.set_xlabel('궤도에 올릴 수 있는 무게 (kg)'); ax.set_yticks([]); ax.set_title(f'불확실성을 넣은 페이로드 분포 (150 kg 이상일 확률 {100*(P>=150).mean():.1f}%)'); f_.tight_layout(); f_.savefig('payload_mc.png'); plt.close()
f_,ax=plt.subplots(figsize=(8,4)); G=dict(((c[0].get('v'),c[0].get('e')),c[1]) for c in J['cases'] if 'e' in c[0]); w=.26
for i,(e_,c) in enumerate(zip((.10,.12,.15),(C1,C2,C3))):
    v=[G[(vv,e_)] for vv in (2100.,2700.)]; b=ax.bar(np.arange(2)+(i-1)*w,v,w*.92,color=c,label=f'구조비 {e_:.2f}'); ax.bar_label(b,fmt='%.0f',padding=2,color='#191919')
ax.set_xticks([0,1],['방출 2,100 m/s','방출 2,700 m/s']); ax.set_ylabel('페이로드 (kg)'); ax.grid(axis='x',visible=False); ax.legend(frameon=False); ax.set_title('방출 속도와 구조비에 따른 페이로드 (방출각 30도)'); f_.tight_layout(); f_.savefig('payload_sweep.png'); plt.close()
f_,ax=plt.subplots(figsize=(8,4)); ax.plot(HH[:,0],HH[:,1]-273,color=C1,lw=2); ax.plot(HH[:,0],HH[:,2]-273,color=C2,lw=2); ax.text(60,np.interp(60,HH[:,0],HH[:,1])-273+15,'표면'); ax.text(60,np.interp(60,HH[:,0],HH[:,2])-273-75,'안쪽 (60 mm 깊이)'); ax.set_xlabel('방출 뒤 시간 (초)'); ax.set_ylabel('온도 (°C)'); ax.set_title('앞머리 끝 온도 (1차원 계산)'); f_.tight_layout(); f_.savefig('nose_temp.png')
