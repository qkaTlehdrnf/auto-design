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
import trimesh,numpy as np
P='/mnt/project-files/dryer24/hp10/out/parts/'
m=trimesh.load(P+'harness_ui.stl'); 
for s in m.split(only_watertight=False): print('하네스',s.bounds.round(0).tolist())
v=m.vertices; q=v[(v[:,0]>60)&(v[:,0]<250)]; print('가로 z',q.min(0).round(),q.max(0).round())
S=lambda n: cq.importers.importStep(P+n+'.step').val()
tp=S('top_panel'); L=lambda s,a,b,ax: sorted((round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(s).Edges())
print('윗판 앞턱 z',{x:L(tp,(x,.4,820),(x,.4,855),'z') for x in(10,17,19,60,146,148,155,300)}); print('덧쇠',{y:L(tp,(80,y,820),(80,y,855),'z') for y in(5,10,16,30,44,60)})
h=S('tank_housing'); print('지붕',{(x,y):L(h,(x,y,800),(x,y,850),'z') for x in(42,100) for y in(62,100,300,308)})
