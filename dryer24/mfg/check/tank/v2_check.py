import cadquery as cq,math
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep('/tmp/t2/'+n+'.step').solids().vals())
N=['tank_body','tank_front','tank_lid','tank_cap','tank_float_insert','tank_float_disc','tank_grip_liner']
S={n:L(n) for n in N}
for i,a in enumerate(N):
    for b in N[:i]:
        v=S[a].intersect(S[b]).Volume()
        if v>.05: print('겹침',a,b,round(v,1))
def iv(s,a,b,ax): return [(round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(s).Edges()]
z=lambda n,x,y: iv(S[n],(x,y,680),(x,y,850),'z')
print('플로트 통',{(x,308):(z('tank_float_insert',x,308),z('tank_float_disc',x,308),z('tank_body',x,308)) for x in(25,27,30,42,50)})
def path(a,v,ts,o):
    r=[]
    for t in ts:
        w=S[a].moved(cq.Location(cq.Vector(*[q*t for q in v]))).intersect(S[o]).Volume(); r.append((t,round(w,1)))
    return r
print('플로트를 통 아래로 빼기',path('tank_float_disc',(0,0,-1),(3,8,15),'tank_float_insert'),'위로',path('tank_float_disc',(0,0,1),(5,12.7,15,20),'tank_float_insert'))
print('플로트 통을 위로 빼기',path('tank_float_insert',(0,0,1),(.5,3,15),'tank_body'))
for n in('tank_lid','tank_cap','tank_grip_liner'): print(n,'빼기',path(n,(0,0,1) if n!='tank_grip_liner' else (0,-1,0),(.5,2,5,10),'tank_body'))
print('줄 자리',z('tank_body',88,472),z('tank_cap',88,472))
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
T=S['tank_body']
# 나눔면 후보: 아래 통 (코어 위로), 위 뚜껑 (코어 아래로). z 구간 수로 언더컷
for zs in(799,803):
    lo=T.intersect(bx(0,200,0,570,690,zs)); hi=T.intersect(bx(0,200,0,570,zs,840)); bl=[];bh=[]
    for y in(8,20,33,40,47,52,100,146,180,230,300,400,472,500,520,531,533,540,550,557):
        for x in range(25,145,5):
            f=lambda s:iv(s,(x,y,680),(x,y,850),'z')
            m=lambda r:[k for k in sorted(r)]
            def cnt(r):
                r=m(r); n=0; e=None
                for a,b in r:
                    if e is None or a>e+.15: n+=1
                    e=b if e is None else max(e,b)
                return n
            if cnt(f(lo))>1: bl.append((x,y))
            if cnt(f(hi))>1: bh.append((x,y,m(f(hi))))
    print('나눔면',zs,'아래 여러 겹',len(bl),bl[:5],'위 여러 겹',len(bh),bh[::max(1,len(bh)//8)])
sec=T.intersect(bx(0,200,0,570,798.9,799.1)); print('이음 단면 넓이 mm2',round(sec.Volume()/.2),[ [round(v,1) for v in(q.BoundingBox().xmin,q.BoundingBox().xmax,q.BoundingBox().ymin,q.BoundingBox().ymax)] for q in sec.Solids()])
