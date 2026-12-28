"""철 레일안 동역학: 힘 지도, 3D 끝 효과, 간격 제어, 분기(레일 후퇴), 코일 하나 소실."""
from common import *
r=json.load(open('results.json'))['iron_map']
g=np.array([[d['gap'],-d['F']/1e6] for d in r if d['kind']=='gap' or(d['kind']=='th' and d['th']==.4)]);g=g[g[:,0].argsort()]
fI=[-d['F']/1e6 for d in r if d['kind']=='I']  # 1.3, 1.7 MA
sc=fI[1]/np.interp(.05,*g.T)
out={};need=M*V*V/R/1e6
sF=need/8/np.interp(.05,*g.T)          # 필요한 힘으로 정규화한 지도 [MN/m]
Fg=lambda x:8e6*sF*np.interp(x,np.r_[0,g[:,0],2.],np.r_[g[0,1]+(g[0,1]-g[1,1])/.015*.02,g[:,1],0])

# --- 분기: 레일 앞 Lm 구간을 안쪽으로 D 후퇴. 썰매는 접선 직진. 간격 = 0.05 + 후퇴 + s^2/2R - (썰매 안쪽 변위)
def switch(Dret,Lm=48.,dt=2e-5):
    s=0.;x=0.;vx=0.;pk=0;J=0
    while s<150:
        # 썰매 8 m를 8조각으로: 각 조각의 위치별 레일 간격
        ss=s+np.arange(-3.5,4,1.);gp=np.where(ss<0,.05,.05+x+ss**2/2/R+np.where((ss>=0)&(ss<Lm),Dret,0));F=np.mean([Fg(q) if q<2 else 0 for q in gp])
        a=-F/M+V*V/R*np.mean(ss<0);vx+=a*dt;x+=vx*dt;s+=V*dt   # 링 위 조각에만 원심 항
        if s>0 and gp[ss>0].min()<.005: return dict(Dret=Dret,hit_m=s)
    return dict(Dret=Dret,drift_mm=x*1e3,angle_mrad=vx/V*1e3)
out['switch']=[switch(D) for D in(0,.1,.2,.35,.5,.6,.8,1.)]
D=json.load(open('results.json'));D['dynamics']['switch']=out['switch'];json.dump(D,open('results.json','w'),indent=1,ensure_ascii=False,default=float);print(*out['switch'],sep='\n')