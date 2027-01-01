# tl.py, tl2.py, tl3.py 를 합친 검사. 윗판 떼는 길 (앞 들기, 앞으로, 위로) 겹침
import math
exec(open('tl2.py').read().split("hd=cq")[0])
st=i('rear_panel_stiffener');rp=i('rear_panel');U=[('앞판',f),('띠',bc),('옆L',L),('옆R',rR),('받침',br),('보강',st),('뒤판',rp)]
def chk(lift,fw,up=0):
    a=math.degrees(math.atan(lift/650)); g=t.rotate(V(0,650,833),V(1,650,833),-a).moved(cq.Location(V(0,-fw,up)))
    z=g.BoundingBox(); return {n:round(g.intersect(s).Volume(),1) for n,s in U if g.intersect(s).Volume()>.05},round(z.zmax,1)

print('윗판 뒤턱',[bb(q) for q in t.intersect(box(-1,60,640,652,825,849)).Solids()],[bb(q) for q in t.intersect(box(235,260,640,652,825,849)).Solids()])
print('보강',[bb(q) for q in st.intersect(box(235,260,640,652,825,849)).Solids()],'x100',[bb(q) for q in st.intersect(box(100,110,640,652,815,852)).Solids()])
t0=t
for tag in('모서리만','모서리+끝 곧게'):
    t=t0
    for a,b_ in((-1,16.8),(583.2,601)): t=t.cut(box(a,b_,645.5,652,825,849))
    if '곧' in tag: t=t.cut(box(230,370,647.1,652,825,832.95))
    print(tag,'윗판 덩어리',len(t.Solids()))
    seq=[(4,0,0),(8,0,0),(10,0,0),(10,2.5,0),(10,5,0),(10,5,3),(10,5,10),(6,5,20)]
    if '모서리만'==tag: seq=[(8,0,0),(10,2.5,0),(10,5,0),(10,5,3)]
    for q in seq: print(q,chk(*q)[0])
    if '곧' in tag:
        print('뒤를 들 때 (잠긴 상태) 걸림',[ (u,round(t.moved(cq.Location(V(0,0,u))).intersect(st).Volume(),2)) for u in(1,2,3,4)])
