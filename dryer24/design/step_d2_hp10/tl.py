import cadquery as cq,glob,os
V=cq.Vector;P='/mnt/project-files/dryer24/hp10/out/parts/'
i=lambda p:cq.importers.importStep(P+p+'.step').val()
bb=lambda s:[round(v,2) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
box=lambda a,b,c,d,e,k:cq.Solid.makeBox(b-a,d-c,k-e,V(a,c,e))
print(sorted(os.path.basename(p) for p in glob.glob(P+'*top_lock*')+glob.glob(P+'*scr_top*')))
t=i('top_panel');b=i('top_lock_bracket');w=i('water_tank');h=i('tank_housing');print('top',bb(t),'br',bb(b),'tank',bb(w),'hous',bb(h))
R=box(-1,30,-5,60,830,852)
for n,s in(('top',t),('br',b),('tank',w),('hous',h),('sideL',i('side_panel_L')),('front',i('front_panel')),('band',i('band_drawer'))):
    k=s.intersect(R); print(n,[bb(q) for q in k.Solids()])
hd=cq.Solid.makeCylinder(4,3.2,V(17.6,30,843.5),V(1,0,0))
print('머리와 물통',round(hd.distance(w),2),'하우징',round(hd.distance(h),2))
# 물통을 앞으로 빼는 동안
m=min((round(hd.distance(w.moved(cq.Location(V(0,-d,0)))),2),d) for d in range(0,520,20)); print('빼는 동안 최소',m)
m=min((round(t.distance(w.moved(cq.Location(V(0,-d,0)))),2),d) for d in range(0,520,40)); print('윗판과 물통 빼는 동안',m)
r=i('rear_panel')
for x in(247,353):
    for n,s in(('윗판',t),('뒤판',r)): print(x,n,[bb(q) for q in s.intersect(box(x-12,x+12,600,700,825,850)).Solids()])
