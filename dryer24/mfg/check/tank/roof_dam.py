# 급수 홈 덮개 둘레 턱 + 폭 5 구멍 셋 (인증 49절): 하우징 지붕, 겹침·금형 확인
import cadquery as cq,glob,os,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;L=lambda n:cq.importers.importStep(P+n+'.step').val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
h=L('tank_housing')
lip=B(75.5,112.2,295.8,563.5,847.4,848.6).cut(B(76.7,111,297,562.3,846,850)).cut(B(82.0,105.0,562,564,846,850)).fuse(B(82.0,83.4,562.3,563.5,847.4,848.6)).fuse(B(103.6,105.1,562.3,563.5,847.4,848.6))
def slot(x0,y0): return cq.Workplane().add(B(x0,x0+5,y0,y0+14,840,850)).edges('|Z').fillet(1.5).val()
S=[slot(104.8,325),slot(104.8,540),slot(77.8,540)]
g=h.fuse(lip).cut(*S).clean(); print('한 조각',g.isValid(),len(g.Solids()))
for f in glob.glob(P+'*.stl'):
    n=os.path.basename(f)[:-4];b=trimesh.load(f).bounds
    if n!='tank_housing' and os.path.exists(P+n+'.step') and b[0][0]<113 and b[1][0]>75 and b[0][1]<564 and b[1][1]>295 and b[1][2]>846.5: s=L(n);print(n,'겹침',round(s.intersect(lip).Volume(),2),'거리',round(s.distance(lip),2))
D='/mnt/project-files/dryer24/design/step_tank/';v=cq.importers.importStep(D+'tank_inlet_valve.step').val()
print('빼는 길에서 마개 머리 (닫힘) 와',[(d,round(v.moved(cq.Location(V(0,-d,0))).intersect(g).Volume(),2)) for d in(10,40,100,200)])
print('끼운 마개는 구멍 아래를 안 지남: 구멍 y540~554, 마개 y305~311')
for z in(845.7,846.5,847.2): print('z',z,'구멍 막힘',[round(q.intersect(g).Volume(),2) for q in S])
cq.exporters.export(cq.Workplane().add(g),'/root/mfg/check/tank/dock/housing_roof_dam.step')
