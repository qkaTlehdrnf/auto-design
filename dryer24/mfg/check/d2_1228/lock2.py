exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
def cb(n,b):
    r=[]
    for s in L(n).Solids() if hasattr(L(n),'Solids') else [L(n)]:
        c=s.intersect(b)
        for q in c.Solids(): B=q.BoundingBox(); r.append([round(v,1) for v in(B.xmin,B.xmax,B.ymin,B.ymax,B.zmin,B.zmax)])
    return r
for x in(500,570,583,590,597):
    b=B2(x,x+.5,-1,60,825,852); print('x',x,{n:cb(n,b) for n,_ in hit(b,())})
b=B2(500,600,40,40.5,825,852); print('y40',{n:cb(n,b) for n,_ in hit(b,())})
b=B2(560,600,-1,30,842.2,849.1); print('앞 모서리 안',{n:cb(n,b) for n,_ in hit(b,())})
for nm,q in {'턱 되접음 x560~583 y0.8~16 z843.2~844':(560,583,.9,16,843.2,844),'x586~598 y0.8~16':(586,598,.9,16,843.2,844)}.items(): print(nm,hit(B2(*q),()))
