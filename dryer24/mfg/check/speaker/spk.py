import cadquery as cq,glob,os
p='/mnt/project-files/dryer24/hp10/out/parts/';d='/mnt/project-files/dryer24/design/step_d2_hp10/';V=cq.Vector
L=lambda f:cq.importers.importStep(f).val();b=L(d+'speaker_box_zone.step');w=L(d+'speaker_window_cut.step')
bb=lambda o:[round(v,1) for v in(o.BoundingBox().xmin,o.BoundingBox().xmax,o.BoundingBox().ymin,o.BoundingBox().ymax,o.BoundingBox().zmin,o.BoundingBox().zmax)]
print('통',len(b.Solids()),b.isValid(),bb(b),'안 빈 껍데기 수',[len(s.Shells()) for s in b.Solids()],'g',round(b.Volume()*1.2e-3))
for x,y in((400,16),(400,30),(353,30),(447,30),(358.5,30),(400,21)):
    c=b.intersect(cq.Solid.makeBox(.1,.1,70,V(x,y,775)));print('x',x,'y',y,'z 살',[bb(s)[4:] for s in c.Solids()])
for x,z in((400,790),(365,808),(353,808),(400,808)):
    c=b.intersect(cq.Solid.makeBox(.1,40,.1,V(x,5,z)));print('x',x,'z',z,'y 살',[bb(s)[2:4] for s in c.Solids()])
for f in glob.glob(p+'*.step'):
    n=os.path.basename(f)[:-5]
    if os.path.getsize(f)>8e6 or n.startswith('e50'): continue
    s=L(f);q=s.BoundingBox()
    if q.xmax>335 and q.xmin<465 and q.ymax>-5 and q.ymin<60 and q.zmax>765 and q.zmin<845: print(n,bb(s),'통과 거리',round(s.distance(b),1),'창',round(s.intersect(w).Volume(),1),flush=True)
