"""편심 신호 크기 (전장, 2027-01-01). dyn.py·spec.py 값으로 손셈. 어림."""
import math
R=.247;M=46.1;K=2*8000.;J=1.034;i=10.5
print('전류 쪽: 편심 kg, 드럼 토크 진폭 N·m, 모터 축 mN·m, 속도 흔들림 rpm(제어 없을 때), 전류 A (0.20 / 0.45 N·m/A)')
for m in(.05,.2,.25,.35,.4,.5):
    T=m*9.81*R; w=100*math.pi/30; print(m,round(T,3),round(T/i*1000),round(T/(J*w)*30/math.pi,2),round(T/i/.2,2),round(T/i/.45,2))
print('진동 쪽: rpm, 편심, 도는 힘 N (댐퍼 헐거운 구간 마찰 8 N x 4 = 32 N), 가속도 g (고른 이동만)')
for n in(100,160,300,400,600,1400):
    w=n*math.pi/30
    for m in(.25,.4): F=m*R*w*w; a=F/abs(K/(M*w*w)-1)/M if abs(K/(M*w*w)-1)>.3 else float('nan'); print(n,m,round(F,1),round(a/9.81,3))
ke=380*.95/(14700*math.pi/30); print('14,700 rpm 에 약계자 없이: 선간 꼭지 상수',round(ke,3),'토크 상수',round(ke*math.sqrt(3)/2,3),'회전 에너지 J',round(.5*J*146.6**2))
for V,Ph in((120,1000),(132,1210),(102,722),(230,2000),(264,2635)): print(V,'V 데움',round((Ph+87/.75/.95+15)/V,1),'A, 탈수 가속',round((762/.85/.95+50)/V,1),'A')
