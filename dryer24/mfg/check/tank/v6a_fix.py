import cadquery as cq
V=cq.Vector; B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
b=cq.importers.importStep('/tmp/t6/tank_body.step').val(); rf=lambda s,e,r:cq.Workplane().add(s).edges(e).fillet(r).val()
c=b.cut(rf(B(23,27.8,14.7,29.8,815,839.5),'>Z',1.0))      # 왼쪽 덩어리: 물 쪽 (아래) 에서 코어
c=c.cut(B(15,23.3,297.5,333.5,833.6,837.6))               # 플로트 자리 옆: 옆 슬라이드로 살 덜기
print(c.isValid(),len(c.Solids()),b.Volume()/1e3,c.Volume()/1e3)
import os; os.makedirs('/tmp/t6/m7',exist_ok=True); os.makedirs('/tmp/t6/a7',exist_ok=True)
for s,f in((c,'m7'),(b,'a7')): cq.exporters.export(cq.Workplane().add(s),f'/tmp/t6/{f}/tank_body.step')
g=lambda x,y,s: sorted((round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1)) for e in cq.Edge.makeLine(V(10,x,y),V(60,x,y)).intersect(s).Edges())
print({(y,z):g(y,z,c) for y in(298,308,316,330) for z in(832.5,835.5,838.5,840.5)}); print('덩어리',{(y,z):g(y,z,c) for y in(13,20,28,31) for z in(826,833,841)})
