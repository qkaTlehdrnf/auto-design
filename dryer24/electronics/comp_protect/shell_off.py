# 몸통 NTC 가 떨어졌는지 토출관과 견주는 기준 (전장 12-27 KST, 서비스 지적). 한 덩어리 열 모형, 열전달 값은 모두 가정
# 몸통 8 kg 강 (480 J/kgK), 토출 가스가 몸통을 데움 UAg (고압 쪽 용기라 큼), 주변 (모듈 안 공기) 으로 UAa. 토출관은 5분 시정수로 최종값에
import math, itertools
def run(amb, dis, UAg, UAa, Ploss, kair, m=8., tmin=20, warm=0.):
    C=m*480; s=amb+warm; d=amb+warm; a=amb+warm*kair; dt=5.
    for k in range(int(tmin*60/dt)):
        d+=(dis-d)*dt/300; a+=(amb+kair*(dis-amb)-a)*dt/900
        s+=(UAg*(d-s)-UAa*(s-a)+Ploss)*dt/C
    return s,d,a
att=[];det=[]
for amb,(dis),UAg,UAa,P,k,m in itertools.product((5,23,35,43),(60,70,85,100),(5,10,20),(1.5,3),(0,20),(.3,.45,.55),(7,10)):
    if dis-amb<25: continue
    s,d,a=run(amb,dis,UAg,UAa,P,k,m)
    if d-amb<25: continue
    att.append(((s-amb)/(d-amb),amb,dis,UAg,UAa,P,k,m)); det.append(((a-amb)/(d-amb),amb,dis,k))
print("붙어 있음: 몸통 오름/토출 오름 가장 작음", [round(x,2) for x in min(att)]); print("떨어짐 (모듈 공기를 읽음): 가장 큼", [round(x,2) for x in max(det)])
for r in (.5,.55,.6,.65,.7): print(f"기준 {r}: 정상을 잘못 잡음 {sum(x[0]<r for x in att)}/{len(att)}, 떨어짐을 찾음 {sum(x[0]<r for x in det)}/{len(det)}")
q=sum(d-a>40 for amb,dis,k in itertools.product((5,23,35,43),(60,70,85,100),(.3,.45,.55)) if dis-amb>=25 for s,d,a in [run(amb,dis,10,2,10,k)]); n=sum(1 for amb,dis,k in itertools.product((5,23,35,43),(60,70,85,100),(.3,.45,.55)) if dis-amb>=25)
print(f"지금 기준 (40 K): 떨어짐을 찾음 {q}/{n}")
print("공장: 압축기를 켠 뒤 몸통 오름 (K), 23 C, 토출 최종 55~70, 토출관 시정수 2~5분, 전동기 열 10~50 W")
def rise(sec, dis, UAg, P, m, tau, amb=23.):
    s=d=a=amb; dt=1.
    for k in range(sec):
        d+=(dis-d)*dt/tau; a+=(amb+.45*(dis-amb)-a)*dt/900; s+=(UAg*(d-s)-2*(s-a)+P)*dt/(m*480)
    return s-amb,a-amb
for sec in (60,120,180,300,600):
    v=[rise(sec,*c) for c in itertools.product((55,70),(5,10,20),(10,30,50),(7,8,10),(120,300))]; x=sorted(t[0] for t in v)
    print(f"  {sec:4d} 초: 붙은 센서 {x[0]:.1f} / {x[len(x)//2]:.1f} / {x[-1]:.1f}, 떨어진 센서 (공기) 최대 {max(t[1] for t in v):.1f}, 60초 2 K 이상인 비율 {sum(t>=2 for t in x)/len(x):.0%}")
