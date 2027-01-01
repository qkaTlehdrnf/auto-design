exec(open('/root/mfg/check/d2_1228/probe.py').read().split("print(len(BD)")[0])
c=cq.importers.importStep('/mnt/project-files/dryer24/design/step_d2_hp10/blank_cover_snap.step').val(); fp=L('front_panel')
print('덮개',bb(c),len(c.Solids()),'앞판 겹침',round(c.intersect(fp).Volume(),2))
print('못 (y5 뒤)',[bb(s) for s in c.intersect(B(40,130,5.05,30,350,710)).Solids()])
for x,z in((77,454),(77,606)):
    print((x,z),'오목 바닥',[bb(s)[2:4] for s in fp.intersect(Y(6,x,z,-1,12)).Solids()],'덮개',[bb(s)[2:4] for s in c.intersect(Y(6,x,z,-1,12)).Solids()])
    for h in(1.6,2.0,2.8,3.3):
        hd=Y(4.75,x,z,5-h,5); print('  머리 Ø9.5 높이',h,'덮개와 겹침',round(c.intersect(hd).Volume(),1),'앞판과',round(fp.intersect(hd).Volume(),1))
# 혀 조각: 위·아래 두 장 (또는 한 장) x8~94, 못 둘레 비움
def clip():
    a=B(17,86,5.9,7.1,440,466).fuse(B(17,86,5.9,7.1,594,620),B(17,40,5.9,7.1,440,620))
    for z0,z1 in((440,466),(594,620)): a=a.fuse(B(17,18.2,4.1,7.1,z0,z1),B(8,18.2,4.1,5.3,z0,z1))
    for x,z in((77,454),(77,606)): a=a.fuse(Y(4.2,x,z,7.1,9.2)).cut(Y(2.1,x,z,0,20))
    return a
k=clip(); print('혀 조각',len(k.Solids()),round(k.Volume()*7.85e-6,3),'kg 덮개와',round(k.intersect(c).Volume(),2),'틈',round(k.distance(c),2))
src=open('/root/mfg/check/d2_1228/probe.py').read(); exec(src[src.index("def hit"):src.index("for x in(12,588)")])
sk=('hinge_tap_1','hinge_tap_2','blank_cover','side_panel_L','side_panel_R')
print('닿는 것',hit(k,sk),'10 위',hit(k.translate(V(0,0,10)),sk+('front_panel',)))
r=k.rotate(V(300,0,530),V(300,1,530),180); print('돌린 자리 (문·걸쇠도 돌린 뒤 뺌)',hit(r,sk+('door_catch','door_switch','door_hall','sensor_plug','latch_plug','hinge_fixed','finger_guard')))
print('옆 턱 왼쪽', [bb(s)[:4] for s in L('side_panel_L').intersect(B(0,20,0,12,520,521)).Solids()])
cq.exporters.export(cq.Workplane(k),'side_clip.step')
