# 세탁기 빨래 양 재기: 일정 토크 둘, 두 속도 사이 시간 (법률 2-1절). 손셈 + 회전 1자유도 모의, 측정 없음
# 수조가 스프링에서 움직이는 것, 벨트 늘어남, 재는 도중 빨래가 눌려 자리를 옮기는 것은 안 넣음
import numpy as np
R=.247; J0=.300+1.5e-4*10.5**2          # 드럼 묶음 (CAD 무게 x 반지름², 어림) + 모터 회전자 (1.5e-4 가정)
rp=2*np.pi/60; rng=np.random.default_rng(1)
def Jl(m,Mf): return .5*m*R*R*(2-min(m/Mf,1))   # 벽부터 고르게 쌓인 고리. Mf = 드럼이 꽉 차는 무게 (벌크 밀도)
def up(J,T,f0,me,w1,w2,ph,dt=2e-4):   # w1 보다 10 rpm 아래에서 토크 T 를 걸고 w1 -> w2 에 걸린 시간. (한 바퀴 평균 속도로 재는 것은 한 바퀴 안에 w1 을 넘어 못 씀 → 버림)
    w=w1-10*rp; th=ph; t=0; t1=None
    while t<30:
        f=f0*(1+.25*(w-w1)/(w2-w1)); w+=dt*(T-f-me*9.81*R*np.sin(th))/J; th+=w*dt; t+=dt
        if t1 is None and w>=w1: t1=t
        if w>=w2: return t-t1
def est(J,Ta,Tb,f,me,w1,w2,df=0.,ks=1.,res=0.,n=1):
    p=rng.uniform(0,6.28); a=[up(J,Ta*ks,f,me,w1,w2,p+2*np.pi*k/n) for k in range(n)]; p=rng.uniform(0,6.28); b=[up(J,Tb*ks,f+df,me,w1,w2,p+2*np.pi*k/n) for k in range(n)]   # 시작 각도를 n 등분
    if None in a+b: return None
    a,b=np.mean(a),np.mean(b); return (Tb-Ta)/((w2-w1)*(1/b-1/a)),a,b
if __name__=='__main__':
    print('J0',round(J0,3)); w1,w2=95*rp,135*rp
    for m in (0,2,4,6,8,10): print(m,'kg  J 빨래  흔한 것(Mf 14)',round(Jl(m,14),3),' 부푼 것(10)',round(Jl(m,10),3),' 촘촘한 것(20)',round(Jl(m,20),3))
    print('편심 흔들림만 (토크 값과 마찰은 정확하다고 봄): J 오차')
    for w1r,w2r in ((95,135),):
      for Ta,Tb in ((3.5,6),(4,8),(5,10)):
        for n in (1,2,3):
            e=[];tt=[]
            for m in (0,2,6,10):
                for me in (0,.2,.4,.6):
                    for _ in range(6):
                        J=J0+Jl(m,14); q=est(J,Ta,Tb,2.0,me,w1r*rp,w2r*rp,n=n)
                        if q is None: e.append(np.nan); continue
                        e.append(q[0]/J-1); tt.append(q[1:])
            e=np.array(e); tt=np.array(tt); print(w1r,w2r,'토크',Ta,Tb,'되풀이',n,'가장 큼 %.1f %% rms %.1f %%'%(np.nanmax(abs(e))*100,np.sqrt(np.nanmean(e**2))*100),'못잼',int(np.isnan(e).sum()),'걸린 시간 %.1f~%.1f, %.1f~%.1f 초'%(tt[:,0].min(),tt[:,0].max(),tt[:,1].min(),tt[:,1].max()))
    # 권하는 값의 무게 오차: 흔한 빨래 (Mf 14) 로 만든 표로 되돌림
    Ta,Tb,n=5,10,3; J=lambda m:J0+Jl(m,14); g=np.linspace(0,13.9,1400); gj=np.array([J(x) for x in g])
    def kg(Jm): return float(np.interp(Jm,gj,g))
    def many(m,**k):
        Mf=k.pop('Mf',14); r=[kg(est(J0+Jl(m,Mf),Ta,Tb,2.0,me,w1,w2,n=n,**k)[0]) for me in (.2,.4,.6) for _ in range(4)]; return '%.1f~%.1f'%(min(r),max(r))
    print('토크 5/10 (드럼 쪽 N.m), 되풀이 3. 줄: 실제 무게, 칸: 읽은 무게 (kg)')
    for m in (1,2.5,5,6,8,10):
        print(m,'| 편심만',many(m),'| 토크 -5 %',many(m,ks=.95),'| +5 %',many(m,ks=1.05),'| 둘째 때 마찰 +0.3',many(m,df=.3),'| -0.3',many(m,df=-.3),'| 부푼 빨래',many(m,Mf=10),'| 촘촘한',many(m,Mf=20))
