exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
print('물통',bb(L('water_tank')))
for y0 in(20,30,40):
    for z in(828,824,820): print('혀·받침 y',y0,'축 z',z,hit(B2(.8,17.8,y0,y0+20,z-8,848)),'머리',hit(Xc(4.2,y0+10,z,17.8,21.5)))
# 오른쪽 앞 누름 클립: 윗판 앞 턱 안쪽에서 옆판 위 턱 안 가장자리 (x584.2) 를 무는 자리
for q in((560,584,1,40,843,849.1),(572,592,14,40,838,848.3),(572,592,60,90,838,848.3)): print('클립 자리',q,hit(B2(*q)))
