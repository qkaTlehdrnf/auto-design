"""막이 s2n1b (27인치 좌표; 24인치는 x -72.5). python mk_guard_s2n1b.py <깎기 전 finger_guard.step> <x 옮김>
가운데 높이 ±29.5: 경사면 2, 코 1.2 낮춤, 사이는 곧은 비탈. 뒷면 (y0) 에서 속을 팜: 겉살 2.5, 갈비 1.5 넷."""
import cadquery as cq,sys
from cadquery import Vector as V
from shapely.geometry import LineString,Polygon,box
from shapely.ops import polygonize,unary_union
O='/mnt/project-files/dryer24/design/hinge10_pinch/';H=29.5
g=cq.importers.importStep(sys.argv[1]).val().translate(V(float(sys.argv[2]),0,0));print('원본 부피 (53644 근처라야 함)',round(g.Volume()))
ex=lambda pts,z0,z1:cq.Workplane('XY',origin=(0,0,530+z0)).polyline(pts).close().extrude(z1-z0).val()
P=[(580,-30),(580,-4.4),(586.2,-4.4),(588.2,-10),(591,-11.1),(593.9,-14.3),(594.3,-14.6),(594.75,-14.6),(594.75,-30)]
low=g.cut(ex(P,-H,H));print('낮춤',low.isValid(),len(low.Solids()),round(g.Volume()-low.Volume()))
s=low.intersect(cq.Face.makePlane(80,60,V(600,-10,530),V(0,0,1)))
poly=max(polygonize(unary_union([LineString([(round(v.x,3),round(v.y,3)) for v in(q.positionAt(t/16) for t in range(17))]) for f in s.Faces() for q in f.Edges()])),key=lambda p:p.area)
from shapely.affinity import translate
c0=poly.buffer(-2.5,join_style=2).buffer(-.9,join_style=1).buffer(.9).simplify(.03);C=[]
for c in getattr(c0,'geoms',[c0]):      # 뒤 (+y) 로 곧게 빠지게 위로 쓸어 올림 → 걸리는 턱 없음
    if c.area<6: continue
    c=unary_union([translate(c,0,.05*k) for k in range(int((.5-c.bounds[1])/.05)+1)]).intersection(box(570,-30,630,.5)).simplify(.03);C.append(c)
zs=[-27,-18.75],[-17.25,-6.75],[-5.25,5.25],[6.75,17.25],[18.75,27]
h=low
for c in C:
    for z0,z1 in zs: h=h.cut(ex(list(c.exterior.coords)[:-1],z0,z1))
print('결과',h.isValid(),len(h.Solids()),'부피',round(h.Volume()),'속 바깥',[[round(q,1) for q in c.bounds] for c in C],'겉까지 최소 살',[round(min(c.intersection(box(570,-30,630,-.6)).distance(LineString(k)) for k in zip(poly.exterior.coords,poly.exterior.coords[1:]) if min(k[0][1],k[1][1])<-.5),2) for c in C])
cq.exporters.export(cq.Workplane(h),O+'finger_guard27_s2n1b.step');cq.exporters.export(cq.Workplane(h),'/tmp/fgb.stl',tolerance=.03)
