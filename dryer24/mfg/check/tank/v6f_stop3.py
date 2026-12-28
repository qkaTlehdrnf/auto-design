# 고친 모양: 앞 조각 (-25.5~-20도) 의 위를 z837.8 까지 올려 목에 붙임. 층 수와 옆 틈, 걸리는 넓이
exec(open('/root/mfg/check/tank/v6f_stop2.py').read().split("tab=b.cut(a)")[0])
fx=b.fuse(sct(16.35,20,-25.5,-20,T-8.4,T-4.2)); V=cq.Vector
print('더해지는 부피',round(fx.Volume()-b.Volume(),2))
lay=lambda s,x,y:len([1 for e in cq.Edge.makeLine(V(x,y,820),V(x,y,850)).intersect(s).Edges()])
for nm,s in(('6e',a),('6f',b),('고친 것',fx)):
    bad=[]
    for ad in range(-32,-8,1):
        for r in(16.5,16.9,17.4,18,19,19.8,20.6):
            x=CX+r*math.cos(math.radians(ad+.3)); y=CY+r*math.sin(math.radians(ad+.3))
            if lay(s,x,y)>1: bad.append((ad,r))
    print(nm,'층 둘 이상인 점',len(bad),bad[:4],flush=True)
tab=sct(16.35,20,-25.5,-13.5,T-8.4,T-6.1)
slab=a.intersect(cq.Workplane('XY').box(66,66,2.2,centered=(True,True,False)).translate((CX,CY,833.65)).val())
print('턱에서 가장 가까운 벽',round(tab.distance(slab),1) if slab.Volume()>.01 else '35 mm 안에 없음')
i=L('tank_float_insert.step')
for g in(-2,93):
    v=fx.intersect(i.rotate(V(CX,CY,0),V(CX,CY,1),g)); print(g,'겹친 조각',[[round(k,1) for k in(q.BoundingBox().zmin,q.BoundingBox().zmax)]+[round(q.Volume(),2),'반지름',round(min(math.hypot(w.X-CX,w.Y-CY) for w in q.Vertices()),2),round(max(math.hypot(w.X-CX,w.Y-CY) for w in q.Vertices()),2)] for q in v.Solids()])
print('6f 단독 회전 확인',[g for g in range(-1,92,3) if fx.intersect(i.rotate(V(CX,CY,0),V(CX,CY,1),g)).Volume()>.02])
