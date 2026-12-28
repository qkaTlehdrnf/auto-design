import cadquery as cq,math
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep('/tmp/tk/'+n+'.step').solids().vals())
T,G,F,Cp=L('tank_body'),L('grip_liner'),L('tank_front'),L('tank_cap')
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
for q in T.intersect(G).Solids(): print('안감 겹침',bb(q),round(q.Volume(),1))
bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def iv(s,a,b,ax): return [(round(getattr(e.BoundingBox(),ax+'min'),2),round(getattr(e.BoundingBox(),ax+'max'),2)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(s).Edges()]
print('마개 줄 고정 자리 z',iv(T,(112,478,800),(112,478,840),'z'),'마개',iv(Cp,(112,478,800),(112,478,840),'z')); print('마개 옆 틈 x',iv(T,(80,512,820),(145,512,820),'x'),iv(Cp,(80,512,820),(145,512,820),'x'),'머리',iv(T,(80,512,824.5),(145,512,824.5),'x'),iv(Cp,(80,512,824.5),(145,512,824.5),'x'))
print('물 구멍 x',iv(T,(60,298,819),(130,298,819),'x'),'접시',iv(T,(60,298,822),(130,298,822),'x'))
print('마개-하우징',round(Cp.distance(L('hp_tank_housing')),2),'몸통-하우징',round(T.distance(L('hp_tank_housing')),2),'몸통-플로트 통',round(T.distance(L('hp_tank_float_cage')),2))
# 위로 빼기 언더컷: 아래 통 (z<818) 의 단면이 위로 갈수록 넓어지는지 x,y 격자에서 살 구간 수
bad=0;n=0
TL=T.intersect(bx(0,200,-5,560,600,817))
for y in(10,30,45,60,120,298,400,512,540):
    for x in range(23,146,4):
        r=iv(TL,(x,y,640),(x,y,820),'z'); n+=1
        if len(r)>1: bad+=1; print('여러 겹',x,y,r)
print('검사',n,'여러 겹',bad)
