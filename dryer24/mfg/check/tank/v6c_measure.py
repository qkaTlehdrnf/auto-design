import cadquery as cq
exec(open('/tmp/t6/d6.py').read().split('import sys')[0])
g=lambda a,b,ax: sorted((round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(T).Edges())
def cnt2(s,X,Y,nm):
    bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]; print(nm,len(bad),bad[::max(1,len(bad)//6)],flush=True)
hi=T.intersect(bx(0,200,-10,570,792,860)); lo=T.intersect(bx(0,200,-10,570,690,792)); V=cq.Vector
print('천장 z',{(x,y):z(hi,x,y) for x in(22,23.5,25.5,27.5,29) for y in(20,31,38,45,48,52,56,60)})
print('홈 벽 x',{(y,h):g((10,y,h),(60,y,h),'x') for y in(20,30,38,44,47) for h in(805,820,825,828,834,840)})
print('오른쪽 x',{(y,h):g((110,y,h),(160,y,h),'x') for y in(20,30,38,44,47) for h in(805,820,825,828,834,840)})
print('홈 뒤벽 y',{(x,h):g((x,34,h),(x,60,h),'y') for x in(33,36,60,85,130,135) for h in(805,825,840)})
cnt2(hi,[21.4,22.5,24,26,27.5,29,30.5,33],range(17,62,3),'위 왼 앞'); cnt2(hi,[136,138,139.5,141,143,144.6],range(17,62,3),'위 오른 앞'); cnt2(hi,range(36,134,12),range(17,62,3),'위 가운데 앞')
cnt2(hi,[21.4,22.8,24.4,25.2],range(62,558,16),'위 왼벽'); cnt2(lo,[21.4,23,30,60,100,140],range(8,556,24),'아래'); cnt2(hi,range(40,140,14),range(66,556,28),'위 안쪽')
G=cq.importers.importStep('/tmp/t6/tank_grip_liner.step').val(); print('판 겹침',G.intersect(T).Volume())
fp=cq.importers.importStep('/mnt/project-files/dryer24/design/step_d2_hp10/front_panel.step').val()
print('앞판 z',{x:sorted((round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(V(x,.4,40),V(x,.4,120)).intersect(fp).Edges()) for x in(500,506,512,518,524,530,536,542,548,556)})
