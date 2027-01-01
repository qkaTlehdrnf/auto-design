"""덮개 윗끝을 z250 → 252 로 (앞판 구멍이 z248.5 까지 커져 가림이 1.5 뿐이라). 옛 파일은 design/old/. python flap_top252.py"""
import cadquery as cq,os
D=os.path.dirname(os.path.abspath(__file__))+'/'
s=cq.importers.importStep(D+'../old/kick_flap_interlock_z250.step').val()
B=lambda a,b:cq.Workplane('XY').box(700,60,b-a,centered=(True,True,False)).translate((300,0,a)).val()
lo=s.intersect(B(0,238)); mid=s.intersect(B(238,240)); up=s.intersect(B(238,300)).translate(cq.Vector(0,0,2))
r=lo.fuse(mid,up).clean(); b=r.BoundingBox(); print('덩어리',len(r.Solids()),r.isValid(),'z',round(b.zmin,2),round(b.zmax,2),'부피',round(s.Volume()),round(r.Volume()))
cq.exporters.export(cq.Workplane().add(r),D+'kick_flap_interlock.step')
p=cq.importers.importStep(D+'../../hp10/out/parts/front_panel.step').val(); print('앞판 겹침',round(r.intersect(p).Volume(),1))
