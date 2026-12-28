# 물 구멍을 플로트 통에서 떼어 통 윗면 (XC,308) 에 두는 안: 고정 갈비 + 접시 마개
import cadquery as cq,numpy as np
V=cq.Vector; D='/mnt/project-files/dryer24/design/step_tank/'; L_=lambda p:cq.importers.importStep(p).val()
XC,YC,R,HEAD=80,308,7.5,845.7
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0)); C=lambda r,z0,z1,x=XC,y=YC:cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
body=L_(D+'cand_6f/tank_body.step'); ins=L_(D+'cand_6f/tank_float_insert.step'); lid=L_(D+'tank_lid.step'); fl=L_(D+'tank_float_disc.step')
iv=lambda a,b:round(a.intersect(b).Volume(),2)
# 마개 묶음: Ø26 테 (윗면 842), 통 구멍 Ø22, 막는 면 838.5
cage=C(13,840.8,842).fuse(C(11,838.5,842)).cut(C(R,800,900)); hole=C(11.2,800,900)
for a in(30,150,270): cage=cage.fuse(B(XC+2,XC+R+.4,YC-.6,YC+.6,838.5,839.9).rotate(V(XC,YC,0),V(XC,YC,1),a))
cage=cage.fuse(C(3,838.5,839.9)).cut(C(1.35,800,900))
val=lambda dz:C(9,837-dz,838.5-dz).fuse(C(1.2,838.4-dz,HEAD-dz)).fuse(C(2.6,HEAD-1.2-dz,HEAD-dz))
T4=np.tan(np.radians(40)); rib=cq.Workplane('YZ',origin=(XC-1.5,0,0)).polyline([(YC-2.5-2.6/T4,845.6),(YC-2.5,843),(YC+2.5,843),(YC+2.5+2.6/T4,845.6)]).close().extrude(3).val()   # QA: 10 mm 안에 닫힘
for d in (0,2,4,6,7,8,8.5,9,10):
    lo,hi=0,3.3
    for _ in range(9):
        q=(lo+hi)/2
        if rib.intersect(val(q).moved(cq.Location(V(0,-d,0)))).Volume()>1e-4: lo=q
        else: hi=q
    print('서랍을 뺀 거리',d,'열림',round(hi,2))
top=body.intersect(B(XC-16,XC+16,0,561,841,850))
print('윗면 살 두께', [round(e.Length(),2) for e in cq.Edge.makeLine(V(XC+12,YC,800),V(XC+12,YC,850)).intersect(body).Edges()], '몸체와 테 자리 겹침 (홈으로 파야 하는 양)',iv(C(13,840.8,842),body))
for dz in(0,2.7,3.2): print('열림',dz,'마개-몸체',iv(val(dz),body.cut(hole)),'마개-플로트 통',iv(val(dz),ins),'마개-테',iv(val(dz),cage),'마개-뚜껑',iv(val(dz),lid))
print('테-플로트 통',iv(cage,ins),'테-뚜껑',iv(cage,lid),'뚜껑 윗면',round(lid.BoundingBox().zmax,2),'테-플로트 통 거리',round(cage.distance(ins),2),'뚜껑과',round(cage.distance(lid),2))
# 끼우는 길에서 갈비가 쓸고 가는 자리 (통 기준 y 296~561) 에 튀어나온 것
sw=B(XC-2.2,XC+2.2,YC-6,561,842.5,846); print('갈비 (가장 낮을 때 842.5) 길의 겹침: 몸체',iv(sw,body),'플로트 통',iv(sw,ins),'뚜껑',iv(sw,lid))
sw2=B(XC-3,XC+3,0,YC,842.05,846); print('축 머리보다 앞 통 윗면 위 것',iv(sw2,body))
fr=max(q for q in [s.Volume() for s in [body.intersect(B(XC-9,XC+9,YC-9,YC+9,826,838.4))]]) ; print('마개 아래 12 mm 안의 통 살',round(fr,1))
import os; os.makedirs('/root/mfg/check/tank/dock',exist_ok=True)
for n,q in dict(v2_cage=cage,v2_valve_closed=val(0),v2_valve_open27=val(2.7),v2_rib=rib).items(): print(n,q.isValid(),len(q.Solids()),round(q.Volume()/1e3,2)); cq.exporters.export(cq.Workplane().add(q),f'/root/mfg/check/tank/dock/{n}.step')
print('갈비-열린 마개',iv(rib,val(2.7)),'갈비-테',iv(rib,cage))
a=fl.BoundingBox(); print('플로트 단면 cm2',round((fl.Volume()+9.6*11.6*7.6)/1500,2))
