"""물통 6i: 숨은 받침 홈 (깊이 20, 왼벽·앞벽은 통 벽 한 겹, 오른쪽 벽은 드럼 쪽 곡면 벽과 6 띄움), 뒤 발 x22~52.5·y537~555, 인쇄 자리. 모든 시장 공통."""
import cadquery as cq,math
from cadquery import Vector as V
P='/mnt/project-files/dryer24/design/step_tank/';i=lambda n:cq.importers.importStep(P+n).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
b=i('tank_body.step');w=i('tank_water.step');H,S=20,1.8;XR,YR=106,39;k=math.tan(math.radians(1))
def poc(e,z1):      # 오른쪽·뒤 벽만 빼기 1도, 왼쪽·앞은 통 안면까지
    x0,y0=(23.1,3.3) if e==0 else (19,-3)
    q=cq.Workplane('XY',origin=(0,0,694)).polyline([(x0,y0),(XR+e,y0),(XR+e,YR+e),(x0,YR+e)]).close().workplane(offset=z1-694).polyline([(x0,y0+(0 if e else 25*k)),(XR+e-25*k,y0+(0 if e else 25*k)),(XR+e-25*k,YR+e-25*k),(x0,YR+e-25*k)]).close().loft(combine=True)
    return q.edges(cq.selectors.NearestToPointSelector((XR+e,YR+e,700))).fillet(8+e).faces('>Z').edges('>X or >Y').fillet(4+(e and .7)).val()
inn=poc(0,695+H);out=poc(S,695+H+S)
wall=b.fuse(w).intersect(out).cut(inn)      # 통 겉을 절대 넘지 않음
oldfoot=B(23.9,48.1,540.9,555.1,694,696.01)
b2=b.cut(inn).fuse(wall)
foot=cq.Workplane().add(B(22,52.5,537,555,694,696.5)).edges('|Z').fillet(1).faces('<Z').edges().fillet(.9).val()      # 몸통과 한 몸
b2=b2.fuse(foot).cut(B(24.6,50.2,540.6,556.4,697.0,697.9).intersect(w.fuse(b)).intersect(B(24.6,50.2,540.6,556.4,697.0,697.9)))
w2=w.cut(out);print('몸통',b2.isValid(),len(b2.Solids()),'살 조각',[round(s.Volume()) for s in b2.Solids()][:4])
env=b.fuse(w);print('6f 겉 밖으로 나온 mm3',round(b2.cut(env).cut(B(0,200,530,560,690,697)).Volume(),2),'드럼 쪽',round(b2.intersect(cq.Solid.makeCylinder(247.0,48,V(300,0,530),V(0,1,0))).Volume(),1),'물 mL',round((w2.Volume()-w.Volume())/1e3,1))
# 인쇄 자리 (두께 0.05): 150 mm 줄 (짙은 회색, 윗면 + 두 옆면), 미국 표시 자리 (검은 띠 앞면, 손잡이 구멍 아래)
bb=b.BoundingBox();m=[B(22,143,148.5,151.5,842,842.05)]
for x in(20.0,145.0): m.append(B(x-.1,x+1.1,148.5,151.5,800,835).cut(b))
bd=i('band_drawer.step');print('띠 앞면에서 구멍 아래까지',[round(q,1) for q in(lambda c:(c.BoundingBox().zmin,c.BoundingBox().zmax))(max(bd.intersect(B(80,80.5,-4,1,700,815)).Solids(),key=lambda s:s.Volume()))])
for n,s in(('body',b2),('water',w2)): cq.exporters.export(cq.Workplane(s),P+f'tank_{n}_6i.step')

for x in(40,60,80,100): print('x',x,'앞벽 (높이: y 시작~끝)',[(z,[(round(q.BoundingBox().ymin,2),round(q.BoundingBox().ymax,2)) for q in sorted(b2.intersect(B(x,x+.1,-1,20,z,z+.1)).Solids(),key=lambda q:q.BoundingBox().ymin)][:1]) for z in(695.2,700,708,714)])
for x,y in((30,546),(45,546),(30,538.5),(51,546)): print('발 자리',x,y,[(round(q.BoundingBox().zmin,2),round(q.BoundingBox().zmax,2)) for q in b2.intersect(B(x,x+.1,y,y+.1,690,710)).Solids()])
