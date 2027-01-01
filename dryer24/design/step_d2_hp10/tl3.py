import math
exec(open('tl2.py').read().split("hd=cq")[0])
st=i('rear_panel_stiffener');rp=i('rear_panel');U=[('앞판',f),('띠',bc),('옆L',L),('옆R',rR),('받침',br),('보강',st),('뒤판',rp)]
def chk(lift,fw,up=0):
    a=math.degrees(math.atan(lift/650)); g=t.rotate(V(0,650,833),V(1,650,833),-a).moved(cq.Location(V(0,-fw,up)))
    z=g.BoundingBox(); return {n:round(g.intersect(s).Volume(),1) for n,s in U if g.intersect(s).Volume()>.05},round(z.zmax,1)
print('제자리',chk(0,0))
for lf in(4,8,10,14): 
    for fw in(0,2.5,5): print('앞 들기',lf,'앞으로',fw,chk(lf,fw))
print('8,5 뒤 위로',[chk(10,5,u)[0] for u in(2,5,10)])
g=t.moved(cq.Location(V(0,-5,0))).intersect(L);print(bb(g))
