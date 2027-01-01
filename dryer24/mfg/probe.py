import cadquery as cq,glob,os,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;C={}
def L(n):
    if n not in C: C[n]=cq.importers.importStep(P+n+'.step').val()
    return C[n]
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0)); Y=lambda r,x,z,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
bb=lambda s:[round(q,1) for q in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
BD={}
for f in glob.glob(P+'*.stl'):
    n=os.path.basename(f)[:-4]
    if os.path.exists(P+n+'.step'): BD[n]=trimesh.load(f).bounds
print(len(BD),'부품'); print('여러 조각:',[(n,len(L(n).Solids())) for n in BD if not n.startswith(('pipe','evap','cond')) and len(L(n).Solids())>1])
def hit(s,skip=()):
    b=s.BoundingBox();o=[]
    for n,q in BD.items():
        if n in skip or q[0][0]>b.xmax or q[1][0]<b.xmin or q[0][1]>b.ymax or q[1][1]<b.ymin or q[0][2]>b.zmax or q[1][2]<b.zmin: continue
        v=L(n).intersect(s).Volume()
        if v>.05: o.append((n,round(v,1)))
    return o
for x in(12,588):
    for z in(713,770,100): print('걸이·나사 자리 앞',x,z,hit(Y(4,x,z,-60,-.05)),'뒤',hit(Y(4,x,z,.9,20)))
fp=L('front_panel')
print('걸이 구멍',[[bb(s) for s in B(6,18,.1,.7,z-9,z+9).cut(fp).Solids()] for z in(713,770)],[[bb(s) for s in B(582,594,.1,.7,z-9,z+9).cut(fp).Solids()] for z in(713,770)])
FR=[n for n in BD if n.startswith('door') or n in('glass_foam','glass_pads','glass_tape','latch_hook','hinge_door','hinge_barrel_1','hinge_barrel_2','hinge_bush_1','hinge_bush_2','pin_plug_1','pin_plug_2','hinge_pin') and n not in('door_catch','door_switch','door_hall')]
DR=[n for n in FR if n not in('door_catch','door_switch','door_hall')]
for x,z in((523,606),(523,454),(528,575),(528,485)):
    for r in(5,6): print('경첩 나사',x,z,'공구 Ø',2*r,'길 (문 없이)',hit(Y(r,x,z,-160,-6.5),DR),end=' | ')
    print()
for n in('front_panel','hinge_fixed','hinge_tap_1','hinge_tap_2','finger_guard','blank_cover','door_catch','door_switch','door_hall','latch_plug','sensor_plug','door_seal_soft','band_control_homelip','home_lip','ui_carrier_fr','kick_flap','flap_magnet_1','service_cap','label_rating','label_front','control_skin','hinge_pin','hinge_door'):
    if n in BD: print(n,bb(L(n)))
b0=[n for n in BD if BD[n][0][1]<-1 and n not in DR]; print('앞면 부품',b0)
