import cadquery as cq,glob,os
V=cq.Vector;D='/mnt/project-files/dryer24/hp10/out/parts/'
L=lambda n:cq.importers.importStep(D+n+'.step').val()
r=L('door_ring');h=L('hinge_door')
for d in(.15,):
    for dy in(.15,-.15):
        q=h.translate(V(0,dy,0)).intersect(r);print('경첩판을 y',dy,'밀면 고리와 겹침',round(q.Volume(),1),[tuple(round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)) for b in[s.BoundingBox() for s in q.Solids()]][:8])
# 나사 기둥 자리: 바깥 Ø13, y -25 ~ -16
O={}
for f in glob.glob(D+'*.step'):
    n=os.path.basename(f)[:-5];s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.ymin<-5 and b.xmax>420: O[n]=s
for x,z in((439.1,370),(439.1,690),(456.5,387),(456.5,673)):
    c=cq.Solid.makeCylinder(6.5,8.9,V(x,-24.95,z),V(0,1,0))
    print((x,z),'기둥 Ø13 이 닿는 것',[(k,round(c.distance(s),1),round(c.intersect(s).Volume())) for k,s in O.items() if c.distance(s)<1.5])
    print('   y 마다 고리 살 (반지름 7~10)',[(y,round(100*(t:=cq.Solid.makeCylinder(10,.1,V(x,y,z),V(0,1,0)).cut(cq.Solid.makeCylinder(7,.1,V(x,y,z),V(0,1,0)))).intersect(r).Volume()/t.Volume())) for y in(-9,-13,-16.5,-20,-24.5,-26.5,-28.5)])
