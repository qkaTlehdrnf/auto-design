import cadquery as cq
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;L=lambda f:cq.importers.importStep(f).val()
bb=lambda o:[round(v,1) for v in(o.BoundingBox().xmin,o.BoundingBox().xmax,o.BoundingBox().ymin,o.BoundingBox().ymax,o.BoundingBox().zmin,o.BoundingBox().zmax)]
r0=L(p+'plinth_cassette_seal.step');S={n:L(p+n+'.step') for n in('hp_module_lower','hp_module_upper','ts_R_gasket')}
for dy in(8,14,18,22):
    r=r0.translate(V(0,dy,0));print('실 y',100+dy,106+dy,[(n,[bb(o) for o in r.intersect(q).Solids()]) for n,q in S.items() if r.intersect(q).Volume()>1])
B=lambda a,b,c,e,f,g:cq.Workplane().box(b-a,e-c,g-f,centered=False).translate((a,c,f)).val()
for nm,b in(('왼',B(150,164,100,136,140,141)),('오른',B(436,456,100,136,140,141)),('밑',B(299,301,100,136,30,45)),('위',B(299,301,100,136,242,252))):
    print(nm,[(n,[bb(o) for o in b.intersect(q).Solids()]) for n,q in S.items() if b.intersect(q).Volume()>.1])
