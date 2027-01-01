exec(open('/root/mfg/check/d2_1228/stop.py').read().split("print([ (n")[0])
for n in('rear_bulkhead','front_bulkhead','base_pan','hp_module_lower'):
    s=L(n); print(n,bb(s),round(s.Volume()/1000))
    ax=(('y',lambda b:(b.ymin,b.ymax)),('z',lambda b:(b.zmin,b.zmax)),('x',lambda b:(b.xmin,b.xmax)))
    r=[]
    for f in s.Faces():
        if f.geomType()!='PLANE': continue
        b=f.BoundingBox()
        for a,g in ax:
            lo,hi=g(b)
            if hi-lo<.01: r.append((round(f.Area()/100),a,round(lo,2)))
    print(sorted(r,reverse=True)[:12])
import random
s=L('rear_bulkhead')
for x,z in((40,300),(300,300),(560,800),(100,500),(300,800),(500,350)):
    q=s.intersect(cq.Solid.makeCylinder(1,60,V(x,550,z),V(0,1,0))); print((x,z),[(round(t.BoundingBox().ymin,1),round(t.BoundingBox().ymax,1)) for t in q.Solids()])
