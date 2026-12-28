import cadquery as cq,math,glob
S={n[:-5]:cq.importers.importStep(n) for n in glob.glob('*.step')}
for n,s in S.items():
    b=s.val().BoundingBox(); print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],'부피',round(sum(x.Volume() for x in s.solids().vals())/1000,1),'덩어리',s.solids().size())
def ray(s,r,a,y0=-45,y1=20):
    p=cq.Vector(300+r*math.cos(a),y0,530+r*math.sin(a)); l=cq.Edge.makeLine(p,p+cq.Vector(0,y1-y0,0)); 
    c=l.intersect(s.val()) if s.solids().size()==1 else l.intersect(cq.Compound.makeCompound(s.solids().vals()))
    return [(round(e.BoundingBox().ymin,2),round(e.BoundingBox().ymax,2)) for e in c.Edges()]
for d in(45,90,105,135,315,60,0):
    for r in(200,215,222,224.5,227,229,230.2,232,234,236):
        print(d,r,{n:ray(S[n],r,math.radians(d)) for n in('door_lens','door_trim','door_ring','door_bowl','door_seal_soft','hinge_door') if ray(S[n],r,math.radians(d))})
