# 자석을 10x8x3 으로 줄인 플로트, 마개 갈비가 떨어지는 거리
import numpy as np
exec(open('/root/mfg/check/tank/float_force.py',encoding='utf8').read().split('for rec in')[0])
FB=z0; A=(f.Volume()+9.6*11.6*7.6)/1e3/1.5
def F(d,vm,Br=1.2):
    mm=Br*vm*1e-9/(4e-7*np.pi); return 3*4e-7*np.pi*mm**2/(32*np.pi*(d*1e-3)**4)/9.81e-3
for name,t in(('지금 6 mm',6.),('자석 4 mm',4.),('자석 3 mm',3.)):
    cap=9.6*11.6*(t+1.6)/1e3; mv=.08*10*t/10*1.0; mv=1.0*.8*t/10; V=A*1.5; W=mv*7.5+(cap-mv)*.9+(V-cap)*.36
    zc=.5+.8+t/2      # 자석 가운데, 플로트 바닥에서
    for zs in(824.8,825.8):
        lift=zs-(FB+zc); p=F(849.2-zs,mv*1e3); g=4*p/(849.2-zs); lv=FB+lift+(W-p)/A*10; bs=1e-7*1.2*mv*1e-6/(4e-7*np.pi)/(12.8e-3)**3*1e3
        print(name,'센서',zs,'무게',round(W,2),'부피',round(V,2),'여유 배',round(V/W,2),'순 부력 mN',round((V-W)*9.81,1),'플로트 윗면',round(FB+lift+15,1),'윗판 당김 mN',round(p*9.81,1),'당김 기울기/부력 기울기',round(g/(A/10),2),'신호 물 높이',round(lv,1),'센서 자기장 mT',round(bs,1))
for flat,ang in((6,30),(2.5,40)): print('갈비 평평한 앞쪽',flat,'비탈',ang,'→ 닫히기까지',round(flat+(845.7-843)/np.tan(np.radians(ang))+2.6,1),'mm; 갈비가 낮을 때 (842.5)',round(flat+(845.9-842.5)/np.tan(np.radians(ang))+2.6,1))
print('--- 자석 두께 x 폼 밀도 (빈 자리 자기장은 전장 값 6.9 mT 를 부피로 나눔, 4.4 넘어야 함)')
for t in(6.,5.,4.):
    for rho in(.36,.20,.10):
        mv=.8*t/10; cap=9.6*11.6*(t+1.6)/1e3; V=A*1.5; W=mv*7.5+(cap-mv)*.9+(V-cap)*rho; zc=.6+.8+t/2
        top=838.0; zs=top-15+zc; p=F(849.2-zs,mv*1e3); lv=top-15+(W-p)/A*10
        zs0=824.8; p0=F(849.2-zs0,mv*1e3); lv0=zs0-zc+(W-p0)/A*10
        print(t,rho,'무게',round(W,2),'여유',round(V/W,2),'빈 자리 mT',round(6.9*t/6,2),'| 센서 그대로: 물',round(lv0,1),'윗판 당김 mN',round(p0*9.81,1),'기울기 비',round(4*p0/(849.2-zs0)/(A/10),2),'| 윗면 838 까지 올릴 때 센서',round(zs+.4,1),'물',round(lv,1))
