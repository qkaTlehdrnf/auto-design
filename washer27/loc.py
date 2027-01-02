import cadquery as cq
V=cq.Vector; L=lambda n:cq.importers.importStep(f'/root/w27/cad/parts/{n}.step').val()
a=L('door_inner'); b=L('front_panel')
for z0,z1 in((501,559),(464,596),(596,640),(640,720)):
    B=cq.Solid.makeBox(200,80,z1-z0,V(450,-50,z0)); p=a.intersect(B); q=b.intersect(cq.Solid.makeBox(260,90,z1-z0+40,V(420,-50,z0-20)))
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape as D
    d=D(p.wrapped,q.wrapped); P=d.PointOnShape1(1); Q=d.PointOnShape2(1)
    print(z0,round(d.Value(),2),[round(t,1) for t in(P.X(),P.Y(),P.Z(),Q.X(),Q.Y(),Q.Z())])
