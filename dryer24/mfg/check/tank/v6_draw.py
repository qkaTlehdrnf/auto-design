import cadquery as cq
T=cq.importers.importStep('/tmp/t6/tank_body.step').val()
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
z=lambda s,x,y: sorted((round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(cq.Vector(x,y,680),cq.Vector(x,y,850)).intersect(s).Edges())
def cnt(r):
    n=0;e=None
    for a,b in r:
        if e is None or a>e+.15:n+=1
        e=b if e is None else max(e,b)
    return n
import sys
hi=T.intersect(bx(0,200,-10,570,792,860)); lo=T.intersect(bx(0,200,-10,570,690,792))
for nm,s in(('아래',lo),('위',hi)):
  for reg,X,Y in(('왼벽',[21.4,22,22.8,23.6,24.4,25.2],range(8,556,22)),('안쪽',range(28,145,13),range(4,556,24))):
    bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]
    print(nm,reg,len(bad),bad[::max(1,len(bad)//7)],flush=True)
