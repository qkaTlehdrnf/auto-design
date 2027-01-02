import cadquery as cq,glob,os
V=cq.Vector;P={os.path.basename(f)[:-5]:cq.importers.importStep(f).val() for f in glob.glob('*.step')}
def bb(s):b=s.BoundingBox();return [round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]
for n in('drain_seal','door_catch','hinge_tap_1','hinge_tap_2','hinge_fixed','front_panel','finger_guard','blank_cover','door_switch','door_hall','cover_clip_x4'):print(n,bb(P[n]))
f=P['drain_seal'];print('film V',f.Volume())
def chk(s,l,T=lambda x:x):
    o=[]
    for n,x in P.items():
        if n=='drain_seal':continue
        x=T(x);v=s.intersect(x).Volume()
        d=s.distance(x)
        if d<3:o.append((n,round(d,2),round(v,1)))
    print(l,o)
chk(f,'지금 필름')
R=lambda x:x if x is P['front_panel'] else x.rotate(V(343,0,530),V(343,1,530),180)
chk(f.translate(V(-512,0,0)),'돌린 뒤 왼쪽 x87 필름',R)
# 돌린 걸쇠 집 물 꼭지 위치
c=P['door_catch']
def probe(x0,z0,T):
    for y in (0,1,2,3,5,8):
        s=cq.Solid.makeCylinder(2,0.5,V(x0,y,z0),V(0,1,0)); print((x0,z0,y),[(n,round(s.intersect(T(x)).Volume(),1)) for n,x in P.items() if s.intersect(T(x)).Volume()>.2])
print('지금');probe(87,505.25,lambda x:x)
print('돌린 뒤');probe(599,505.25,R)
