import math
k0=1.3/2**.5; r=.0177/2; R=46; ratio=1450/46
print("한 바퀴 반(자석 간격)당 모터 회전",round(ratio/2,1))
for nm,s in(("토크 상수 ±10 %",.1),("공장에서 재면 ±4 %",.04)):
  for lo in(.45,.75):
    I=lo/(k0*(1-s)); hi=I*k0*(1+s); print(nm,"보장",lo,"전류",round(I,2),"최대",round(hi,2),"줄 힘 차",round(hi/r),"스프링 K=3.8/5/10",[round(hi/r/(1-1/K)) for K in(3.8,5,10)])
print("스프링 100 N 이 거꾸로 전할 수 있는 토크",[(K,round(100*r*(1-1/K),2)) for K in(3.8,5,10)])
# 미끄럼 열: 토크 x 모터 회전수
m=math.pi/4*1.77**2*1.0*7.85; C=m*.46
for T in(.92,1.72):
  for name,rev in(("40바퀴에서 끊음",40),("지금 8초 (3초 오름)",1450/60*(1.5+5))):
    E=T*2*math.pi*rev; print(T,name,round(E),"J, 풀리",round(m),"g",round(E/C),"K")
print("40바퀴까지 시간 (3초 오름)",round(math.sqrt(2*40*3/(1450/60)),1))
for M in(16,14,12,10): print("젖은 무게",M,"정속 토크 비례",round(.7*M/16,2))
