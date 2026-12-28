import cadquery as cq
P='/mnt/project-files/dryer24/hp10/out/parts/'
S={n:cq.importers.importStep(P+n+'.step').val() for n in('side_panel_L','side_panel_R','front_bulkhead','rear_bulkhead')}
def x(s,y,z): return sorted((round(e.BoundingBox().xmin,2),round(e.BoundingBox().xmax,2)) for e in cq.Edge.makeLine(cq.Vector(-5,y,z),cq.Vector(40,y,z)).intersect(s).Edges())
for y,zs in((51,(300,450,600,320)),(566,(300,450,600,320))):
    for z in zs:
        for d in(0,4,8,12): print(y,z,'+',d,{n:x(S[n],y+d,z) for n in('side_panel_L','front_bulkhead','rear_bulkhead') if x(S[n],y+d,z)})
for n in S: b=S[n].BoundingBox(); print(n,round(b.xmin,1),round(b.xmax,1))
