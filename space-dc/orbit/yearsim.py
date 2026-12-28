"""1년 궤도-전력-열-연산 결합 시뮬레이션 (dt 20 s). 출력: 날개 길이/식 중 운용 비교, 시계열"""
import sys,json,numpy as np
sys.path.insert(0,'../calc'); sys.path.insert(0,'../thermal'); import params as P
from numba import njit
from panel import env,sunmap,th,ph
a=P.RE+P.ALT; AH=P.A_RAD*(1-P.COLD); n=np.sqrt(P.MU/a**3); Om=2*np.pi/(365.2422*86400)
inc=np.arccos(-Om/(1.5*P.J2*(P.RE/a)**2*n)); T=2*np.pi/n
E0=env(317.)[:,int(round(P.COLD*env(317.).shape[1])):].mean(); arr_ir=P.EPS_R*P.EPS_B*P.SB*317**4*2*float(__import__("panel").F[1,...,0].mean())
ST=np.array([[sunmap(t,p).mean() if t>0 else 0 for p in ph] for t in th])  # 흡수 직사광 (면적당)
@njit
def sim(days,dt,Aarr,deg,cap,Phib,ST,qE_amb,inc,a,n,Om,pars):
    MU,RE,S0,SB,ETA,PACK,TC,ALF,EF,FM,EC,PT,PB,PP,AR,EPSR,ETAF,RHP=pars
    N=int(days*86400/dt); out=np.zeros((N//3,9)); E=cap; Tr=311.; C=AR*6.5*950.+2e5; Pit=PT; Tarr=317.; mdcp=2*1.45*4950.
    ecl0=np.radians(23.44); s=0; dis=0.
    for k in range(N):
        t=k*dt; M=2*np.pi*(t/86400-2)/365.2422           # 1월 1일 시작
        L=np.radians(280.46)+2*np.pi*(t/86400)/365.2422; lam=L+np.radians(1.915)*np.sin(M)+np.radians(.02)*np.sin(2*M)
        S=S0*(1+.0334*np.cos(M))
        sx,sy,sz=np.cos(lam),np.sin(lam)*np.cos(ecl0),np.sin(lam)*np.sin(ecl0)
        O=L-np.pi/2                                      # 승교점 지방시 06시 (식 계절이 12월)
        u=n*t
        # 궤도 기준축
        rx=np.cos(O)*np.cos(u)-np.sin(O)*np.sin(u)*np.cos(inc); ry=np.sin(O)*np.cos(u)+np.cos(O)*np.sin(u)*np.cos(inc); rz=np.sin(u)*np.sin(inc)
        hx,hy,hz=np.sin(O)*np.sin(inc),-np.cos(O)*np.sin(inc),np.cos(inc)
        ch=hx*sx+hy*sy+hz*sz; cr=rx*sx+ry*sy+rz*sz
        sg=1. if ch>0 else -1.; ci=abs(ch); 
        ecl=cr<0 and np.sqrt(max(0,1-cr*cr))*a<RE
        th=np.arccos(min(1,ci)); phn=0.
        # 몸체: Z=-r, 방열판 법선 Z. 직사광 z성분 = -cr
        vv=np.sqrt(max(1e-12,1-ci*ci)); sp=-cr/vv; sp=max(-1,min(1,sp)); phn=np.arcsin(sp)%(2*np.pi)
        lit=0. if ecl else 1.
        q=ALF*S*ci*lit+2*.28*237*.85
        eta=ETA*(1+TC*(Tarr-301.15))*deg; Pa=Aarr*PACK*eta*S*ci*FM*lit
        q-=eta*PACK*S*ci*lit
        for _ in range(4): Tarr+=(dt/4)*(q-1.7*SB*Tarr**4)/3000.
        # 연산 전력 결정
        Qh=Pit*(1/EC-.10)+PP+PB; Tsup=Tr+Qh*RHP/AR-Qh/(2*mdcp)-273.15
        ua=n*(t+150.); cra=(np.cos(O)*np.cos(ua)-np.sin(O)*np.sin(ua)*np.cos(inc))*sx+(np.sin(O)*np.cos(ua)+np.cos(O)*np.sin(ua)*np.cos(inc))*sy+np.sin(ua)*np.sin(inc)*sz
        pre=cra<0 and np.sqrt(max(0,1-cra*cra))*a<RE      # 식 150초 전부터 부하를 내림
        if ecl or pre: want=Phib
        else:
            chg=min(12e3,max(0,(cap-E)*3600/1800)) 
            want=min(PT,(Pa-chg)*EC-PB-PP)
            want=min(want,Pit+ (42.0-Tsup)*2500.+200.)      # 열 제한
            want=max(want,Phib)
        Pit+=(want-Pit)*min(1,dt/30.)
        load=(Pit+PB+PP)/EC
        E=max(0.,min(cap,E+(Pa-load)*dt/3600*(1 if Pa<load else .95)))
        i0=th/np.radians(2.5); ia=min(int(i0),ST.shape[0]-1); ib=int(phn/np.radians(10))%36
        env=qE_amb[0]+qE_amb[1]*(Tarr/317.)**4+ST[ia,ib]*lit
        Q=Pit*(1/EC-.10)+PP+PB   # 공기 열 10%는 저온 구역이 맡음
        Tr+=dt*(Q-AR*ETAF*(2*EPSR*SB*Tr**4-env))/C
        if k%3==0 and s<N//3:
            out[s]=(t,ci,lit,Pa,Pit,E,Tr,Tsup,Tarr); s+=1; dis=max(dis,load-Pa)
    out[-1,8]=out[-2,8]; return out
def run(L=P.WG_L,deg=1.,cap=P.CAP,hib=P.P_HIB,days=365):
    pars=(P.MU,P.RE,P.S0,P.SB,P.ETA_CELL,P.PACK,P.TC,P.ALPHA_CELL,P.EPS_F,P.F_MISC,P.ETA_CONV,P.P_TDP,P.P_BUS,P.P_PUMP,AH,P.EPS_R,.9255,P.R_HP)
    return sim(days,20.,4*P.WG_W*L,deg,cap,hib,ST,np.array([E0-arr_ir,arr_ir]),inc,a,n,Om,pars)
def summ(o,cap):
    lit=o[:,2]>0; e=~lit; d=(o[:,0]//86400).astype(int); ed=np.unique(d[e])
    runs=np.diff(np.flatnonzero(np.diff(np.r_[0,e.astype(int),0]))) [::2] if e.any() else np.array([0])
    return dict(IT_mean_kW=o[:,4].mean()/1e3,IT_frac=o[:,4].mean()/P.P_TDP,IT_min_sunlit_kW=np.percentile(o[lit,4],1)/1e3,ecl_days=len(ed),ecl_max_min=runs.max(),ecl_h_yr=e.mean()*8766,DoD=1-o[:,5].min()/cap,Tsup_max=o[:,7].max(),Tr_min=o[:,6].min()-273.15,Tarr_min=o[:,8].min()-273.15,Tarr_max=o[:,8].max()-273.15,offsun_max=np.degrees(np.arccos(o[:,1].min())),P_arr_max=o[:,3].max()/1e3)
if __name__=='__main__':
    print('경사각',np.degrees(inc),'주기 분',T/60); R={}
    for L in (20,22,24,26,28):
        for deg in (1.,.88):
            r=summ(run(L,deg),P.CAP); R[f'L{L}_deg{deg}']=r; print(L,deg,{k:round(float(v),2) for k,v in r.items()})
    json.dump(R,open('yearsim.json','w'),indent=1,default=float)
