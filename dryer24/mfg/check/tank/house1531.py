# 새 하우징 (hp10 12-28 15:31) 과 새 물통 (디자인 15:31): 끼우는 길 겹침, 멈춤, 혀
import cadquery as cq
D='/mnt/project-files/dryer24/design/step_tank/';P='/mnt/project-files/dryer24/hp10/out/parts/'
L=lambda p:cq.importers.importStep(p).val(); V=cq.Vector
bb=lambda s:[round(q,1) for q in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
h=L(P+'tank_housing.step'); ps={n:L(D+n+'.step') for n in('tank_body','tank_front','tank_foot','tank_lid','tank_float_insert','tank_inlet_cage','tank_inlet_valve','tank_float3_insert')}
print('housing',h.isValid(),len(h.Solids()))
for d in(0,2,4,8,20,30,60,190,300,480):
    for n,s in ps.items():
        q=s.moved(cq.Location(V(0,-d,-2.7 if n=='tank_inlet_valve' and d<6 else 0))).intersect(h)
        if q.Volume()>.05: print(d,n,round(q.Volume(),1),[bb(x) for x in q.Solids()][:5])
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
print('발',bb(ps['tank_foot']),[bb(x) for x in ps['tank_foot'].Solids()])
print('뒤벽 안면 자리', [bb(x) for x in h.intersect(B(20,145,555,563,790,808)).Solids()])
