exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
# 윗판 오른쪽 앞·가운데 옆 턱에 미는 걸이 자리: 옆판 위쪽과 윗판 아래, 이웃 부품
for n in ('side_right','side_left','side_panel_right','side_panel_left','front_panel','base_frame','tank_housing','top_panel'):
    if n in BD: print(n,bb(L(n)))
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
for nm,b in {'오른 앞 575~599 y30~55 z834~849':(575,599.2,30,55,834,849.2),'같은 자리 z840~':(575,599.2,30,55,840,849.2),'오른 가운데 y320~345':(575,599.2,320,345,834,849.2),'왼 가운데':(.8,25,320,345,834,849.2)}.items(): print(nm,hit(B2(*b)))
