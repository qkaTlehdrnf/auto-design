exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
fp=L('front_panel')
PP=[('경첩',x,z,2.4) for x,z in((523,606),(523,454),(528,575),(528,485))]
for n in('door_hall','door_switch','door_catch','blank_cover','latch_plug','sensor_plug'):
    b=bb(L(n)); print(n,b)
print('앞판 구멍 전부',[bb(s)[:2]+bb(s)[4:] for s in B(1,599,.1,.7,300,690).cut(fp).Solids()])
for n in('hinge_fixed','hinge_tap_1','hinge_tap_2'):
    print(n,[(x,z,round(L(n).intersect(Y(1.9,x,z,-10,12)).Volume(),1)) for _,x0,z0,_ in PP for x,z in((x0,z0),(600-x0,1060-z0))])
print('앞판',[(x,z,round(fp.intersect(Y(2.4,x,z,-1,2)).Volume(),1)) for _,x0,z0,_ in PP for x,z in((x0,z0),(600-x0,1060-z0))])
