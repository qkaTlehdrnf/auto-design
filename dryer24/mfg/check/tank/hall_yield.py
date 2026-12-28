# 가득 센서 값 (자석 10x8x5, 두 극 면 적분, 강판 거울 자석 넣음) 과 지그 불량률
import numpy as np
from math import erf,sqrt
def Bx(dz,gap=8.8,Br=1.2,steel=True,zs=825.2):
    # 자석 가운데 (x0,y0,zc), 센서는 x = -(4+gap); 위 +, 아래 -
    zc=824.8+dz; X=np.linspace(-4,4,33)[:,None]; Y=np.linspace(-5,5,41)[None,:]; s=0
    for z,sg in((zc+2.5,1),(zc-2.5,-1))+(((2*849.2-zc-2.5,-1),(2*849.2-zc+2.5,1)) if steel else ()):
        dx=-(4+gap)-X; dy=-Y; h=zs-z; s+=sg*(dx/(dx*dx+dy*dy+h*h)**1.5).mean()*80
    return Br/(4*np.pi)*s*1e3
sgn=np.sign(Bx(-14))
for g in(8.0,8.8,9.7,10.3): print('틈',g,{d:round(float(sgn*Bx(d,g)),1) for d in(-14.8,-10,-5,-2,-1,-.5,0,.4,.5,1,1.5,1.7)})
from scipy.optimize import brentq
for v in(1.2,0,-1.2,-2.5,-3): print('문턱',v,'mT 인 자석 높이',[round(brentq(lambda d:sgn*Bx(d,g)-v,-3,3),2) for g in(8.0,8.8,9.7)])
P=lambda z:.5*(1-erf(z/sqrt(2)))
# 지그 안 오차 (mm): 통 높이 .4, 자석 자리 .2, 플로트 무게 .28 g/.59, 자석 당김 .5, 지그 .1, 문턱 .2 ; 통 부피 -.12 L
mm=sqrt(.4**2+.2**2+(.28/.59)**2+.5**2+.1**2+.2**2); tot=sqrt((mm*.0565)**2+.12**2); print('지그 안 오차 한도 mm',round(mm,2),'→ 부피까지 L',round(tot,3))
for up in(0,.5,1.0):
    for J in(6.05,6.10):
        m=6.21+up*.0565-J/.998; print('신호를',up,'mm 올림, 지그',J,'kg, 여유 L',round(m,3),'불량률 %',{f'한도={k}시그마':round(100*P(m/(tot/k)),2) for k in(2,3,4)})
