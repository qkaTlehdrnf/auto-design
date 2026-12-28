# 바꿔 꽂힌 센서를 운전 시험이 가르는지: 집중 열용량 모형, 가정값의 넓은 범위 (어림, 실측 없음)
import numpy as np, itertools
dt=.5
def fan(P_cu,C_w,R_wi,C_i,t_end,P_fan,C_air):
    """권선 -> 철심 -> 바깥. 공기 센서는 송풍기 열로 순환 공기와 드럼이 데워지는 만큼"""
    w=i=a=0; out={}
    for k in range(int(t_end/dt)+1):
        t=k*dt
        if t in(60,): out[60]=(w,a)
        q=(w-i)/R_wi; w+=dt*(P_cu-q)/C_w; i+=dt*(q-(i-a)/2.5)/C_i; a+=dt*(P_fan)/C_air
    return w,a+P_fan/94
W=[];A=[]
for P,C,R,Ci,Pf,Ca in itertools.product((4,8,14),(70,120,200),(.3,.8,1.5),(300,600),(25,60),(6000,15000)):
    w,a=fan(P,C,R,Ci,60,Pf,Ca); W.append(w);A.append(a)
print('송풍만 60초: 권선 오름 %.1f~%.1f K, 공기 센서 %.1f~%.1f K'%(min(W),max(W),min(A),max(A)))
D=[]
for Rw,C,I,t in itertools.product((4,8,14),(70,120,200),(1.0,),(20,30)):
    for R in(.3,.8,1.5):
        w=i=0
        for k in range(int(t/dt)): q=(w-i)/R; w+=dt*(1.5*I*I*Rw-q)/C; i+=dt*q/400
        D.append((t,w))
for t in(20,30): x=[w for T,w in D if T==t]; print(f'송풍기를 세우고 권선에 직류 1 A {t}초: 권선 {min(x):.1f}~{max(x):.1f} K, 공기 센서 약 0 (바람 없음)')
def loop(Q,tau,Cc,UAd,Cd,t_end,lag,m=94):
    """응축기 -> 드럼 입구 -> 빈 드럼 -> 출구 -> 증발기. 입구·출구 센서 지연"""
    Tc=Td=0; si=so=0; Tev=0; o={}
    for k in range(int(t_end/dt)+1):
        t=k*dt; q=Q*(1-np.exp(-t/tau))
        Tin=Tev+(Tc-Tev)*.85; e=1-np.exp(-UAd/m); Tout=Tin-(Tin-Td)*e
        Tc+=dt*(q-m*(Tin-Tev))/Cc; Td+=dt*m*(Tin-Tout)/Cd
        qe=.75*q; Tev=Tout-qe/m*(1-np.exp(-t/60)); si+=dt*(Tin-si)/lag; so+=dt*(Tout-so)/lag
        if t in(60,90,120): o[t]=si-so
    return o
R={60:[],90:[],120:[]}
for Q,tau,Cc,UA,Cd,lag in itertools.product((700,1300,2000),(40,90,150),(2500,5000),(25,60,120),(3000,6000),(8,20,40)):
    for t,v in loop(Q,tau,Cc,UA,Cd,120,lag).items(): R[t].append(v)
for t in R: print(f'압축기 켜고 {t}초: 입구-출구 오름 차이 {min(R[t]):.1f}~{max(R[t]):.1f} K (바꿔 꽂으면 부호가 반대)')
# 같은 제품 안에서 권선 - 공기 차이 (바꿔 꽂히면 부호가 반대). 전선 전류로 범위를 좁힘
print('--- 같은 제품 안의 차이')
for name,Ps in (('손실 4 W',(4,)),('손실 8 W',(8,)),('손실 14 W',(14,))):
    for t in(60,75):
        d=[]
        for P,C,R_,Ci,Pf,Ca in itertools.product(Ps,(70,120,200),(.3,.8,1.5),(300,600),(25,60),(6000,15000)):
            w,a=fan(P,C,R_,Ci,t,Pf,Ca); d.append(w-a)
        d=np.array(d); print(f'{name} {t}초: 권선-공기 {d.min():+.1f}~{d.max():+.1f} K, 2 K 넘는 비율 {np.mean(d>2)*100:.0f} %')
