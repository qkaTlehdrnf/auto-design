import cadquery as cq,glob
V=cq.Vector;P='/mnt/project-files/dryer24/hp10/out/parts/';D='/mnt/project-files/dryer24/design/step_d2_hp10/'
i=lambda p:cq.importers.importStep(p).val()
Y=lambda R,a,b,x,z:cq.Solid.makeCylinder(R,b-a,V(x,a,z),V(0,1,0))
box=lambda a,b,c,d,e,k:cq.Solid.makeBox(b-a,d-c,k-e,V(a,c,e))
b=i(P+'blank_cover.step')
if b.Volume()>0:   # 속 비우기: 겉살 2.2, 둘레 벽 2.0, 갈비 1.2 (간격 약 24), 자리마다 둘레 벽 1.5
    f0=[q for q in b.Faces() if abs(q.normalAt().y)>.99 and q.Center().y>4.9][0]
    core=cq.Workplane(obj=cq.Wire.assembleEdges(f0.outerWire().Edges())).toPending().offset2D(-2.0) if False else None
    w=f0.outerWire().offset2D(-1.6)[0]
    core=cq.Solid.extrudeLinear(w,[],V(0,-2.65,0)); print('비운 부피 전체',round(core.Volume()/1000,1),core.BoundingBox().ymin,core.BoundingBox().ymax)
    keep=[box(50,130,2,5.2,z-.5,z+.5) for z in range(398,670,24)]
    keep+=[box(x-.5,x+.5,2,5.2,355,705) for x in(90,)]
    keep+=[Y(6.35,2,5.2,77,z) for z in(454,606)]+[box(67.5,76.5,2,5.2,z-4.2,z+4.2) for z in(485,575)]+[box(87,95,2,5.2,z-6.9,z+6.9) for z in(443,617)]+[Y(9.3,2,5.2,97.5,596),box(104,113,2,5.2,524,536),box(85,95,2,5.2,521,539)]
    for k in keep: core=core.cut(k)
    b=b.cut(core)
for z in(454,606): b=b.cut(Y(5.25,1.75,5.1,77,z))      # 혀 조각 나사 머리 자리 (설계 19:3x 와 같음)
def leg(x,z,s):   # 둥근 못을 둘로 가른 다리: 반지름 2.6, 안쪽 면 1.25, 갈고리 반지름 3.1 (구멍 2.75)
    r=cq.Workplane('XY').polyline([(0,1.1),(2.6,1.1),(2.6,5.95),(3.0,6.23),(3.0,6.6),(2.0,8.6),(0,8.6)]).close().revolve(360,(0,0,0),(0,1,0)).val()
    r=cq.Workplane(obj=r).edges(cq.selectors.BoxSelector((-3.2,6.1,-3.2),(3.2,6.7,3.2),boundingbox=True)).fillet(0.15).val()
    k=cq.Workplane('XY').polyline([(1.25*s,1.1),(4*s,1.1),(4*s,9),(1.8*s,9),(1.8*s,6.4)]).close().extrude(8).val().moved(cq.Location(V(0,0,-4)))
    r=r.intersect(k)
    return r.moved(cq.Location(V(x,0,z)))
for z in(485,575):
    b=b.cut(box(72-3.5,72+3.5,1.1,5.2,z-3.2,z+3.2))   # 다리가 휠 자리
    for s in(1,-1): b=b.fuse(leg(72,z,s))
def hook(z0,s):   # 홈 (91, z0) 4.4 x 10 의 위아래 변에 걸리는 다리, 폭 3.8
    w=cq.Workplane('YZ').polyline([(1.1,3.35*s),(1.1,4.85*s),(5.95,4.85*s),(6.23,5.25*s),(6.6,5.25*s),(8.6,4.25*s),(8.6,3.95*s),(6.4,3.95*s)]).close().extrude(3.8).val()
    w=cq.Workplane(obj=w).edges('|X').edges(cq.selectors.BoxSelector((-1,6.1,min(5.2*s,5.3*s)),(5,6.7,max(5.2*s,5.3*s)))).fillet(0.15).val()
    return w.moved(cq.Location(V(89.1,0,z0)))
for z in(443,617):
    b=b.cut(box(88,94,1.1,5.2,z-5.9,z+5.9))
    for s in(1,-1): b=b.fuse(hook(z,s))
b=b.cut(box(107,112,1.6,5.2,526,534))   # 떼는 도구 자리 (문 쪽 안 모서리, 뒤쪽만)
b=b.clean(); print('종류',b.ShapeType(),b.isValid(),len(b.Solids()),round(b.Volume()/1000,1),'cm3')
f=i(P+'front_panel.step')
for x in(91,509):
    for z in(443,617): f=f.cut(box(x-2.2,x+2.2,4,7,z-5,z+5)); print('앞판 겹침',round(b.intersect(f).Volume(),4))
q=b.BoundingBox(); n=0
for p in glob.glob(P+'*.step'):
    if 'blank_cover' in p or 'front_panel' in p: continue
    try:s=i(p)
    except Exception: continue
    k=s.BoundingBox()
    if k.xmin>q.xmax or k.xmax<q.xmin or k.ymin>q.ymax or k.ymax<q.ymin or k.zmin>q.zmax or k.zmax<q.zmin: continue
    v=b.intersect(s).Volume(); n+=1; print(p.split('/')[-1],'겹침',round(v,3),'거리',round(b.distance(s),2))
# 새 혀 조각 자리 (설계 d2front._tongue 의 판만, 왼쪽)
t=box(515,583,5.9,7.1,432,628).cut(box(500,562,0,20,470,590)).rotate(V(300,0,530),V(300,1,530),180)
print('새 혀 조각 판과 겹침',round(b.intersect(t).Volume(),3),'거리',round(b.distance(t),2))
# 다리 힘
cq.exporters.export(cq.Workplane().add(b.Solids()[0]),D+'blank_cover_snap.step')

R=b.rotate(V(300,0,530),V(300,1,530),180); print('오른쪽 자리에서 앞판 겹침',round(R.intersect(f).Volume(),4))
t=i(P+'top_panel.step')
for x,z in((72,485),(72,575)):
  for a,c in((77,454),(77,606)): print((x,z),(a,c),round(((x-a)**2+(z-c)**2)**.5,1))

c=i('/mnt/project-files/dryer24/mfg/check/d2_1228/side_clip.step'); print('side_clip',[round(v,1) for v in(c.BoundingBox().xmin,c.BoundingBox().xmax,c.BoundingBox().ymin,c.BoundingBox().ymax)],'겹침',round(b.intersect(c).Volume(),3),round(b.distance(c),2))
m=b.intersect(box(50,130,-1,2.0,350,710));print('앞살 y0.1~2.0',round(m.Volume()))
o=i(P+'blank_cover.step');print('원래',round(o.Volume()/1000,1))
for z in(454,606): h=Y(4.75,2.25,5,77,z); print('머리 겹침',round(b.intersect(h).Volume(),3),'거리',round(b.distance(h),2))
cq.exporters.export(cq.Workplane().add(b),'bl.stl')

q=b.intersect(box(88,94,5.85,9,430,450)).BoundingBox(); print('갈고리',q.zmin,q.zmax)
print('뽑힐 때 걸림',[round(b.moved(cq.Location(V(0,-d,0))).intersect(f).Volume(),2) for d in(.1,.3,.6)])
