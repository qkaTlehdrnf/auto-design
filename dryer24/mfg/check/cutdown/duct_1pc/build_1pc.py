import cadquery as cq
V=cq.Vector;P='/mnt/project-files/dryer24/costcut/C07P_pp_duct/parts/';S='/mnt/project-files/dryer24/hp10/out/parts/';O='/mnt/project-files/dryer24/mfg/check/cutdown/duct_1pc/'
I=lambda f:cq.importers.importStep(f).val()
box=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
cyl=lambda r,y0,y1:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,538),V(0,1,0))
d=I(P+'rear_duct_pp1.step')
d=d.cut(box(286,304,585,639.9,254,300).intersect(cyl(258,585,639.9))).cut(box(280,470,585,644,250,254.5)).cut(box(440,442,585,639.9,254,331)).clean()   # 안으로 나온 턱을 자르고 밑 끝 1.5 올림 (띠 3 -> 1.5)
F=I(P+'fan_housing_rear_tab.step').fuse(box(299,318,587,643,250,253)).clean()   # 목 밑 왼쪽 구멍 (x303~315) 을 막는 선반
for k,s in(('rear_duct_1pc',d),('fan_housing_rear_1pc',F)):
    print(k,len(s.Solids()),s.isValid(),round(s.Volume()/1e3,1));cq.exporters.export(cq.Workplane(obj=s),O+k+'.step')
def und(s,x0,x1,z0,z1,st,ya,yb):
    c=[]
    x=x0+.3
    while x<x1:
        z=z0+.3
        while z<z1:
            e=sorted((min(q.startPoint().y,q.endPoint().y),max(q.startPoint().y,q.endPoint().y)) for q in s.intersect(cq.Edge.makeLine(V(x,ya,z),V(x,yb,z))).Edges())
            if any(b[0]-a[1]>.05 for a,b in zip(e,e[1:])):c.append((round(x),round(z)))
            z+=st
        x+=st
    return c
import time
for _ in range(5):
    try:
        B=cq.Compound.makeCompound(cq.importers.importStep(S+'rear_bulkhead.step').vals());break
    except Exception:time.sleep(12)
print('겹침',round(d.intersect(F).Volume(),1),round(F.intersect(B).Volume(),1),round(d.intersect(B).Volume(),1))
import os,glob
print('끝')
