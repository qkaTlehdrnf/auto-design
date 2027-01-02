# 27인치 세탁기 (W27) 빨래 양 재기: 일정 토크 둘, 두 속도 사이 시간 (법률 2-1절). 손셈 + 회전 1자유도 모의, 측정 없음
# 수조가 스프링에서 움직이는 것, 벨트 늘어남, 재는 도중 빨래가 눌려 자리를 옮기는 것은 안 넣음
import numpy as np
R=.287; J0=.73          # washer27/load_sense_inputs.md
rp=2*np.pi/60; rng=np.random.default_rng(1)
def Jl(m,Mf): return .5*m*R*R*(2-min(m/Mf,1))   # 벽부터 고르게 쌓인 고리. Mf = 드럼이 꽉 차는 무게 (벌크 밀도)
def up(J,T,f0,me,w1,w2,ph,dt=2e-4):   # w1 보다 8 rpm 아래에서 토크 T 를 걸고 w1 -> w2 에 걸린 시간. (한 바퀴 평균 속도로 재는 것은 한 바퀴 안에 w1 을 넘어 못 씀 → 버림)
    w=w1-8*rp; th=ph; t=0; t1=None
    while t<30:
        f=f0*(1+.25*(w-w1)/(w2-w1)); w+=dt*(T-f-me*9.81*R*np.sin(th))/J; th+=w*dt; t+=dt
        if t1 is None and w>=w1: t1=t
        if w>=w2: return t-t1
def est(J,Ta,Tb,f,me,w1,w2,df=0.,ks=1.,res=0.,n=1):
    p=rng.uniform(0,6.28); a=[up(J,Ta*ks,f,me,w1,w2,p+2*np.pi*k/n) for k in range(n)]; p=rng.uniform(0,6.28); b=[up(J,Tb*ks,f+df,me,w1,w2,p+2*np.pi*k/n) for k in range(n)]   # 시작 각도를 n 등분
    if None in a+b: return None
    a,b=np.mean(a),np.mean(b); return (Tb-Ta)/((w2-w1)*(1/b-1/a)),a,b
if __name__=='__main__':
    F0=3.0                                # 실·벨트 마찰 (가정, 24인치 2.0 에서 늘림)
    w1,w2=85*rp,110*rp   # 85 면 벽에서 2.3 g
    print('관성 더함 (부푼 20 / 흔한 29 / 촘촘한 41)',[(m,[round(Jl(m,x),2) for x in (20,29,41)]) for m in (2,5,10,15,20,25)])
    for Ta,Tb in ((8,16),(10,20),(12,24)):
        for n in (1,3,4):
            e=[];tt=[]
            for m in (0,3,10,25):
                for me in (0,.3,.8):
                    for _ in range(5):
                        J=J0+Jl(m,29); q=est(J,Ta,Tb,F0,me,w1,w2,n=n)
                        if q is None: e.append(np.nan); continue
                        e.append(q[0]/J-1); tt.append(q[1:])
            e=np.array(e); tt=np.array(tt); print('85-110 토크',Ta,Tb,'되풀이',n,'가장 큼 %.1f %% rms %.1f %%'%(np.nanmax(abs(e))*100,np.sqrt(np.nanmean(e**2))*100),'못잼',int(np.isnan(e).sum()),'시간 %.2f~%.2f, %.2f~%.2f 초'%(tt[:,0].min(),tt[:,0].max(),tt[:,1].min(),tt[:,1].max()))
    Ta,Tb,n=10,20,3; g=np.linspace(0,28.9,1500); gj=np.array([J0+Jl(x,29) for x in g])
    def many(m,**k):
        Mf=k.pop('Mf',29); r=[float(np.interp(est(J0+Jl(m,Mf),Ta,Tb,F0,me,w1,w2,n=n,**k)[0],gj,g)) for me in (.3,.8) for _ in range(4)]; return '%.1f~%.1f'%(min(r),max(r))
    for m in (2.5,5,8,12,16,20,25):
        print(m,'| 편심만',many(m),'| 토크 -5 %',many(m,ks=.95),'| +5 %',many(m,ks=1.05),'| 마찰 +0.5',many(m,df=.5),'| -0.5',many(m,df=-.5),'| 부푼',many(m,Mf=20),'| 촘촘한',many(m,Mf=41))
