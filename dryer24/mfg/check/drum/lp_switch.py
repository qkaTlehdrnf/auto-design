# 01-01 저압 스위치: build2.py 의 새 자리 (x525, y172; out/parts 의 STEP 은 옛 자리 x508 y143) 둘레, 측정 막대 길, 땜 불꽃·집게 자리, 옮길 자리
import cadquery as cq,glob,os
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
I=lambda n:cq.importers.importStep(p+n+'.step').val()
lp=cq.Solid.makeCylinder(7,5.2,V(525,172,287.8)).fuse(cq.Solid.makeCylinder(7,20,V(525,162,297),V(0,1,0)));b=lp.BoundingBox();print('lp',[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
g=cq.importers.importStep('/root/mfg/check/drum/rod_gauge/rod_gauge_6.step').val()
h=V(597,147,383);T=V(436,143,291);u=(T-h).normalized()
S={}
for f in glob.glob(p+'*.step'):
    n=os.path.basename(f)[:-5]
    if n in('lp_switch','service_port') or os.path.getsize(f)>8e6: continue
    s=cq.importers.importStep(f).val();c=s.BoundingBox()
    if c.xmax>b.xmin-40 and c.xmin<b.xmax+75 and c.ymax>b.ymin-40 and c.ymin<b.ymax+40 and c.zmax>b.zmin-40 and c.zmin<400: S[n]=s
print('스위치와 가까운 것',sorted((round(s.distance(lp),1),n) for n,s in S.items())[:10],flush=True)
for t,nm in((T,'가운데'),(V(436,143,289.9),'아래로 기움'),(V(436,149,291),'뒤로 6')):
    uu=(t-h).normalized()
    for w in(0,):
        r=cq.Solid.makeCylinder(3,190.3,h,uu);print('막대',nm,'스위치까지',round(r.distance(lp),1),'가까운 것',sorted((round(r.distance(s),1),n) for n,s in S.items() if n!='side_panel_R')[:4],flush=True)
ps=S['pipe_suction']
for y in(160,172,180,188):
    q=ps.intersect(cq.Solid.makeBox(40,.1,60,V(505,y,255)));
    if q.Volume()>0: c=q.BoundingBox();print('흡입관 y',y,[round(v,1) for v in(c.xmin,c.xmax,c.zmin,c.zmax)])
T_=V(525,172,287)      # 땜 자리 둘레: 공 R
for r in(10,15,20): print('땜 자리 반지름',r,'안',[(n,round(s.distance(cq.Vertex.makeVertex(*T_.toTuple())),1)) for n,s in S.items() if s.distance(cq.Vertex.makeVertex(*T_.toTuple()))<r])
