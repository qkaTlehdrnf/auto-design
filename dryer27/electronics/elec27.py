"""27인치 전장 셈 (2027-01-01). 24인치 chip_calc.py 의 손실식을 그대로 씀. 어림, 측정 없음."""
import math,os,sys
D='/mnt/project-files/dryer24/electronics'
src=open(D+'/chip_calc.py',encoding='utf-8').read().split('# ---------- 3.')[0]; g={'__name__':'c','__file__':D+'/chip_calc.py'}; exec(compile(src,'c','exec'),g)
K=668/7/72                       # W/(cc·rps), Te20/Tc67 (comp10cc.py)
MT=.79*1.7; RPM=46*math.sqrt(278/321)*642/20; AX=MT*RPM*math.pi/30
print(f'드럼 {46*math.sqrt(278/321):.1f} rpm, 모터 {RPM:.0f} rpm, 연속 {MT:.2f} N·m, 축 {AX:.0f} W, 기동 {1.7*1.7:.2f} N·m')
for kt in(1.47,2.0): print(f'토크 상수 {kt}: 연속 꼭지 {MT/(1.04*kt/1.47):.2f} A, 기동 {2.89/(1.04*kt/1.47):.2f} A, 정속 선간 전압 {213*RPM/1283*kt/1.47:.0f} V')
DR=AX/.85
def ipm(ke,hz,P):
    E=ke*hz*60/1000;I=.9*P/(math.sqrt(3)*E);m=min(1.15,1.15*E*1.1*math.sqrt(2)/385);return I,E*math.sqrt(2),g['igbt'](I,6000,.95,.055,.95,.047,425e-6,10,300,m=m,dpwm=.55)['total']
print('Hz 송풍 전압 | 압축기 버스W | 입력W 입력A 꼭지A | 방열W')
for hz in(55.7,60,65,70):
  for fan in(118,150):
    for V in(98,102,108,120,230):
      P=K*10*hz;I,E,L=ipm(45,hz,P);bus=P+L+fan+DR+15/.8;q=g['pfc'](V,bus,.180,5e-6);Pin=bus/.955;A=Pin/V/.99
      print(f'{hz:5} {fan} {V:4} | {P:4.0f} {bus:5.0f} | {Pin:5.0f} {A:5.2f} {A*1.414+2:5.1f} | {q["sink"]+L:4.0f}')
for ke in(40,45,50,55): print('Ke',ke,[f'{h}Hz {ipm(ke,h,K*10*h)[0]*1.414:.2f}Apk {ipm(ke,h,K*10*h)[1]:.0f}V' for h in(45,55.7,70)])
