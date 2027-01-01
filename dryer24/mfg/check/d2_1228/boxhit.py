# 보강판 자리 (상자 뒤 y5.8~8, 발 y0.8~2.0, 혀 y3.2~5.2) 가 닿는 부품: 제자리와 10 mm 위
exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
sk=('front_panel','hinge_tap_1','hinge_tap_2')
for s in(0,1):
    m=lambda a,b:(a,b) if not s else (600-b,600-a)
    for nm,(a,b),y0,y1,zs in(('상자',(543,583),.9,8,((432,628),)),('바닥',(506,543),5.9,8,((432,498),(562,628))),('발',(568,597),.8,2.0,((432,628),)),('혀',(580,592),3.2,5.2,((432,472),(588,628)))):
        for z0,z1 in zs:
            x0,x1=m(a,b); print('왼' if s else '오른',nm,z0,hit(B(x0,x1,y0,y1,z0,z1),sk),'10 위',hit(B(x0,x1,y0,y1,z0,z1+10),sk))
