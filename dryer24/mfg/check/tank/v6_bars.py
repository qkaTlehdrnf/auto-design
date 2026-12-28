import cadquery as cq
V=cq.Vector; B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
b=cq.importers.importStep('/tmp/t6/tank_body.step').val(); print(b.Volume()/1e3)
ex=lambda s,f:cq.exporters.export(cq.Workplane().add(s),f'/tmp/t6/{f}/tank_body.step')
ex(b,'s6')
rf=lambda s,e,r:cq.Workplane().add(s).edges(e).fillet(r).val()
g=b.cut(rf(B(26,140,3.5,12.5,827.5,838.5),'|X',2.5)); print('가스',g.isValid(),len(g.Solids()),g.Volume()/1e3); ex(g,'g6')
# 앞이 열린 막대: 앞 슬라이드로 코어, 살 3 과 빗살 리브 (금형은 +-y 로만)
c=rf(B(24,141,-1,13,827,839),'|Y',2)
rb=[]
xs=[24+117*k/6 for k in range(7)]
for k in range(6):
    a,d=xs[k],xs[k+1]; lo,hi=(826,840) if k%2 else (840,826)
    rb.append(cq.Workplane('XZ',origin=(0,13.5,0)).polyline([(a-.9,lo),(a+.9,lo),(d+.9,hi),(d-.9,hi)]).close().extrude(13.5).val())
    if k: rb.append(B(a-.9,a+.9,0,13.5,826,840))
for r in rb: c=c.cut(r)
x=b.cut(c); print('빗살',x.isValid(),len(x.Solids()),x.Volume()/1e3); ex(x,'x6')
