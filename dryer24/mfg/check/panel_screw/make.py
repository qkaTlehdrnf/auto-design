# 갈고리 대신 나사 한쪽 하나 (z140): 앞판 눌림 자리 Ø13 깊이 2.2 + 모듈 앞 벽 바깥에 세로로 트인 나사 홈
import cadquery as cq,glob,os,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/'; O='/root/mfg/check/panel_screw/'; L=lambda n:cq.importers.importStep(P+n+'.step').val(); V=cq.Vector
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0)); Y=lambda r,x,z,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
bb=lambda s:[round(q,1) for q in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
fp,m=L('front_panel'),L('hp_module_lower'); Z=140
print('지금 앞판 턱',[bb(s) for s in fp.intersect(B(140,175,1,30,100,101)).Solids()],[bb(s) for s in fp.intersect(B(300,301,1,30,30,260)).Solids()])
XS=(148.4,456.6)
rl=B(144.4,146.8,3.2,17,115,155).fuse(B(144.4,150.2,15,17,115,155)); rr=rl.mirror('YZ',V(302.5,0,0))
mod=m.fuse(rl,rr).clean(); pan=fp
for x in XS: pan=pan.cut(Y(6.5,x,Z,-1,2)).fuse(Y(6.5,x,Z,0,3.0).cut(Y(5.7,x,Z,-1,2.2)).cut(Y(3.5,x,Z,-1,5)))
pan=pan.clean(); scr=[Y(5,x,Z,.3,2.2).fuse(Y(1.6,x,Z,2.2,14)) for x in XS]
iv=lambda a,b:round(a.intersect(b).Volume(),2)
print('앞판',pan.isValid(),len(pan.Solids()),'모듈',mod.isValid(),len(mod.Solids()),'원래',len(m.Solids()),'겹침',iv(pan,mod),'더한 g',round((mod.Volume()-m.Volume())*1.05e-3,1),'나사(골지름)-모듈',[iv(s,mod) for s in scr])
new=rl.fuse(rr)
for n in('harness_drive','harness_drive_cover','kick_flap','plinth_filter_cassette','hp_module_upper','base_pan'):
    s=L(n); print(n,'새 살과',iv(new,s),round(new.distance(s),1),'나사와',[round(q.distance(s),1) for q in scr],[iv(q,s) for q in scr])
for s,n in((pan,'front_panel_screw'),(mod,'hp_module_lower_screw')): cq.exporters.export(cq.Workplane().add(s),O+n+'.step')
