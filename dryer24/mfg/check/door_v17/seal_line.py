import cadquery as cq,math
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(n+'.step').solids().vals())
S={n:L(n) for n in('door_gasket','door_seal_soft','door_bowl','door_ring','hinge_door')}
for n in('door_gasket','door_seal_soft'):
    b=S[n].BoundingBox(); print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for a in(26,45,165,195,334):
    p=lambda r,y:cq.Vector(300+r*math.cos(math.radians(a)),y,530+r*math.sin(math.radians(a)))
    o={}
    for n in('door_gasket','door_seal_soft','door_bowl'):
        rs=[]
        for y in[-30+.5*k for k in range(80)]:
            for e in cq.Edge.makeLine(p(150,y),p(245,y)).intersect(S[n]).Edges():
                rs+=[math.hypot(v.X-300,v.Z-530) for v in e.Vertices()]
        if rs:o[n]=(round(min(rs),1),round(max(rs),1))
    c=cq.Solid.makeCylinder(1.6,40,p(230.2,-24.9),cq.Vector(0,1,0)); print(a,o,'구멍이 지나는 부품',{n:round(c.intersect(S[n]).Volume(),1) for n in S if c.intersect(S[n]).Volume()>.05})
