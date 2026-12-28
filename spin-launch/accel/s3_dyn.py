"""철 레일안 동역학: 힘 지도, 3D 끝 효과, 간격 제어, 분기(레일 후퇴), 코일 하나 소실."""
from common import *
r=json.load(open('results.json'))['iron_map']
g=np.array([[d['gap'],-d['F']/1e6] for d in r if d['kind']=='gap' or(d['kind']=='th' and d['th']==.4)]);g=g[g[:,0].argsort()]
fI=[-d['F']/1e6 for d in r if d['kind']=='I']  # 1.3, 1.7 MA
sc=fI[1]/np.interp(.05,*g.T)
# --- 3D 끝 효과: 이상적 거울상(투자율 무한) 레이스트랙 쌍의 힘 / 2D 힘
def race(z0,z1,y0,y1,x,n=400):
    """모서리 둥근 사각 루프를 선분으로. 반환 점 (n,3), 전류 +y at z1"""
    rr=min(.15,(z1-z0)/2);c=[]
    for (yc,zc,a0) in((y1-rr,z1-rr,90),(y1-rr,z0+rr,0),(y0+rr,z0+rr,-90),(y0+rr,z1-rr,-180)):
        a=np.radians(np.linspace(a0,a0-90,16));c.append(np.c_[yc+rr*np.cos(a),zc+rr*np.sin(a)])
    c=np.vstack(c+[c[0][:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];q=np.linspace(0,s[-1],n+1)
    return np.c_[np.full(n+1,x),np.interp(q,s,c[:,0]),np.interp(q,s,c[:,1])]
def fil(sgnx,Lc,n):
    out=[]
    for z0,z1,s in((.075,.645,1),(-.645,-.075,-1)):
        for a in(-.022,.022):
            for b in(-.022,.022):
                p=race(z0+(0 if 1 else 0)+0*a,z1,-Lc/2,Lc/2,sgnx+b,n);out.append((p,s*IS/4))
    return out
def F3(Lc,n=1600):
    d=.05+.035+.045;S=fil(d,Lc,n)[::1];T=fil(-d,Lc,n);T=[(p,I) for p,I in T]
    f=0.
    for p,I in S:
        m=(p[1:]+p[:-1])/2;dl=np.diff(p,axis=0)
        for q,J in T:
            k=(q[1:]+q[:-1])/2;dk=np.diff(q,axis=0)
            for i in range(0,len(m),200):
                rv=m[i:i+200,None]-k[None];r3=((rv**2).sum(-1)+1e-5)**1.5;f+=MU0/4/np.pi*I*J*((-(dl[i:i+200]@dk.T)/r3)*rv[...,0]).sum()
    return f
a=F3(8.);b=F3(14.);per=(b-a)/6;end=a/(per*8);print('3D 8m',a/1e6,'2D/m',per/1e6,'끝 효과 계수',end)
F2=sc*np.interp(.05,*g.T);need=M*V*V/R/1e6
I_need=1.7e6*(1+(need/(F2*8*end)-1)/ (np.log(fI[1]/fI[0])/np.log(1.7/1.3)))
out={'end_factor':end,'F_total_1p7MA_MN':F2*8*end,'need_MN':need,'I_needed_MA':I_need/1e6}
sF=need/8/np.interp(.05,*g.T)          # 필요한 힘으로 정규화한 지도 [MN/m]
Fg=lambda x:8e6*sF*np.interp(x,np.r_[0,g[:,0],2.],np.r_[g[0,1]+(g[0,1]-g[1,1])/.015*.02,g[:,1],0])
kn=(Fg(.035)-Fg(.065))/.03;w=np.sqrt(kn/M);out.update(k_MN_m=kn/1e6,growth_ms=1e3/w)
# --- 간격 제어. x 바깥쪽 변위, 레일 요철 y. 8 m 평균으로 걸러진 요철
rng=np.random.default_rng(1);ds=.21;N=int(V*1.5/ds)   # 1.5 s, 0.1 ms
def track(rms,step):
    f=np.fft.rfftfreq(N,ds);S=np.where((f>1/200)&(f<1/2),1/np.maximum(f,1e-9)**1.0,0);y=np.fft.irfft(S*np.exp(2j*np.pi*rng.random(len(f))),N);y*=rms/y.std()
    y+=np.repeat(rng.normal(0,step,N//29+1),29)[:N]    # 6 m 패널 이음 단차
    k=int(8/ds);return np.convolve(np.r_[y[-k:],y],np.ones(k)/k,'full')[k:k+N]
def sim(delay=.5e-3,lag=.5e-3,umax=4e6,rms=1e-3,step=3e-4,loss=None,wc=1.6,dt=1e-5,T=1.4):
    y=track(rms,step);n=int(T/dt);nd=int(delay/dt);x=0.;vx=0.;u=0.;h=np.zeros(n);U=np.zeros(n);acc=np.zeros(n);xi=0.;pm=0.;dv=0.
    kp=kn*(1+wc**2)*1.0;kd=2*.8*wc*w*M;ref=0.
    for i in range(n):
        yy=np.interp(i*dt*V/ds,np.arange(N),y);gap=.05+x-yy;h[i]=gap;e0=h[max(i-nd,0)]-.05
        if i%10==0: dv=.7*dv+.3*(e0-pm)/(10*dt);pm=e0
        lo=1. if loss is None else 1-loss[0]*(1-np.exp(-max(i*dt-.3,0)/loss[1]))
        # 적분기는 정상 제어력을 0으로 만드는 간격을 찾는다(자연 평형점 추적)
        ref+= (u/kn)*dt*8.0
        c=np.clip(-(kp*(e0-ref)+kd*dv),-umax,umax);u+=(c-u)*dt/lag;U[i]=u
        F=M*V*V/R-lo*Fg(max(gap,0))+u;acc[i]=(F)/M;vx+=F/M*dt;x+=vx*dt
        if gap<.005 or gap>.15: return dict(ok=False,t_fail=i*dt),h[:i],U[:i]
    q=slice(int(.1/dt),None);return dict(ok=True,gap_min_mm=h[q].min()*1e3,gap_max_mm=h[q].max()*1e3,u_peak_MN=abs(U[q]).max()/1e6,u_rms_MN=U[q].std()/1e6,acc_rms_g=acc[q].std()/G),h,U
ctl=[]
for d in(.2e-3,.5e-3,1e-3,2e-3):
    for rm in(.5e-3,1e-3,2e-3):
        o,h,U=sim(delay=d,rms=rm);ctl.append(dict(delay_ms=d*1e3,rms_mm=rm*1e3,**o));print(ctl[-1],flush=True)
        if d==.5e-3 and rm==1e-3: ref=h
out['control']=ctl
q1,hq1,uq1=sim(loss=(1/8,.3));q2,hq2,uq2=sim(loss=(.5,.3));q3,hq3,uq3=sim(loss=(1/4,.3))
out['quench']={'1of8':q1,'2of8':q3,'half':q2};print(out['quench'])
# --- 분기: 레일 앞 Lm 구간을 안쪽으로 D 후퇴. 썰매는 접선 직진. 간격 = 0.05 + 후퇴 + s^2/2R - (썰매 안쪽 변위)
def switch(Dret,Lm=48.,dt=2e-5):
    s=0.;x=0.;vx=0.;pk=0;J=0
    while s<150:
        # 썰매 8 m를 8조각으로: 각 조각의 위치별 레일 간격
        ss=s+np.arange(-3.5,4,1.);gp=np.where(ss<0,.05,.05+x+ss**2/2/R+np.where((ss>=0)&(ss<Lm),Dret,0));F=np.mean([Fg(q) if q<2 else 0 for q in gp])
        a=-F/M+V*V/R*np.mean(ss<0);vx+=a*dt;x+=vx*dt;s+=V*dt   # 링 위 조각에만 원심 항
        if s>0 and gp[ss>0].min()<.005: return dict(Dret=Dret,hit_m=s)
    return dict(Dret=Dret,drift_mm=x*1e3,angle_mrad=vx/V*1e3)
out['switch']=[switch(D) for D in(0,.1,.2,.35,.5,.6,.8,1.)];print(*out['switch'],sep='\n')
out['switch_mech']=dict(mass_t=48*.4*1.6*7.65,acc_for_0p6m_2p6s=4*.6/2.6**2,drive_MN=48*.4*1.6*7650*1.5*4*.6/2.6**2/1e6,peak_power_MW=48*.4*1.6*7650*1.5*4*.6/2.6**2*(2*.6/2.6)/1e6)
out['baseline_switch']=dict(L_uH_m=MU0/np.pi*np.log(.76/.05)*1e6);W1=MU0/np.pi*np.log(.76/.05)*IS**2/2*2;out['baseline_switch'].update(MJ_per_m=W1/1e6,MJ_100m=W1/1e4,MW_2p9s=W1/1e4/2.9)
save('dynamics',out);print({k:v for k,v in out.items() if k not in('control','switch','quench')})
fig,ax=plt.subplots(1,3,figsize=(12.5,3.5));xx=np.linspace(.01,1,300)
ax[0].plot(xx*1e3,[Fg(q)/1e6 for q in xx],color=C[0]);ax[0].axhline(need,color=INK2,lw=1);ax[0].text(300,need+1,'원심력 39.7 MN',color=INK2);ax[0].set(xlabel='레일 간격 (mm)',ylabel='인력 (MN)',title='간격과 인력 (2D FEM)',ylim=(0,55))
t=np.arange(len(ref))*1e-5;ax[1].plot(t*1e3,ref*1e3,color=C[0],lw=1);ax[1].set(xlabel='시간 (ms)',ylabel='간격 (mm)',ylim=(0,100),title='정상 제어 (지연 0.5 ms, 요철 1 mm)')
for i,(h,l) in enumerate(((hq1,'8개 중 1개 소실'),(hq3,'8개 중 2개'),(hq2,'절반'))): ax[2].plot(np.arange(len(h))*1e-2,h*1e3,color=C[i],lw=1.5,label=l)
ax[2].axvline(300,color=INK2,lw=.8);ax[2].set(xlabel='시간 (ms), 300에서 소실 시작',ylabel='간격 (mm)',ylim=(0,150),title='썰매 코일 소실(quench)');ax[2].legend();fig.tight_layout();fig.savefig('s3_dyn.png')
