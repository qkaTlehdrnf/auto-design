"""막이 s2n1d (27인치 좌표; 24인치는 x -72.5). python mk_guard_s2n1b.py <깎기 전 finger_guard.step> <x 옮김>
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
# 높이 28.5~57: 겉 꼴이 일정 (축 (597.5,-22) 둘레 r15.4, 평평한 바닥 y-6.4, 오른쪽 벽 x615.5). 혀 밑은 혀를 따라가는 1.5 갈비, 나사 구멍 둘레 살 2.5
from shapely.geometry import Point
T=[(28,613.1),(30,612.9),(33,612.5),(36,612.1),(39,611.6),(42,611.1),(45,610.6),(48,610),(51,609.4),(54,608.7),(58,607.75)]
rib=LineString([(x,z) for z,x in T]).buffer(.75,cap_style=2)
A=box(588,28.5,613,57).difference(Point(600.5,45).buffer(7.5)).difference(rib).buffer(-1.2).buffer(1.2).simplify(.03)
def deep(e):      # 겉살 2.5 안쪽의 (x,y) 꼴; e 만큼 더 부풀려 살을 검사
    q=box(588-e,-3.9-e,600,.5).union(box(598,-19-e,613+e,.5)).difference(Point(597.5,-22).buffer(17.9-e,quad_segs=64)).buffer(-.8).buffer(.8).simplify(.02)
    q=unary_union([translate(q,0,.1*k) for k in range(40)]).intersection(box(570,-30,630,.5)).simplify(.02);return max(getattr(q,'geoms',[q]),key=lambda p:p.area)
tot=0
for sg in(1,-1):
    for a in getattr(A,'geoms',[A]):
        if a.area<12: continue
        xz=cq.Workplane('XZ',origin=(0,1,0)).polyline([(x,530+sg*z) for x,z in list(a.exterior.coords)[:-1]]).close().extrude(30).val()
        c=xz.intersect(ex(list(deep(0).exterior.coords)[:-1],28*sg if sg>0 else -58,58 if sg>0 else -28))
        big=ex(list(deep(2.3).exterior.coords)[:-1],28 if sg>0 else -58,58 if sg>0 else -28).intersect(xz).intersect(cq.Workplane().box(80,40,80,centered=(True,False,True)).translate((600,-40.01,530+sg*43)).val())
        bad=big.cut(low).Volume();v=h.Volume();h=h.cut(c);tot+=v-h.Volume();print('칸',sg,[round(q,1) for q in a.bounds],'판 mm3',round(v-h.Volume()),'살 2.3 이 안 남는 mm3',round(bad,2))
print('위아래 더 판 mm3',round(tot))
for z in(-18,-6,6,18):
    for x in(592.5,606): h=h.cut(cq.Workplane().box(3,1,2.2,centered=(True,False,True)).translate((x,-1,530+z)).val())
print('결과',h.isValid(),len(h.Solids()),'부피',round(h.Volume()),'속 바깥',[[round(q,1) for q in c.bounds] for c in C],'겉까지 최소 살',[round(min(c.intersection(box(570,-30,630,-.6)).distance(LineString(k)) for k in zip(poly.exterior.coords,poly.exterior.coords[1:]) if min(k[0][1],k[1][1])<-.5),2) for c in C])
cq.exporters.export(cq.Workplane(h),O+'finger_guard27_s2n1d.step');cq.exporters.export(cq.Workplane(h),'/tmp/fgd.stl',tolerance=.03)
