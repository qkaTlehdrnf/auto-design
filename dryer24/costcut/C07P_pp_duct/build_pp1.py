"""C07-P: 지금 PP 덕트에서 목 앞벽만 열어 한 덩이 사출로 (칸막이 강판이 그 자리를 막음)"""
import cadquery as cq,sys
V=cq.Vector
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(f"{sys.argv[1]}/{n}.step").vals())
d=L("rear_duct"); v0=d.Volume()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
b=B(302.1,440.9,585,592,250,331)          # 목 앞벽을 모두 엶 (걸림 없음)
n=d.cut(b).fuse(B(288,302,586,589,253,300).cut(B(287,303,585,590,290,301))).fuse(B(441,455,586,589,253,345).cut(cq.Solid.makeCylinder(258,10,V(300,583,538),V(0,1,0)))).clean()   # 목 양옆에 누를 날개 14 mm
fan=L("fan_housing_rear"); tab=B(303,440,587,590,250,263)     # 아래 틈은 송풍기 집에 세운 턱이 막음 (칸막이와 스펀지 1 mm)
fan2=fan.fuse(tab).clean(); print("송풍기 집 덩이",len(fan2.Solids()),"턱과 덕트 겹침",round(sum(k.Volume() for k in tab.intersect(n).Solids()),1))
cq.exporters.export(cq.Workplane(obj=fan2),sys.argv[2]+"/fan_housing_rear_tab.step")
print("cm3",round(v0/1000),round(n.Volume()/1000),"덩이",len(n.Solids()))
bh=L("rear_bulkhead"); g=b.intersect(bh); print("칸막이 겹침",round(sum(s.Volume() for s in g.Solids())))
# 칸막이가 창 앞을 다 막는지: y585.5 에서 창 크기 조각과 겹친 넓이
w=cq.Solid.makeBox(139,1.2,72,V(302,584.8,258)).cut(cq.Solid.makeCylinder(258,10,V(300,580,538),V(0,1,0))); q=w.intersect(bh); print("창 앞 강판 덮임 %",round(100*sum(s.Volume() for s in q.Solids())/w.Volume()))
# 앞뒤 (y) 빼기 걸림: 앞에서 보아 살 뒤에 다시 살이 있는 자리
import numpy as np,trimesh
cq.exporters.export(cq.Workplane(obj=n),sys.argv[2]+"/rear_duct_pp1.step");cq.exporters.export(cq.Workplane(obj=n),sys.argv[2]+"/rear_duct_pp1.stl",tolerance=.3,angularTolerance=.2)
m=trimesh.load(sys.argv[2]+"/rear_duct_pp1.stl");X,Z=np.meshgrid(np.arange(22.3,580,6),np.arange(254.3,818,6));o=np.c_[X.ravel(),np.full(X.size,500.),Z.ravel()]
_,ray,_=m.ray.intersects_location(o,np.tile([0,1.,0],(len(o),1)),multiple_hits=True)
c=np.bincount(ray,minlength=len(o));bad=c>2;print("걸림 점",bad.sum(),"/",(c>0).sum(),sorted({(int(a[0]),int(a[2])) for a in o[bad]})[::max(1,int(bad.sum())//14)])
