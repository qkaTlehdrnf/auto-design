"""(1) 가속: 전력 상한, 잔류 가스 항력, 교류/와전류 손실 여유분."""
from common import *
# 잔류 가스: 상온 공기. 터널 내경 3.5 m, 썰매+발사체 정면적 약 2.2 m2.
# 여러 바퀴 돌면 가스가 끌려 돌지만(감소 효과) 보수적으로 정지 가스로 본다. 2.1 km/s, 10 Pa는 평균자유행로 약 0.7 mm로 연속류.
AF=2.2; AT=np.pi*1.75**2; beta=AF/AT
rho=lambda p:p/(287*293.)
CD=1.2*(1+2*beta)                      # 뭉툭한 썰매, 폐색 보정(추정)
def run(P,p,Pmax_thrust=250e3,fed=1e-4,eta=.85):
    """P: 썰매에 전달되는 기계 출력 상한[W], fed: 자기 항력/지지력 비(추정, 궤도 케이블 이음 불균일+LSM)"""
    v=0.;t=0.;s=0.;E=0.;Eg=0.;Em=0.;dt=.05;log=[]
    while v<V and t<4000:
        F=min(Pmax_thrust,P/max(v,1)); Dg=.5*rho(p)*v*v*AF*CD; Dm=fed*M*v*v/R
        a=(F-Dg-Dm)/M
        if a<=1e-4: return None
        E+=F*v*dt;Eg+=Dg*v*dt;Em+=Dm*v*dt; v+=a*dt;s+=v*dt;t+=dt
        if len(log)==0 or t-log[-1][0]>.5: log.append((t,v,F*v,Dg,Dm))
    return dict(t=t,laps=s/(2*np.pi*R),E_mech_GJ=E/1e9,E_elec_GJ=E/eta/1e9,gas_GJ=Eg/1e9,mag_GJ=Em/1e9,gas_kN=Dg/1e3,mag_kN=Dm/1e3,log=np.array(log))
res={'blockage':beta,'CD':CD,'cases':[]}
for P in (50e6,80e6,120e6):
    for p in (1,10,30,100):
        for f in (1e-4,5e-4,1e-3):
            r=run(P,p,fed=f); d=dict(P_MW=P/1e6,p_Pa=p,mag_drag_ratio=f)
            d.update({k:x for k,x in r.items() if k!='log'} if r else {'fail':'목표 속도 도달 불가'})
            res['cases'].append(d)
b=run(80e6,10)
# 계통에서 20 MW로 천천히 저장, 80/0.85 MW로 방전
res['baseline']={**{k:x for k,x in b.items() if k!='log'},'P_mech_MW':80,'P_elec_MW':80/.85,'charge_time_min_20MW':b['E_elec_GJ']*1e9/.9/20e6/60,'gas_vol_m3':AT*2*np.pi*R,'gas_heat_MJ':b['gas_GJ']*1e3}
save('spinup',res)
for c in res['cases']:
    if c['p_Pa']==10: print({k:(round(x,3) if isinstance(x,float) else x) for k,x in c.items()})
print(res['baseline'])
l=b['log']; fig,ax=plt.subplots(1,3,figsize=(12,3.4))
ax[0].plot(l[:,0],l[:,1],color=C[0]);ax[0].set(xlabel='시간 (초)',ylabel='속도 (m/s)',title='가속 곡선 (80 MW, 10 Pa)')
ax[1].plot(l[:,0],M*l[:,1]**2/R/1e6,color=C[0]);ax[1].set(xlabel='시간 (초)',ylabel='필요한 구심력 (MN)',title='레일이 당겨야 할 힘')
for i,p in enumerate((10,30,100)):
    q=run(80e6,p); 
    if q: ax[2].plot(q['log'][:,0],q['log'][:,1],color=C[i],label=f'{p} Pa')
    else: ax[2].plot([],[],color=C[i],label=f'{p} Pa: 도달 못 함')
ax[2].set(xlabel='시간 (초)',ylabel='속도 (m/s)',title='터널 압력별 가속');ax[2].legend()
fig.tight_layout();fig.savefig('s1_spinup.png')
