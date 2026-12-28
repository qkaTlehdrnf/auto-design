import cadquery as cq
F=cq.importers.importStep('/tmp/t5/tank_front.step').val()
bx=lambda z0,z1:cq.Solid.makeBox(200,30,z1-z0,cq.Vector(-10,-10,z0))
print(len(F.Solids()))
for a,b in((695,776),(776,780),(785,800),(800,826),(828,840),(840,850)):
    q=F.intersect(bx(a,b)); 
    for s in q.Solids(): c=s.BoundingBox(); print((a,b),round(s.Volume()),[round(v,1) for v in(c.xmin,c.xmax,c.ymin,c.ymax,c.zmin,c.zmax)])
