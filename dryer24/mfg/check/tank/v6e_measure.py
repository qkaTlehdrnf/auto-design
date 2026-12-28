import cadquery as cq
exec(open('/tmp/t6/d6.py').read().split('import sys')[0])
g=lambda a,b,ax: sorted((round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(T).Edges())
def cnt2(s,X,Y,nm):
    bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]; print(nm,len(bad),bad[::max(1,len(bad)//6)],flush=True)
hi=T.intersect(bx(0,200,-10,570,792,860)); lo=T.intersect(bx(0,200,-10,570,690,792)); V=cq.Vector
cnt2(hi,[21.4,22.5,24,26,27.5,29,30.5,33],range(17,62,3),'위 왼 앞'); cnt2(hi,[136,138,139.5,141,143,144.6],range(17,62,3),'위 오른 앞'); cnt2(hi,range(36,134,12),range(17,62,3),'위 가운데 앞')
cnt2(hi,[21.4,22.8,24.4,25.2],range(62,558,16),'위 왼벽'); cnt2(lo,[21.4,23,30,60,100,140],range(8,556,24),'아래'); cnt2(hi,range(40,140,14),range(66,556,28),'위 안쪽')
G=cq.importers.importStep('/tmp/t6/tank_grip_liner.step').val(); print('판 겹침',G.intersect(T).Volume())
print('오른쪽 틈',{(y,h):g((110,y,h),(160,y,h),'x') for y in(32,36,40,42) for h in(800,815,824,827,832,838)})
bd=cq.importers.importStep('/tmp/t6/band_drawer.step').val(); print('띠 겹침',bd.intersect(T).Volume(),G.intersect(bd).Volume())

print('오른끝',{(x,y):z(hi,x,y) for x in(126,130,134,137.5,139.6,141,142.3,143.7) for y in(14,18,24,31,38,44,48,53,58)})
print('게이트',z(T,26,44),z(T,42,400),z(T,46.5,400),z(T,49,400))
print('폭 y44 z838',g((60,44,838),(160,44,838),'x'),'z841',g((60,44,841),(160,44,841),'x'))