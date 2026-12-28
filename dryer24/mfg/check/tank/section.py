import cadquery as cq,glob
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep('/tmp/tk/'+n+'.step').solids().vals())
S={n:L(n) for n in('tank_body','tank_cap','tank_front','grip_liner','hp_tank_housing','hp_hose_fill','hp_tank_float','hp_tank_float_cage','hp_water_tank')}
def iv(s,a,b,ax): return [(round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(s).Edges()]
T=S['tank_body']
print('z 방향 (x,y)'); 
for x,y in((40,100),(85,100),(120,100),(85,300),(85,440),(80,440),(112,500),(112,470),(112,530),(85,20),(85,3),(130,300),(35,307)): print((x,y),iv(T,(x,y,640),(x,y,860),'z'),'캡',iv(S['tank_cap'],(x,y,640),(x,y,860),'z'),'하우징',iv(S['hp_tank_housing'],(x,y,620),(x,y,860),'z'))
print('x 방향'); 
for y,z in((100,680),(100,740),(100,800),(300,740),(500,740),(20,740),(500,812)): print((y,z),iv(T,(10,y,z),(170,y,z),'x'))
print('y 방향'); 
for x,z in((60,700),(60,790),(60,815),(100,815),(85,828)): print((x,z),iv(T,(x,-10,z),(x,560,z),'y'))
N=list(S)
for i,a in enumerate(N):
    for b in N[i+1:]:
        if 'hp_water_tank' in(a,b): continue
        A,B=S[a].BoundingBox(),S[b].BoundingBox()
        v=S[a].intersect(S[b]).Volume()
        if v>.3: print('겹침',a,b,round(v,1))
# 서랍 앞으로 빼기: 몸통+캡 대 하우징, 채움 호스
for t in(.5,3,10,30,60,120,200,300,420):
    r={}
    for a in('tank_body','tank_cap'):
        m=S[a].moved(cq.Location(cq.Vector(0,-t,0)))
        for b in('hp_tank_housing','hp_hose_fill'):
            v=m.intersect(S[b]).Volume()
            if v>.3: r[a,b]=round(v,1)
    print('빼기',t,r)
