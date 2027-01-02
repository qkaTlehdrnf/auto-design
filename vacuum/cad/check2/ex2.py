import sw2 as S, check as C, numpy as np, math
V=C.cq.Vector
for z in (.5,1,1.5,2,2.5,3,4): 
    q=C.L('neck_cover').translate(V(0,0,z)).intersect(C.L('neck')); 
    for s in q.Solids(): b=s.BoundingBox(); print(z,round(s.Volume(),3),[round(x,2) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
px,pz=-59.2,-17.
for a in (-12,-10,-8,-6,-4,-2,0,2,4,6,8,10,12):
    r={}
    for m0 in S.M('cup_latch'):
        rt=m0.translate((-px,0,-pz)).rotate((0,a,0)).translate((px,0,pz))
        for st,ps in(('누름',[(0,0,0)]),('뒤로',[(-k,0,0) for k in(1,2,3)]),('아래',[(-3,0,-float(k)) for k in range(1,60,2)])):
            for p in ps:
                m=rt.translate(tuple(map(float,p))); b=S.bb(m)
                for o in C.R:
                    if o=='cup_latch' or (o in C.CUP and st!='누름') : continue
                    if C.bbo(b,C.R[o]['bb']):
                        v=sum((m^x).volume() for x in S.M(o))
                        if v>.05: r[(st,o)]=max(r.get((st,o),0),round(v,2))
    print('걸쇠 각',a,r)
