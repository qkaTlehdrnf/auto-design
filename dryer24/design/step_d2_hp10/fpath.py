exec(open('tl.py').read().split("print(sorted")[0])
import math
L=i('side_panel_L');R=i('side_panel_R')
fo=[s for s in cq.importers.importStep('/mnt/project-files/dryer24/design/step_d2_hp10/top_corner_foam.step').solids().vals()]
LN=L.cut(box(9,16.5,626,645.3,848,849.6))
LN=LN.fuse(box(9,15.8,645.4,646.2,846.5,848.6)).clean()   # 인증 79절: 뒤 턱 높임
T=i('top_panel')
print('윗판 밑면과 틈',round(box(9,15.8,645.4,646.2,846.5,848.6).distance(T),2))
print('따낸 뒤 덩어리',len(LN.Solids()),'딴 부피',round(L.Volume()-LN.Volume(),1), [bb(q) for q in LN.intersect(box(-1,20,620,650,848.5,848.6)).Solids()])
def pose(s,dx,fw,deg,up): return s.rotate(V(0,650,831),V(1,650,831),-deg).moved(cq.Location(V(-dx,-fw,up)))
for tag,LL in(('턱 따냄',LN),):
    for q in((0,0,0,0),(2.3,0,0,0),(4.6,0,0,0),(4.6,2,1,0),(4.6,4,1,0),(4.6,4,3,0),(4.6,4,6,0),(4.6,4,12,0),(4.6,4,12,5),(4.6,4,12,12),(4.6,10,12,10),(4.6,10,12,20),(4.6,30,12,30)):
        a=pose(fo[0],*q);b=pose(fo[1],*q); print(tag,q,'왼',round(a.intersect(LL).Volume(),1),'오른',round(b.intersect(R).Volume(),1),'윗판과 왼 옆판',round(pose(T,*q).intersect(LL).Volume(),2))
