import cadquery as cq
O='/mnt/project-files/spin-launch/fea/'; Ts=3.3; T=11.; R=405.; Ro=R+Ts
bx=lambda x0,x1,y0,y1,z0,z1: cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
pol=lambda q,y0,y1: cq.Workplane('XZ').polyline(q).close().extrude(-(y1-y0)).translate((0,y0,0))
cyl=lambda r,y0,y1: cq.Workplane('XZ').circle(r).extrude(-(y1-y0)).translate((0,y0,0))
def bay(L,ribs):
    t=bx(-711,-705,0,L,0,697)
    for q in((-614,-609,0,697),(-705,-614,0,6),(-705,-614,121,126),(-705,-614,594,599),(-705,-614,690,697),(-609,0,R,Ro)): t=t.union(bx(q[0],q[1],0,L,q[2],q[3]))
    t=t.union(cyl(Ro,0,L).cut(cyl(R,-1,L+1)).intersect(bx(0,900,0,L,0,900)))
    for q in([(-705,100),(-685,120),(-685,121),(-705,121)],[(-705,680),(-695,690),(-705,690)],[(-705,610),(-705,599),(-695,599),(-695,600)],[(-625,690),(-615,680),(-614,680),(-614,690)]): t=t.union(pol(q,0,L))
    d=[(-705,126),(-614,126),(-614,246),(-629,216),(-660,189),(-690,216),(-705,216)]
    for y in ribs:
        a,b=y-T/2,y+T/2
        for q in([(-609,0),(-430,0),(-430,330),(-310,382),(-150,R),(-609,R)],[(-609,Ro),(-90,Ro),(-90,423),(-250,438),(-530,697),(-609,697)],[(-711,697),(-530,697),(-555,727),(-711,727)],d,[(x,720-z) for x,z in d]): t=t.union(pol(q,a,b))
        r=cyl(Ro+25,a,b).cut(cyl(Ro-.5,a-1,b+1)).intersect(bx(-90,900,a,b,0,900)); t=t.union(r).union(bx(-430,-424,a-20,b+20,0,330))
    t=t.union(t.mirror('XY')); c=[]
    p1=[(-705,30),(-615,30),(-615,120),(-685,120),(-705,100)]; p2=[(-695,600),(-615,600),(-615,680),(-625,690),(-695,690),(-705,680),(-705,610)]
    for p in(p1,p2): w=pol(p,0,L); c+=[w,w.mirror('XY')]
    return t,c
t,c=bay(360,[90,270]); print('Ti kg/m',t.val().Volume()*4.43e-6/.36,len(t.solids().vals()),t.val().isValid())
a=cq.Assembly(); a.add(t,name='ti_frame',color=cq.Color(.6,.65,.7))
for i,w in enumerate(c): a.add(w,name=f'coil_{i}',color=cq.Color(.8,.65,.4))
a.save(O+'sled_two_bays_360mm.step')
r=bx(-1190,-790,0,400,-800,800)
for z in(-640,-320,0,320,640): r=r.cut(bx(-1191,-1130,-1,401,z-25,z+25)).cut(bx(-1131,-1085,-1,401,z-50,z+50))
cq.exporters.export(r,O+'rail_block_400mm.step')
