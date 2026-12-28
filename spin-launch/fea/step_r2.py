import cadquery as cq
O='/mnt/project-files/spin-launch/fea/'; Ts=3.3; T=11.; R=405.; Ro=R+Ts
bx=lambda x0,x1,y0,y1,z0,z1: cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
pol=lambda q,y0,y1: cq.Workplane('XZ').polyline(q).close().extrude(-(y1-y0)).translate((0,y0,0))
cyl=lambda r,y0,y1: cq.Workplane('XZ').circle(r).extrude(-(y1-y0)).translate((0,y0,0))
def bay(L,ribs):
    t=bx(-715,-705,0,L,0,698)
    for q in((-614,-609,0,698),(-705,-614,0,8),(-705,-630,8,30),(-705,-614,121,129),(-705,-614,591,599),(-705,-614,690,698),(-609,0,R,Ro)): t=t.union(bx(q[0],q[1],0,L,q[2],q[3]))
    t=t.union(cyl(Ro,0,L).cut(cyl(R,-1,L+1)).intersect(bx(0,900,0,L,0,900)))
    def fil(cx,cz,sx,sz,r):   # 안쪽 모서리 반지름 살
        b=bx(min(cx,cx+sx*r),max(cx,cx+sx*r),0,L,min(cz,cz+sz*r),max(cz,cz+sz*r)); return b.cut(cyl(r,-1,L+1).translate((cx+sx*r,0,cz+sz*r)))
    for q in((-705,121,1,-1,24),(-705,599,1,1,24),(-705,690,1,-1,12),(-614,690,-1,-1,24),(-614,8,-1,1,14)): t=t.union(fil(*q))
    d=[(-705,129),(-614,129),(-614,249),(-629,219),(-660,192),(-690,219),(-705,219)]
    for y in ribs:
        a,b=y-T/2,y+T/2
        for q in([(-609,0),(-430,0),(-430,330),(-310,382),(-150,R),(-609,R)],[(-609,Ro),(-90,Ro),(-90,423),(-250,438),(-530,698),(-609,698)],[(-715,698),(-530,698),(-555,728),(-715,728)],d,[(x,720-z) for x,z in d]): t=t.union(pol(q,a,b))
        r=cyl(Ro+25,a,b).cut(cyl(Ro-.5,a-1,b+1)).intersect(bx(-90,900,a,b,0,900)); t=t.union(r).union(bx(-430,-424,a-20,b+20,0,330))
    t=t.union(t.mirror('XY')); c=[]
    q1=(cq.Workplane('XZ').moveTo(-703,30).lineTo(-616,30).lineTo(-616,119).lineTo(-681,119).radiusArc((-703,97),-22).close().extrude(-L))
    q2=(cq.Workplane('XZ').moveTo(-703,623).radiusArc((-681,601),-22).lineTo(-616,601).lineTo(-616,666).radiusArc((-638,688),-22).lineTo(-693,688).radiusArc((-703,678),-10).close().extrude(-L))
    for w in(q1,q2): c+=[w,w.mirror('XY')]
    return t,c
t,c=bay(360,[90,270]); print('Ti kg/m',t.val().Volume()*4.43e-6/.36,len(t.solids().vals()),t.val().isValid())
a=cq.Assembly(); a.add(t,name='ti_frame',color=cq.Color(.6,.65,.7))
for i,w in enumerate(c): a.add(w,name=f'coil_{i}',color=cq.Color(.8,.65,.4))
a.save(O+'sled_two_bays_360mm_r2.step')
print([round(w.val().Volume()/L0) for w,L0 in((c[0],360),(c[2],360))], [w.val().isValid() for w in c], t.intersect(c[0]).val().Volume() if t.intersect(c[0]).vals() else 0, t.intersect(c[2]).val().Volume() if t.intersect(c[2]).vals() else 0)
