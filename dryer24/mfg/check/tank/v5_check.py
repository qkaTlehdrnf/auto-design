import cadquery as cq,time
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep('/tmp/t5/'+n+'.step').solids().vals())
N=['tank_body','tank_front','tank_lid','tank_lid_gasket','tank_float_insert','tank_float_bottom','tank_float_disc','tank_grip_liner','tank_foot','tank_float_gasket']
S={n:L(n) for n in N}
for n in N:
    b=S[n].BoundingBox(); print(n,len(S[n].Solids()),round(S[n].Volume()/1000,2),'cm3',[round(q,1) for q in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for i,a in enumerate(N):
    for b in N[:i]:
        v=S[a].intersect(S[b]).Volume()
        if v>.05: print('겹침',a,b,round(v,1))
def iv(s,a,b,ax): return sorted((round(getattr(e.BoundingBox(),ax+'min'),2),round(getattr(e.BoundingBox(),ax+'max'),2)) for e in cq.Edge.makeLine(cq.Vector(*a),cq.Vector(*b)).intersect(s).Edges())
z=lambda s,x,y,a=680,b=850: iv(s,(x,y,a),(x,y,b),'z')
def path(a,v,ts,o):
    return [(t,round(S[a].moved(cq.Location(cq.Vector(*[q*t for q in v]))).intersect(S[o]).Volume(),1)) for t in ts]
def rot(a,o,c,degs,dz=0):
    return [(d,round(S[a].rotate(cq.Vector(*c,0),cq.Vector(*c,1),d).moved(cq.Location(cq.Vector(0,0,dz))).intersect(S[o]).Volume(),1)) for d in degs]
print('플로트 아래로(바닥 뗀 채)',path('tank_float_disc',(0,0,-1),(3,8,15,25),'tank_float_insert'),'키: 15/45도 돌림 겹침',rot('tank_float_disc','tank_float_insert',(42,308),(-45,-15,15,45)))
print('통 위로 (잠김)',path('tank_float_insert',(0,0,1),(.3,.5,1,3),'tank_body'))
for d in(-90,-45,45,90): print('통 돌림',d,[rot('tank_float_insert','tank_body',(42,308),(d,),q) for q in(0,3,8,15)])
print('뚜껑 위로',path('tank_lid',(0,0,1),(.3,.5,1,3),'tank_body'))
for d in(-90,-45,45,90): print('뚜껑 돌림',d,[rot('tank_lid','tank_body',(101,390),(d,),q) for q in(0,3,8,15)])
T=S['tank_body']; bx=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
print('왼벽 y별 x', {y:[iv(T,(0,y,h),(60,y,h),'x') for h in(700,715,748,785,798)] for y in(60,75,89,104,118)})
lo=T.intersect(bx(0,200,-10,570,690,792)); hi=T.intersect(bx(0,200,-10,570,792,860))
def cnt(r):
    n=0;e=None
    for a,b in r:
        if e is None or a>e+.15:n+=1
        e=b if e is None else max(e,b)
    return n
t=time.time()
for nm,s in(('아래',lo),('위',hi)):
    for reg,X,Y in(('왼벽',[20.7,21.2,21.8,22.5,23,23.5,24.3],range(20,545,16)),('안쪽',range(28,145,9),range(6,556,17)),('뒤벽',range(30,140,7),[552,554,555.5,556.5,557.2,557.9,558.6,559.4])):
        bad=[(x,y,z(s,x,y)) for x in X for y in Y if cnt(z(s,x,y))>1]
        print(nm,reg,'걸림',len(bad),'/',len(X)*len(Y),bad[::max(1,len(bad)//6)])
    print(round(time.time()-t),'s',flush=True)
q=T.intersect(bx(0,200,-10,570,791.9,792.1)); print('이음 mm2',round(q.Volume()/.2),len(q.Solids()))
print('윗판 두께',{(x,y):z(hi,x,y) for x,y in((60,150),(101,390),(101,440),(42,308),(42,330),(80,5),(80,20),(80,40),(80,540))})
print('통 180도 돌려 끼움', [rot('tank_float_insert','tank_body',(42,308),(d,),q) for d in(90,-90) for q in(3,8,15)])
H=cq.Compound.makeCompound(cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/tank_housing.step').solids().vals()); b=H.BoundingBox(); print('하우징 CAD',[round(q,1) for q in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
print('하우징 x', {(y,h):iv(H,(5,y,h),(200,y,h),'x') for y in(300,370,450) for h in(730,760,792)})
print('살 0.8 띠', {y:iv(T,(10,y,792),(60,y,792),'x') for y in(60,300)}, '플로트통 테 살', z(T,42,325.2), z(T,42,328))
