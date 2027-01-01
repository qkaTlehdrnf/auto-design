# 마개 축 안내를 1.4 → 8 mm 로: 테 가운데 관을 아래로 늘리고 접시 가운데를 컵으로 내림 (같은 부품 수)
import cadquery as cq, importlib.util
V=cq.Vector; D='/mnt/project-files/dryer24/design/step_tank/'; O='/root/mfg/check/tank/dock/'; L=lambda f:cq.importers.importStep(D+f).val()
XC,YC=80,308; C=lambda r,a,b:cq.Solid.makeCylinder(r,b-a,V(XC,YC,a),V(0,0,1))
cage,val=L('tank_inlet_cage.step'),L('tank_inlet_valve.step')
zb=831.9
cage3=cage.fuse(C(3,zb,839.9)).cut(C(1.35,800,900)).clean()
val3=val.fuse(C(5.2,zb-2,838.5)).cut(C(3.6,zb-.5,839).cut(C(1.2,800,900))).clean()
iv=lambda a,b:round(a.intersect(b).Volume(),2)
mv=lambda d:val3.moved(cq.Location(V(0,0,-d)))
print('부피',round(cage.Volume()/1e3,2),round(cage3.Volume()/1e3,2),round(val.Volume()/1e3,2),round(val3.Volume()/1e3,2),cage3.isValid(),val3.isValid(),len(cage3.Solids()),len(val3.Solids()))
body=L('tank_body.step')
for d in(0,2.7,3.4): print('열림',d,'테',iv(mv(d),cage3),'몸체',iv(mv(d),body),'플로트',iv(mv(d),L('tank_float_insert.step')),'아래 끝 z',round(mv(d).BoundingBox().zmin,1))
for n,q in(('v3_cage',cage3),('v3_valve',val3)): cq.exporters.export(cq.Workplane().add(q),O+n+'.step')
import math
for e in(1,1.5,2):
    h=3.7; r=cq.Workplane('YZ',origin=(XC-1.5,0,0)).polyline([(YC-2.5-e-h,843+h),(YC-2.5-e,843),(YC+2.5,843),(YC+2.5+h,843+h)]).close().extrude(3)
    cq.exporters.export(r,O+f'v3_rib_front{e}.step'); print('갈비',e,'열린 마개와',iv(r.val(),mv(2.7)),'몸체와',iv(r.val(),body))
