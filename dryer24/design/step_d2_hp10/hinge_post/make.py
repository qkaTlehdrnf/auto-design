# 문 고리 (door_ring) 의 경첩판 나사 기둥 넷 + 경첩판 (hinge_door) 나사 자리 옮김. python make.py [door_ring.step hinge_door.step dz]
# 24인치 건조기 hp10 좌표. 세탁기는 그쪽 STEP 두 개와 dz=-90 을 줌. 결과는 이 폴더 (세탁기는 washer/)
import cadquery as cq, json, os, sys, glob, math
V=cq.Vector; H=os.path.dirname(os.path.abspath(__file__))+'/'; P='/mnt/project-files/dryer24/hp10/out/parts/'
a=sys.argv[1:]; fr,fp,dz=(a[0],a[1],float(a[2])) if a else (P+'door_ring.step',P+'hinge_door.step',0.)
PD=os.path.dirname(fr)+'/'; O=H+('washer/' if dz else ''); os.makedirs(O,exist_ok=True)
L=lambda f:cq.importers.importStep(f).val()
CX,CZ,RB=300.,530.+dz,212.
C=lambda r,x,z,y0,y1:cq.Solid.makeCylinder(r,y1-y0,V(x,y0,z),V(0,1,0))
pol=lambda d:(CX+RB*math.cos(math.radians(d)),CZ+RB*math.sin(math.radians(d)))
OLD=[(439.1,CZ+s*160) for s in(-1,1)]+[(456.5,CZ+s*143) for s in(-1,1)]
NEW=[pol(s*d) for s in(-1,1) for d in(46,40)]
ring,plate=L(fr),L(fp)
# 구멍 없는 각에서 잰 경사 벽 단면 (반지름, y) -> 돌린 벽으로 옛 구멍을 메움
wall=cq.Workplane('XY').polyline([(207,-10.5),(207.5,-10.5),(221,-18.02),(221,-17.4),(209,-8),(207,-8)]).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(CX,0,CZ))
r=ring
for x,z in OLD: r=r.fuse(wall.intersect(C(4.85,x,z,-20,-5)))
for x,z in NEW:
    # 기둥: 경첩판 면 (y-25) 에서 경사 벽까지. 벽 뒤로 나오지 않게 벽 앞면에서 자름
    post=C(6.2,x,z,-25,-8).cut(cq.Workplane('XY').polyline([(195,-8.9),(207.2,-8.9),(209.6,-9.4),(221.5,-17.9),(221.5,5),(195,5)]).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(CX,0,CZ)))
    r=r.fuse(post)
for x,z in NEW: r=r.cut(C(4.0,x,z,-26,-19)).cut(C(4.8,x,z,-20,0))
r=r.clean(); r=max(r.Solids(),key=lambda s:s.Volume()) if len(r.Solids())>1 else r.Solids()[0]
h=plate
for x,z in OLD: h=h.fuse(C(2.15,x,z,-28,-25).intersect(cq.Workplane().box(100,10,600,centered=False).translate((440,-30,CZ-300)).val()))
for x,z in NEW: h=h.cut(C(2.1,x,z,-29,-24))
h=h.clean(); h=h.Solids()[0]
sl=cq.Compound.makeCompound([C(4,x,z,-25,-20).cut(C(2.65,x,z,-26,-19)) for x,z in NEW])
sc=cq.Compound.makeCompound([C(2.1,x,z,-28,-20).fuse(C(4.5,x,z,-20,-17)) for x,z in NEW])
for n,s in(('door_ring_post',r),('hinge_door_holes',h),('ring_sleeve_x4',sl),('scr_hdoor_m5x8_x4',sc)): cq.exporters.export(cq.Workplane(s),O+n+'.step')
out={'새 자리':[(round(x,1),round(z,1)) for x,z in NEW],'고리 덩어리':len(r.Solids()),'고리 유효':r.isValid(),'판 유효':h.isValid(),'고리 부피 cm3':[round(ring.Volume()/1e3,2),round(r.Volume()/1e3,2)]}
seat=C(4.5,0,0,0,.05).cut(C(2.65,0,0,-1,1))
out['머리 밑 강 통이 받는 몫']=round(sl.intersect(seat.translate(V(NEW[0][0],-20.05,NEW[0][1]))).Volume()/seat.Volume(),2)
out['기둥 끝이 판에 닿는 몫']=[round(h.intersect(C(6.2,x,z,-25.1,-25).cut(C(4.0,x,z,-26,-24))).Volume()/(math.pi*(6.2**2-16)*.1),2) for x,z in NEW]
bb=r.BoundingBox(); ov={}; zone=cq.Workplane().box(140,45,400,centered=False).translate((415,-40,CZ-200)).val()
for f in sorted(glob.glob(PD+'*.step')):
    n=os.path.basename(f)[:-5]
    if n in('door_ring','hinge_door') or n.startswith(('scr_hdoor','FAST')) : continue
    s=L(f); b=s.BoundingBox()
    if b.ymin>0 or b.xmax<415 or b.zmax<CZ-200 or b.zmin>CZ+200: continue
    for k,t,t0 in(('고리',r,ring),('판',h,plate),('통',sl,None),('나사',sc,None)):
        v=t.intersect(s).Volume()-(t0.intersect(s).Volume() if t0 else 0)
        if v>.05: ov[k+'~'+n]=round(v,2)
out['새로 생긴 겹침 mm3']=ov; out['고리~판']=round(r.intersect(h).Volume()-ring.intersect(plate).Volume(),2)
out['고리 겉 (앞·옆에서 보이는 반지름 222 밖) 바뀐 부피']=round(abs(r.cut(cq.Workplane('XZ',origin=(CX,10,CZ)).circle(222).extrude(60).val()).Volume()-ring.cut(cq.Workplane('XZ',origin=(CX,10,CZ)).circle(222).extrude(60).val()).Volume()),3)
tool=cq.Compound.makeCompound([C(4.7,x,z,-17,60) for x,z in NEW]); out['공구 길 Ø9.4 막는 것 (문 쪽)']={n:round(tool.intersect(L(PD+n+'.step')).Volume(),1) for n in('door_bowl','door_gasket','door_inner','door_magnet') if os.path.exists(PD+n+'.step')}; out['공구~고리']=round(tool.intersect(r).Volume(),2)
json.dump(out,open(O+'check.json','w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=1))
# 기둥과 둘레 벽 사이 가장 좁은 틈, 벽 밑동 위 (y -24.5~-19)
n=r
for x,z in NEW: n=n.cut(C(6.25,x,z,-26,-5))
g=[round(C(6.2,x,z,-24.5,-19).distance(n),2) for x,z in NEW]; out['기둥~원래 고리 벽 틈 (y-24.5~-19)']=g; json.dump(out,open(O+'check.json','w'),ensure_ascii=False,indent=1); print(g)
