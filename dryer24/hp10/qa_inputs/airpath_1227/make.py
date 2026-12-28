# QA OpenFOAM 용: 지금 모양과 고친 모양 (보풀 필터 하우징 출구 넓힘, 송풍기 집 날개 2장). 단위 mm, 전체 CAD 좌표
import cadquery as cq,math,json,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/'; O='/root/mfg/check/airpath_cfd/'; L=lambda n:cq.importers.importStep(P+n+'.step').val(); V=cq.Vector
lh=L('lint_housing'); fr=L('fan_housing_rear')
# 1) 뒷벽 안면을 z263 부터 뒤로 벌림: y83.5 -> 88.5 (z251), 벽 2.5 남김
w=cq.Workplane('YZ',origin=(152.5,0,0)).polyline([(83.4,263),(83.5,263),(88.5,252.4),(88.5,250),(83.4,250)]).close().extrude(295).val()
lh2=lh.cut(w).clean()
# 2) 날개 2장: 목 위 z165~247, 벌어지는 폭을 셋으로. 끝 살 1.7 (앞판 쪽) -> 뿌리 3.2 (18시 고침, 최소 1.5 지킴), 앞 끝 둥글게
W=lambda z:43.6+.784*(z-150); X0=318
def vane(f):
    def poly(t,y):
        p=lambda z,s:(X0+f*W(z)+s*t/2,z)
        n=[p(z,1) for z in(166,190,220,247)]+[p(z,-1) for z in(247,220,190,166)]
        a=(X0+f*W(165),166-t/2)
        return cq.Wire.assembleEdges([cq.Edge.makeLine(V(q[0],y,q[1]),V(r[0],y,r[1])) for q,r in zip(n[:-1],n[1:])]+[cq.Edge.makeThreePointArc(V(n[-1][0],y,n[-1][1]),V(a[0],y,a[1]),V(n[0][0],y,n[0][1]))])
    return cq.Solid.makeLoft([poly(3.2,640.2),poly(1.7,556.5)],True)
vs=[vane(1/3),vane(2/3)]; fr2=fr
for v in vs: fr2=fr2.fuse(v)
fr2=fr2.clean()
def ex(s,n):
    cq.exporters.export(cq.Workplane().add(s),O+n+'.step'); cq.exporters.export(cq.Workplane().add(s),O+n+'.stl',tolerance=.05,angularTolerance=.1)
    m=trimesh.load(O+n+'.stl'); print(n,'물샘 없음',m.is_watertight,'덩어리',len(s.Solids()),'부피',round(s.Volume()/1000,2),'STL',round(m.volume/1000,2),m.bounds.round(1).tolist())
ex(lh,'lint_housing_now'); ex(lh2,'lint_housing_flare'); ex(fr,'fan_housing_rear_now'); ex(fr2,'fan_housing_rear_vane2')
for v in vs:
    for n in('fan_impeller_FC170x80','fan_housing_front','fan_motor_inner','rear_duct'): 
        s=L(n); print('날개-',n,'겹침',round(v.intersect(s).Volume(),2),'거리',round(v.distance(s),1))
print('날개 사이',round(vs[0].distance(vs[1]),1),'벽까지',[round(v.distance(fr.intersect(cq.Workplane('XY').box(200,70,75,centered=False).translate((300,560,168)).val())),1) for v in vs])
for z in(262,258,254,253.2):
    e=cq.Edge.makeLine(V(300,60,z),V(300,95,z)).intersect(lh2).Edges(); b=[(round(q.BoundingBox().ymin,1),round(q.BoundingBox().ymax,1)) for q in e]; print('하우징 z',z,b,'틈',round(b[1][0]-b[0][1],1))
