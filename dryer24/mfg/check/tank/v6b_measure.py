import cadquery as cq
exec(open('/tmp/t6/d6.py').read().split('import sys')[0])
g=lambda a,b,ax: sorted((round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(T).Edges())
print('왼벽 x (y,z)',{(y,h):g((10,y,h),(60,y,h),'x') for y in(280,300,316,330,345,450,555) for h in(805,825,837)})
print('막대 앞뒤 y (x)',{x:g((x,-3,833),(x,45,833),'y') for x in(22,25,28,33,85,136,140,143,144.5)})
print('막대 위아래',{x:g((x,8,790),(x,8,850),'z') for x in(22,28,85,139,143)})
print('뿌리 뒤 y20~30',{(x,y):g((x,y,790),(x,y,850),'z') for x in(24,28,33,37,137,141) for y in(20,26,31)})
def cnt2(s,X,Y,nm):
    bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]; print(nm,len(bad),bad[::max(1,len(bad)//6)],flush=True)
hi=T.intersect(bx(0,200,42,570,792,860)); 
cnt2(hi,[21.4,22,22.8,23.6,24.4,25.2],range(44,558,16),'위 왼벽')
print('덩어리 z',{(x,y):z(T,x,y) for x in(22,24,25.5,27,29) for y in(14,18,24,29,31,34,40,44)})
print('플로트 옆',{(y,h):g((10,y,h),(60,y,h),'x') for y in(296,300,308,316,330,334) for h in(832.5,834,835.5,837,839)})
hi=T.intersect(bx(0,200,-10,42,792,860)); cnt2(hi,[21.4,22.5,24,26,27.5,29,32],range(1,42,3),'왼 앞 모서리')
lo=T.intersect(bx(0,200,-10,570,690,792)); cnt2(lo,[21.4,23,30,60,100,140],range(8,556,24),'아래')
