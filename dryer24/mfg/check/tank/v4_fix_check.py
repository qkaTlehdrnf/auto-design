import cadquery as cq
T=cq.importers.importStep('/tmp/v5/body.step').val(); ZW=792
bx=lambda z0,z1:cq.Solid.makeBox(200,600,z1-z0,cq.Vector(0,-20,z0)); lo=T.intersect(bx(690,ZW)); hi=T.intersect(bx(ZW,860))
def z(s,x,y): return sorted((round(e.BoundingBox().zmin,2),round(e.BoundingBox().zmax,2)) for e in cq.Edge.makeLine(cq.Vector(x,y,680),cq.Vector(x,y,860)).intersect(s).Edges())
def cnt(r):
    n=0;e=None
    for a,b in r:
        if e is None or a>e+.15:n+=1
        e=b if e is None else max(e,b)
    return n
for nm,s in(('아래',lo),('위',hi)):
    for reg,X,Y in(('왼벽',[19.8,20.7,21.2,21.8,22.5,23,24.3],range(20,545,13)),('안쪽',range(28,145,9),range(6,556,17)),('뒤벽',range(30,140,9),[554,555.5,556.5,557.2,557.9,558.6,559.4,560.6])):
        bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]
        print(nm,reg,'걸림',len(bad),'/',len(X)*len(Y),bad[::max(1,len(bad)//5)],flush=True)
q=T.intersect(bx(ZW-.1,ZW+.1)); print('이음 mm2',round(q.Volume()/.2),len(q.Solids()))
