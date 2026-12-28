"""B차로 완화구간: 하중을 450 g에서 0으로 줄이려면 레일 두께를 얼마나 줄이나 (간격 50 mm, 높이 1.5 m). 이송 구간 얇은 레일(0.4 m)도 확인."""
from fem2d import *
SetNumThreads(2)
o=dict(ease=[dict(th=t,**solve([(XF0-t,-.75,XF0,.75)],1.87e6,0,h=min(.03,t/3))) for t in(.4,.3,.2,.1,.05,.02)],
 T_th04=[dict(z=z,**solve([(XF0-.4,-.9,XF0,3.4)],1.87e6,z)) for z in(-.4,0,.6,1.25)])
Lx=lambda th:[(XF0-.024-th,-.9,XF0-.024,3.4),(XF0-.024,-.9,XF0,.6),(XF0-.024,1.9,XF0,3.4)]
o['L_trim']=[dict(th=th,z=z,**solve(Lx(th),1.87e6,z,h=.024)) for th in(.4,.5,.7) for z in(-.4,-.1,.6,1.15,1.25)]
json.dump(o,open('ease.json','w'),indent=1)
for k in o:
    for d in o[k]: print(k,{a:round(b,3) for a,b in d.items() if a in('th','z','Fx','Fz','M')})
