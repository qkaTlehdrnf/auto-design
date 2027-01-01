"""모터 흔들 판 둘째 판 (경첩 565, 60): 각도와 벨트 길이, 등급, 스프링 응력, 당기는 힘"""
import sys,math
sys.path.insert(0,'/mnt/project-files/dryer24/hp10')
from beltpath import loop
C=(300,538);R=280.15;I=(505,284.3);M=(525,125);H=(565,60);r=12.15
def rot(p,t): a=math.radians(t);x,z=p[0]-H[0],p[1]-H[1];return(H[0]+x*math.cos(a)-z*math.sin(a),H[1]+x*math.sin(a)+z*math.cos(a))
L=lambda t:loop([(C,R),(I,-27.15),(rot(M,t),r)])
L0=L(0)[1];T={t:L(t)[1]-L0 for t in range(-14,26,2)}
print('명목',round(L0),'감김',[round(x) for x in L(0)[2]]);print('각도(+ 반시계):길이',{t:round(v,1) for t,v in T.items()})
def ang(d):
    lo,hi=-14,30
    for _ in range(50):
        m=(lo+hi)/2
        if L(m)[1]-L0<d: lo=m
        else: hi=m
    return lo
for n,a,b in(('한 등급 ±0.25 % + 늘어남 1 %',-.0025,.0125),('두 등급을 아무거나 ±0.5 % + 1 %',-.005,.015),('공개 규격 +12/-24 (가운데를 맞춤 ±18) + 1 %',-18/L0,18/L0+.01)):
    p,q=ang(a*L0),ang(b*L0);print(n,round(a*L0,1),'~',round(b*L0,1),'mm ->',round(p,1),'~',round(q,1),'도, 폭',round(q-p,1))
print('벨트를 풀리 위로 넘길 여유: 골 1.9 가 180도에서 빠지려면 약',round(math.pi*1.9+2,1),'mm ->',round(ang(-.005*L0)-ang(-.005*L0-math.pi*1.9-2),1),'도 더')
for M_ in(16.6,21): 
    for d,D in((5.5,30.5),(6.3,30)): c=D/d;Ki=(4*c*c-c-1)/(4*c*(c-1));print(f'스프링 {M_} N·m Ø{d}: {32*M_*1000/(math.pi*d**3)*Ki:.0f} MPa')
print('경첩에서 129 떨어진 구멍을 당기는 힘',round(21000/129),'N')
