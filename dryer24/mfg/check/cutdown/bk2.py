import cadquery as cq,math
b=cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/rear_bulkhead.step').val()
import re
for s in(-1,1):
    for a in(40,45,50,55,60,65):
        o=[]
        for dr in(-20,0,20):
            x=300+s*(298.5+dr)*math.sin(math.radians(a));z=538-(298.5+dr)*math.cos(math.radians(a))
            c=cq.Solid.makeCylinder(3,40,cq.Vector(x,550,z),cq.Vector(0,1,0)).intersect(b);q=c.BoundingBox() if c.Volume()>1 else None
            o.append((dr,round(c.Volume()/28.27,1),q and(round(q.ymin),round(q.ymax))))
        print(s,a,o)
