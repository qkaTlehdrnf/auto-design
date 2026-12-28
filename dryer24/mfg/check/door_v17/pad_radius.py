import cadquery as cq,math
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(n+'.step').solids().vals())
S={n:L(n) for n in('door_trim','glass_pads','door_lens')}
for d in(90,60,150,210,270,330):
    a=math.radians(d); P=lambda r:cq.Vector(300+r*math.cos(a),-31,530+r*math.sin(a))
    o={}
    for n,s in S.items():
        o[n]=[tuple(sorted(round(math.hypot(v.X-300,v.Z-530),2) for v in e.Vertices())) for e in cq.Edge.makeLine(P(200),P(245)).intersect(s).Edges()]
    print(d,o)
