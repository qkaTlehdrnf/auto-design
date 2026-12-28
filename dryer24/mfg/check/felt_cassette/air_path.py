# 린트 하우징 아래 단면, 송풍기 출구 확산부, 송풍기 집·덕트 둘레 틈을 CAD 에서 잰다
import trimesh,glob,os,numpy as np,cadquery as cq,fcl
P='/mnt/project-files/dryer24/hp10/out/parts/'; Q=285/3600; rho=1.12
S=lambda n:cq.importers.importStep(P+n+'.step').val()
def free(n,z,x0,x1,y0,y1):
    s=S(n); b=cq.Workplane('XY').box(x1-x0,y1-y0,1,centered=False).translate((x0,y0,z)).val(); return b.cut(s)
for z in(253,256,260,264,270):
    v=free('lint_housing',z,135,465,58.6,91); L=sorted(v.Solids(),key=lambda s:-s.Volume())[0]; A=L.Volume()*1e-6
    f=S('lint_filter').intersect(cq.Workplane('XY').box(330,40,1,centered=False).translate((135,55,z)).val()).Volume(); b=L.BoundingBox()
    print('린트 하우징 z',z,'면적 cm2',round(A*1e4,1),[round(q,1) for q in(b.xmin,b.xmax,b.ymin,b.ymax)],'속도',round(Q/A,1),'동압',round(rho/2*(Q/A)**2),'필터가 막는 mm2',round(f))
for n in('hp_module_upper','plinth_filter_cassette','hp_module_lower'):
    s=S(n)
    for z in(250,246,242,238,230):
        v=free(n,z,160,440,14,139)
        b=sorted(v.Solids(),key=lambda s:-s.Volume())[:2]; print(n,z,[(round(q.Volume()/100,1),[round(w) for w in(q.BoundingBox().xmin,q.BoundingBox().xmax,q.BoundingBox().ymin,q.BoundingBox().ymax)]) for q in b])
s=S('fan_housing_rear')
for z in(150,175,200,225,248):
    print('송풍기 출구 z',z,'x',[(round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1)) for e in cq.Edge.makeLine(cq.Vector(300,600,z),cq.Vector(460,600,z)).intersect(s).Edges()])
