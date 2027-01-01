# 고압 묶음과 모듈 틀 (일반 PP) 의 거리: CAD
import cadquery as cq
P='/mnt/project-files/dryer24/hp10/out/parts/'; L=lambda n:cq.importers.importStep(P+n+'.step').val(); V=cq.Vector
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
m,h,c=L('hp_module_lower'),L('harness_drive'),L('harness_drive_cover')
print('묶음-모듈',round(h.distance(m),2),'묶음-덮개',round(h.distance(c),2))
import OCP.BRepExtrema as X
d=X.BRepExtrema_DistShapeShape(h.wrapped,m.wrapped)
for i in range(1,min(d.NbSolution(),6)+1): a,b=d.PointOnShape1(i),d.PointOnShape2(i); print([round(q,1) for q in(a.X(),a.Y(),a.Z(),b.X(),b.Y(),b.Z())])
for n,x0,x1 in(('왼 벽 둘레',120,158),('가운데',158,450),('오른 벽 둘레',448,460),('벽 오른쪽',460,600)):
    q=h.intersect(B(x0,x1,-5,60,20,140)); mm=m.intersect(B(x0-10,x1+10,-5,60,20,140))
    if q.Volume()>1 and mm.Volume()>1: print(n,round(q.distance(mm),2))
for dz in(0,1,1.5,2): print('묶음을',dz,'내리면 모듈',round(h.moved(cq.Location(V(0,0,-dz))).distance(m),2),'덮개',round(h.moved(cq.Location(V(0,0,-dz))).distance(c),2))
import glob,os,trimesh
for f in glob.glob(P+'*.stl'):
    b=trimesh.load(f).bounds;n=os.path.basename(f)[:-4]
    if n!='harness_drive' and b[0][0]<592 and b[1][0]>125 and b[0][1]<28 and b[1][1]>18 and b[0][2]<33 and b[1][2]>20:
        try:s=L(n);print('밑',n,round(h.intersect(B(140,580,0,40,0,60)).distance(s),2))
        except Exception as e:print(n,b.round(1).tolist())
