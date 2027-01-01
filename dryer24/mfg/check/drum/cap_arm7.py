"""덮개 쪽 팔: 덮개에서 왼쪽으로 모듈 윗판 위까지 (나사는 위에서, 윗판의 막힌 기둥)"""
exec(open('cap_seat7.py').read().split("print(sorted(S))")[0])
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
u=S['hp_module_upper'][0]
for x in(425,432,438,444,450):
    for y in(316,324,334,344):
        sl=u.intersect(cq.Workplane('XY').box(1,1,60).translate((x,y,236)).val());print((x,y),[[round(v,1) for v in(b.zmin,b.zmax)] for b in(a.BoundingBox() for a in sl.Solids())],end=' ')
    print()
def near(b,k=5,skip=()): return sorted((round(b.distance(s),1),n) for n,(s,q) in S.items() if n not in('capillary_cap',)+skip)[:k]
for y0,y1 in((313,329),(318,334)):
    print('팔',y0,near(bx(428,505,y0,y1,257,261)),'살 2개 아래로 x458~500 z246~257',near(bx(458,500,y0,y1,246,257)),'살 위로 z261~266',near(bx(428,498,y0,y1,261,266)))
for x in(432,438,444): print('공구 Ø8 위에서',x,near(cq.Solid.makeCylinder(4,120,V(x,321,262),V(0,0,1))),'기둥 Ø8 아래 z238~',near(cq.Solid.makeCylinder(4,8,V(x,321,238),V(0,0,1)),skip=('hp_module_upper',)))
for n in S:
    if S[n][1].xmin<450: print(n,end=' ')
