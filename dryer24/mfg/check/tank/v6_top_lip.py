import cadquery as cq
P='/mnt/project-files/dryer24/hp10/out/parts/'
T=cq.importers.importStep('/tmp/dh3/top_panel.step').val(); T0=cq.importers.importStep(P+'top_panel.step').val(); F=cq.importers.importStep('/tmp/t5/tank_front.step').val(); H=cq.importers.importStep(P+'tank_housing.step').val()
z=lambda s,x,y:sorted((round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(cq.Vector(x,y,780),cq.Vector(x,y,870)).intersect(s).Edges())
for x in(40,101,140):
    print('x',x)
    for y in(-2,.4,1,3,6,8,10,12,14,16,20,22,30,60,100,300): print('  y',y,'윗판 D2',z(T,x,y),'윗판 hp10',z(T0,x,y),'서랍앞',z(F,x,y),'하우징',z(H,x,y))
