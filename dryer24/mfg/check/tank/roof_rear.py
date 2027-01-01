# 급수 홈 뒤 끝: 오름 통로 뒤벽과 접합 폭 고침 (인증 50절)
import cadquery as cq
P='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;L=lambda n:cq.importers.importStep(P+n+'.step').val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
h=L('tank_housing'); F=B(80,108,560,566,835,848.7)
old=h.intersect(B(86.5,90.5,565.7,566,841,847.8)); print('지금 오름 통로 뒤벽 (y565.7~566) 이 있는 비율',round(old.Volume()/(4*.3*6.8),2))
g=cq.importers.importStep('/root/mfg/check/tank/dock/housing_roof_dam.step').val()
g=g.fuse(B(83,104,561.5,566,840.2,847.8)).cut(B(86.5,93.5,562.9,564.8,840.8,849)).cut(B(86.5,93.5,556,564.8,846.5,849))
g=g.cut(cq.Solid.makeCylinder(1.7,6.5,V(88.5,564.0,842.5),V(0,1,0))).clean()
print('한 조각',g.isValid(),len(g.Solids()),'물통 자리 (y561.5 앞) 침범',round(g.intersect(B(84,103,556,561.4,836,845.4)).Volume(),2))
_r=cq.Workplane().add(B(92.9,94.1,325,540,846.4,847.8)).edges('|Z').fillet(.59).val(); g=g.fuse(_r).clean()   # 가운데 받침 줄: 덮개 폭 18 → 8.4
print('받침 줄 뒤 한 조각',len(g.Solids()))
w=B(83.5,103.5,561.5,566,847.5,847.79).intersect(g)
print('뒤 끝 접합 면 mm2',round(w.Volume()/.29,1),'(전',round(B(83.5,103.5,561.5,566,847.5,847.79).intersect(h).Volume()/.29,1),')')
for y in(562,564,565.2): print('y',y,'접합 살 x',[[round(s.BoundingBox().xmin,1),round(s.BoundingBox().xmax,1)] for s in g.intersect(B(83.5,103.5,y,y+.1,847.6,847.7)).Solids()])
rb=L('rear_bulkhead'); print('뒤 칸막이와 겹침',round(g.intersect(rb).Volume(),2)); t=cq.importers.importStep('/mnt/project-files/dryer24/design/step_tank/tank_body.step').val(); print('물통과',round(g.intersect(t).Volume(),2))
print('통로 넓이 mm2: 오름',7*1.9,'이음',round(3.1416*1.7**2,1),'홈 끝',7*1.3)
cq.exporters.export(cq.Workplane().add(g),'/root/mfg/check/tank/dock/housing_roof_dam.step')

for p in(.03,.045):
    for w in(18,8.4): print('압력 kPa',p*1000,'폭',w,'덮개 응력',round(p*w*w/2/.64,1),'처짐',round(p*w**4/(384*1300*.512/(12*.84)),2),'접합 1.0 벌리는 응력 MPa',round(p*w*w/12*6+p*w/2,1))
