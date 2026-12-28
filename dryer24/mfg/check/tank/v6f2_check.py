# 6f 다시 고친 판 (17:11): 윗면 멈춤 턱, 늘린 날개, 길어진 걸림
import cadquery as cq,math
R='/mnt/project-files/dryer24/design/step_tank/cand_6f/'; H='/mnt/project-files/dryer24/hp10/out/parts/'; CX,CY,T=42,308,842; V=cq.Vector
L=lambda f:cq.importers.importStep(f).val()
bx=cq.Workplane('XY').box(66,66,44,centered=(True,True,False)).translate((CX,CY,803)).val()
b=L(R+'tank_body.step').intersect(bx); I={'검은':L(R+'tank_float_insert.step'),'3L':L(R+'tank_float3_insert.step')}
lay=lambda s,x,y:[(round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in cq.Edge.makeLine(V(x,y,815),V(x,y,850)).intersect(s).Edges()]
bad=[]; n=0
for ad in range(0,360,6):
    for r in(16.5,16.9,17.4,18.5,19.8,20.6,21.5,22.8,23.4):
        x=CX+r*math.cos(math.radians(ad+.3)); y=CY+r*math.sin(math.radians(ad+.3)); q=lay(b,x,y); n+=1
        if len(q)>1: bad.append((ad,r,q))
for ad in range(-28,-10):
    for r in(16.6,17.5,19):
        x=CX+r*math.cos(math.radians(ad+.3)); y=CY+r*math.sin(math.radians(ad+.3)); q=lay(b,x,y); n+=1
        if len(q)>1: bad.append((ad,r,q))
print('두 층인 점',len(bad),'/',n,bad[:6],flush=True)
top=b.intersect(cq.Workplane('XY').box(80,80,10,centered=(True,True,False)).translate((CX,CY,T+.02)).val())
for s in top.Solids(): q=s.BoundingBox(); print('윗면 턱',[round(v,2) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmax)])
for k,i in I.items():
    q=i.BoundingBox(); print(k,'범위',[round(v,1) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
    o={}
    for g in(-3,-2,-1.5,-1,-.75,-.5,-.25,0,1,10,30,45,60,80,90,91,92,93,95):
        v=b.intersect(i.rotate(V(CX,CY,0),V(CX,CY,1),g)); 
        if v.Volume()>.01: o[g]=[(round(s.Center().x-CX,1),round(s.Center().y-CY,1),round(s.Center().z,1),round(s.Volume(),2)) for s in v.Solids()]
    print(' 돌림',o); j=i.rotate(V(CX,CY,0),V(CX,CY,1),90); print(' 90도 위로',[round(b.intersect(j.translate(V(0,0,d))).Volume(),2) for d in(1,3,5,8,12)],flush=True)
# 한쪽만 닿을 때: 통이 옆으로 놀아 맞추는지. 잠긴 채 옆으로 밀 수 있는 거리
i=I['검은']
for dx in(-.3,-.2,-.15,-.1,.1,.15,.2,.3): print('옆으로',dx,round(b.intersect(i.translate(V(dx,0,0))).Volume(),3),end=' | ')
print()
P={k:L(H+k+'.step') for k in('tank_housing','top_panel')}
mv=[('턱',s) for s in top.Solids()]+[('날개',i.intersect(cq.Workplane('XY').box(80,80,10,centered=(True,True,False)).translate((CX,CY,T+.02)).val()))]
for pn,p in P.items():
    for nm,s in mv:
        up=s.BoundingBox(); sw=cq.Workplane('XY').box(up.xmax-up.xmin,up.ymax+60,up.zmax-up.zmin,centered=False).translate((up.xmin,-60,up.zmin)).val()
        v=p.intersect(sw).Volume(); print(pn,nm,'빼는 길 겹침',round(v,2),'가장 가까움',round(p.distance(sw),2),flush=True)
