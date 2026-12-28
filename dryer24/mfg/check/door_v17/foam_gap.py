import cadquery as cq,math
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(n+'.step').solids().vals())
R,H,F=L('door_ring'),L('hinge_door'),L('glass_foam')
b=H.BoundingBox(); print('경첩 판',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
def iv(s,r,a):
    p=cq.Vector(300+r*math.cos(a),-45,530+r*math.sin(a)); c=cq.Edge.makeLine(p,p+cq.Vector(0,40,0)).intersect(s); return [(round(e.BoundingBox().ymin,2),round(e.BoundingBox().ymax,2)) for e in c.Edges()]
import collections; T=collections.Counter(); n=0
for d in range(0,360,3):
    a=math.radians(d); o=[]
    for r in(221.3,222.2,223,223.8,224.7):
        f=iv(F,r,a)
        if not f: o.append('-'); continue
        t=round(f[0][1]-f[0][0],2); T[t]+=1; h=iv(H,r,a); g=iv(R,r,a); m=min([x[0] for x in h+g] or [99]); o.append((t,'판' if h and h[0][0]<=m else '고리',round(m-f[0][1],2)))
    if d<=60 or d>=300 or d%45==0: print(d,o)
print(T)
