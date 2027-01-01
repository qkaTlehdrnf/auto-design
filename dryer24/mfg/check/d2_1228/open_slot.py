exec(open('/root/mfg/check/d2_1228/slide2.py').read().split("for p in((0,0,0)")[0])
# 나사는 받침에 남고 3바퀴 (2.1 mm) 만 풂. 혀는 오른쪽이 트인 홈
# 혀 x6~15.4, 나사 자리에서 오른쪽·아래가 트임, 오른쪽 위에 앞으로 1.0 세운 턱 (와셔가 걸려 나사를 덜 풀면 못 밂)
A=A.cut(B2(5.9,17,18,20.95,820,846)).fuse(B2(6,15.4,19.6,20.4,822,846.1)).cut(B2(12.4,17,18,20.95,820,830.2),B2(10,17,18,20.95,825.8,830.2),cq.Solid.makeCylinder(2.2,3,V(10,18,828),V(0,1,0))).fuse(B2(14.6,15.4,18.6,19.6,830.2,834))
print('혀 자리',hit(B2(6,15.4,18.6,20.4,822,846),skip),'나사 끝 자리',hit(cq.Solid.makeCylinder(2,6.4,V(10,25.5,828),V(0,1,0)),()))
sw=cq.Solid.makeCylinder(4.5,1,V(10,18.6,828),V(0,1,0)); print('안 푼 와셔와 혀가 닿는 밀기',[(d,round(A.translate(V(-d,0,0)).intersect(sw).Volume(),2)) for d in(0,.4,.7,1.,2.)])
E=A.intersect(B2(3,18,18,20.9,820,846)); cq.exporters.export(cq.Workplane(E.translate(V(.8,0,0))),'top_lock_tongue.step')
print('혀',[bb(s) for s in A.intersect(B2(3,20,19.5,20.5,821,846)).Solids()])
sh=cq.Solid.makeCylinder(2,14,V(10,15,828),V(0,1,0))
def scr(o): return [('몸',cq.Solid.makeCylinder(2,11,V(10,19.6-o,828),V(0,1,0))),('와셔·머리',cq.Solid.makeCylinder(4.5,3.4,V(10,19.6-o-3.4,828),V(0,1,0)))]
print('나사 머리 자리',[(n,hit(s,skip)) for n,s in scr(2.1)], '받침',bb(L('top_lock_bracket')))
for p in((0,0,0),(-1,0,0),(-2,0,0),(-3,0,0),(-4,0,0),(-4.6,0,0),(-4.6,.3,0),(-4.6,.7,0),(-4.6,1,0),(-4.6,1,-1),(-4.6,1,-2),(-4.6,1,-4),(-4.6,3,-4),(-4.6,6,-4),(-4.6,12,-4)):
    a=R(*p); print(p,'나사와',[(n,round(a.intersect(s).Volume(),2)) for n,s in scr(2.1)],{k:v for k,v in det(a,FX).items() if 'lock' in k or 'side_panel_L' in k})
print('0.8 옮긴 자리',hit(B2(6.8,16.2,18.6,20.4,822,846),('top_panel','top_clip_R')),hit(cq.Solid.makeCylinder(2,6.4,V(10.8,25.5,828),V(0,1,0)),()),'머리',hit(cq.Solid.makeCylinder(4.5,5.5,V(10.8,14.1,828),V(0,1,0)),('top_panel',)),'날 Ø5.5',hit(cq.Solid.makeCylinder(2.75,60,V(10.8,-46,828),V(0,1,0)),('band_drawer',)))
