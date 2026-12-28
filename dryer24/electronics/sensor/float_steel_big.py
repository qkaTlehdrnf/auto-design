exec(open('/mnt/project-files/dryer24/electronics/sensor/float_steel_pull.py').read().split("for h in (6,5)")[0])
from scipy.optimize import brentq
A=5.79; W=6.95*9.81; H0=3.9   # mN/mm, mN, 바닥에서 자석 가운데
P=lambda z,k=1,zp=849.2: k*force(1.2,.01,.008,.005,z*m,zp*m)
wl=lambda z,**a: z-H0+(W-P(z,**a))/A   # 자석 가운데가 z 일 때 물 높이
for z in (811.3,820,824.8,825.2,826.5): print(z,'당김',round(P(z),1),'물',round(wl(z),2),'기울기 mN/mm',round(P(z+.5)-P(z-.5),2))
z=824.8; print('퍼짐', [(k,zp,round(wl(z,k=k,zp=zp)-wl(z),2)) for k in(.7,1,1.3,.8,1.21) for zp in(848.7,849.2,849.7)])
for x in(8.8,9.5,10.3): print('틈',x,{d:round(-Bx(1.2*.95,.01,.008,.005,x*m,-d*m)*1,2) for d in(-13.9,-10,-6,-3,-1,-.4,0,.5,1.3)})
