import cadquery as cq,glob,sys
src=open('/tmp/t6/d6.py').read().split('import sys')[0]
F=[f for f in glob.glob('/mnt/project-files/dryer24/design/step_tank/cand_6f/*.step') if 'body' in f] or glob.glob('/mnt/project-files/dryer24/design/step_tank/cand_6f/*.step')
print(F); exec(src.replace("'/tmp/t6/tank_body.step'","F[0]"))
def cnt2(s,X,Y,nm):
    bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]; print(nm,len(bad),bad[::max(1,len(bad)//6)],flush=True)
b=T.BoundingBox(); print(T.isValid(),len(T.Solids()),T.Volume()/1e3,b.ymax)
gy=lambda x,h:[(round(e.BoundingBox().ymin,2),round(e.BoundingBox().ymax,2)) for e in cq.Edge.makeLine(cq.Vector(x,540,h),cq.Vector(x,565,h)).intersect(T).Edges()]
for x in(62,82,102): print(x,{h:gy(x,h) for h in(700,740,765,768,772,776,780,784,787,790,794,800)})
gx=lambda y,h:[(round(e.BoundingBox().xmin,2),round(e.BoundingBox().xmax,2)) for e in cq.Edge.makeLine(cq.Vector(15,y,h),cq.Vector(35,y,h)).intersect(T).Edges()]
print('왼벽 골',{h:gx(142,h) for h in(740,768,776,784,788)})
hi=T.intersect(bx(0,200,-10,570,792,860)); lo=T.intersect(bx(0,200,-10,570,690,792))
Y=[553+.4*k for k in range(18)]
cnt2(lo,range(24,144,6),Y,'아래 뒤벽'); cnt2(hi,range(24,144,6),Y,'위 뒤벽'); cnt2(lo,[21.4,22,22.8,23.6,24.4,25.2],range(8,556,14),'아래 왼벽'); cnt2(lo,range(30,144,14),range(8,552,28),'아래 안쪽')
A=cq.importers.importStep('/tmp/t6/tank_body.step').val(); print('6e 셋째 오목',[(round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(cq.Vector(139,46,820),cq.Vector(139,46,850)).intersect(A).Edges()])
for f in('/mnt/project-files/dryer24/design/step_tank/top_panel_notch.step','/mnt/project-files/dryer24/hp10/out/parts/top_panel.step'):
    P=cq.importers.importStep(f).val(); print(f[-22:],[(round(e.BoundingBox().zmin,2),round(e.BoundingBox().zmax,2)) for e in cq.Edge.makeLine(cq.Vector(80,30,820),cq.Vector(80,30,860)).intersect(P).Edges()],[(round(e.BoundingBox().zmin,2),round(e.BoundingBox().zmax,2)) for e in cq.Edge.makeLine(cq.Vector(80,.4,820),cq.Vector(80,.4,860)).intersect(P).Edges()])
