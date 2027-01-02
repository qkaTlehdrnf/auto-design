import math
e0=8.854e-12; mu=1.85e-5
print("보풀 (논문 PMC10208492, ppm=mg/kg)")
for kg in (2.74,5,10):
    f,c,w=(x*kg/1000 for x in (313.3,21.6,6.7)); print(f"{kg} kg: 필터 {f:.2f} g, 응축기 {c:.3f} g, 물 {w:.3f} g; 500회 응축기 {c*500:.0f} g")
print("필터 몫", 313.3/341.5)
Q=300/3600; D,L=17e-6,0.85e-3; d=(1.5*D*D*L)**(1/3); E=3e5
print("부피 등가 지름 um",d*1e6,"이론 이동속도 m/s (포화 전하, 도체)",e0*d*E*E/mu)
W,Hh,dep,gap=.272,.195,.05,.010; A=2*dep*Hh*(W/gap)
print("집진판 넓이 m2",A)
for w in (.05,.1,.2,.5): print("유효 이동속도",w,"포집",1-math.exp(-w*A/Q))
print("자기력/전기력 (v=2 m/s,B=0.5 T)", 2*.5/E)
for rho in (1e5,1e7,1e9): print("저항률 ohm m",rho,"전하 빠지는 시간 s",rho*e0*3)
for C in (30e-12,60e-12):
    print("C pF",C*1e12,"6 kV 에너지 mJ",.5*C*36e6*1e3,"0.25 mJ 되는 전압 kV",math.sqrt(2*.25e-3/C)/1e3)
m=(313.3+21.6)*5/1e6
print("태우기: 5 kg 한 번 보풀 g",m*1e3,"열 Wh",m*17e6/3600)
for y in (.05,.15): print("CO 수율",y,"루프 0.3 m3 ppm",m*y*1e6/.3/1.15)
print("망 가열 60 g, 500 K 오름 Wh",.06*500*480/3600)
Af=.0384*.0586*2/2.54e-3; print("증발기 핀 넓이",Af)
for g in (30,50,100):
    w=Af*g/1000; q=w*334+w*4.2*25+2.0*.6*30; r=q*1.25; print(f"얼림: 남는 물 {g} g/m2 = {w*1e3:.0f} g, 뺄 열 {q:.0f} kJ, 응축기(2.5 kg) 오름 {r/(2.5*.7):.0f} K")
for rho in (20,40,80):
    print("보풀 통: 밀도",rho,"kg/m3, 5 kg x 20회 부피 L",1.567*20/rho)
print("지금 필터 속 330 cm3 가 차는 횟수 (40 kg/m3)",.33*40/1.567)
print("세척 물 mL", 12*2.5*14, "펌프 14 mL/s 기준")
