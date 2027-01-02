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
# 인쇄 자리 (두께 0.05): 140 mm 줄 (짙은 회색, 윗면 + 두 옆면), 미국 표시 자리 (검은 띠 앞면, 손잡이 구멍 아래)
bb=b.BoundingBox();m=[B(22,143,138.5,141.5,842,842.05)]
for x in(20.0,145.0): m.append(B(x-.1,x+1.1,138.5,141.5,800,835).cut(b))
bd=i('band_drawer.step');print('띠 앞면에서 구멍 아래까지',[round(q,1) for q in(lambda c:(c.BoundingBox().zmin,c.BoundingBox().zmax))(max(bd.intersect(B(80,80.5,-4,1,700,815)).Solids(),key=lambda s:s.Volume()))])
for n,s in(('body',b2),('water',w2)): cq.exporters.export(cq.Workplane(s),P+f'tank_{n}_6i.step')

for x in(40,60,80,100): print('x',x,'앞벽 (높이: y 시작~끝)',[(z,[(round(q.BoundingBox().ymin,2),round(q.BoundingBox().ymax,2)) for q in sorted(b2.intersect(B(x,x+.1,-1,20,z,z+.1)).Solids(),key=lambda q:q.BoundingBox().ymin)][:1]) for z in(695.2,700,708,714)])
for x,y in((30,546),(45,546),(30,538.5),(51,546)): print('발 자리',x,y,[(round(q.BoundingBox().zmin,2),round(q.BoundingBox().zmax,2)) for q in b2.intersect(B(x,x+.1,y,y+.1,690,710)).Solids()])

# 6j (2027-01-02): 멈춤 홈 뒤 끝 y254 -> 255.5 (혹이 1.5 뒤로 가서, 빼는 거리 190 유지). 뒤 벽도 같은 만큼 옮김
T=lambda s,d:s.moved(cq.Location(V(0,d,0)))
R=B(25,48,254,257.35,690,701)
pc=T(b2.intersect(B(25,48,252.5,254,690,701)),1.5).fuse(T(b2.intersect(B(25,48,254,255.85,690,701)),1.5))
b3=b2.cut(R).fuse(pc).clean();al=b2.fuse(w2).fuse(B(30,42,250,256,694.99,698.5)).intersect(R);w3=w2.cut(R).fuse(al.cut(pc).cut(B(30,42,250,255.5,690,698))).clean()
print('6j',b3.isValid(),len(b3.Solids()),'물',w3.isValid(),len(w3.Solids()),'통 mm3',round(b3.Volume()-b2.Volume(),1),'물 mm3',round(w3.Volume()-w2.Volume(),1),'겹침',round(b3.intersect(w3).Volume(),2))
for y in(253,255.3,255.7,257.2,257.5): print(y,[(x,[(round(q.BoundingBox().zmin,2),round(q.BoundingBox().zmax,2)) for q in b3.intersect(B(x,x+.02,y,y+.02,690,705)).Solids()]) for x in(29.5,37,45)])
h=B(33,41,63.2,65.5,692.5,695.5)
for d in(188,189.9,190.1): print('뺀 거리',d,'혹 겹침',round(T(b3,-d).intersect(h).Volume(),2))
w3=max(w3.Solids(),key=lambda s:s.Volume())      # 0.1 mm3 부스러기 버림
for n,s in(('body',b3),('water',w3)): cq.exporters.export(cq.Workplane(s),P+f'tank_{n}_6j.step')

# 6k (발에 혹 길을 비움) 는 거둠: 넘침 골 위에서 사이 살 x34~37 이 받칠 발이 없어져 약 5도 기욺 (생산기술)
# 6l (2027-01-02, 30도 비탈. 45도 예비판 6m 은 541.9 와 1/1.0 으로 바꾸면 됨, v6m_spare/): 발 앞 끝을 y537 -> 540.9 로 되돌림 (하우징 바닥의 제자리 턱 x30~42 y532.6~541 z694.8 과 겹쳤음, 6h 부터의 잘못), 앞 모서리 비탈 (y540.9 z695.0 -> y541.9 z694.0), 위쪽 모서리 R0.5
rp=cq.Workplane('YZ',origin=(20,0,0)).polyline([(536,693.5),(536,695),(540.9,695),(542.6,694),(542.6,693.5)]).close().extrude(35)
cut=rp.val()
# 비탈과 발 바닥이 만나는 모서리 R0.5: 둔각이라 비탈 쪽으로 덧깎음
a=math.atan(1/1.7);tt=.5*math.tan(a/2);cx=542.6+tt
fil=cq.Workplane('YZ',origin=(20,0,0)).moveTo(542.6-tt*math.cos(a),694+tt*math.sin(a)).threePointArc((cx-.5*math.sin(a/2),694.5-.5*math.cos(a/2)),(cx,694)).lineTo(cx,693.5).lineTo(542.6-tt*math.cos(a),693.5).close().extrude(35).val()
b5=b3.cut(cut).cut(fil).clean()
hs=cq.importers.importStep('/mnt/project-files/dryer24/hp10/qa_inputs/tank_overflow_0102b/tank_housing.step').val()
print('하우징 겹침 (제자리, 0.4 내림, 20·100 뺀 자리)',[round(b5.moved(cq.Location(V(0,-d,z))).intersect(hs).Volume(),2) for d,z in((0,0),(0,-.3),(20,0),(100,0))],'뺄 때 제자리 턱 높이',[(d,round(b5.moved(cq.Location(V(0,-d,-.3))).intersect(hs).Volume(),1)) for d in(.5,1,2,3)])
print('6l',b5.isValid(),len(b5.Solids()),'mm3',round(b5.Volume()-b3.Volume(),1),[(y,[(x,round(min(q.BoundingBox().zmin for q in b5.intersect(B(x,x+.02,y,y+.02,690,705)).Solids()),2)) for x in(23.5,35.5,50,52)]) for y in(540.5,541.4,542,546)])
h2=B(33,41,61.8,65.5,692.5,696.3).fuse(B(33,41,63.9,65.5,692.5,696.3))
def need(q,d):
    lo,hi=0,3.
    while hi-lo>.03:
        m=(lo+hi)/2
        if q.moved(cq.Location(V(0,-d,m))).intersect(h2).Volume()>1e-4: lo=m
        else: hi=m
    return round(hi,2)
sb=lambda q:q.intersect(B(30,45,60,300,690,701)) if 0 else q.intersect(B(28,46,250,560,690,699))
for n,q in(('6j',sb(b3)),('6l',sb(b5))): print(n,'빼는 거리마다 들 높이 (앞뒤 똑같이)',[(d,need(q,d)) for d in(470,475.2,475.5,476,476.5,485,495)])
cq.exporters.export(cq.Workplane(b5),P+'tank_body_6l.step');cq.exporters.export(cq.Workplane(w3),P+'tank_water_6l.step')
