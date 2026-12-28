# 고압선 가림: 덮개의 높은 옆벽 대신 모듈 앞 벽 두 장을 앞판 가까이 (y12 → 3) 늘림. 덮개는 낮은 판만
import cadquery as cq,glob,os,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/'; O='/root/mfg/check/hvcover/'; V=cq.Vector
L=lambda n:cq.importers.importStep(P+n+'.step').val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
bb=lambda s:[round(v,1) for v in (lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
m=L('hp_module_lower'); c=L('harness_drive_cover')
e=[B(150,153,3,12.01,38,245),B(452,455,3,12.01,38,245)]
m2=m.fuse(*e).clean()
c2=c.cut(B(146,150,0,40,37.5,120)).clean()
print('모듈',m2.isValid(),len(m2.Solids()),'늘어난 g',round((m2.Volume()-m.Volume())*1.05e-3,1),'| 덮개',c2.isValid(),len(c2.Solids()),round(c.Volume()/1e3,1),'→',round(c2.Volume()/1e3,1),'cc')
for f in sorted(glob.glob(P+'*.stl')):
    n=os.path.basename(f)[:-4]; b=trimesh.load(f).bounds
    if n in('hp_module_lower','harness_drive_cover') or not(b[0][0]<460 and b[1][0]>145 and b[0][1]<18 and b[1][1]>-2 and b[0][2]<250 and b[1][2]>33): continue
    try: s=L(n)
    except Exception: print('STEP 없음',n,b.round(1).tolist()); continue
    print(n,'겹침',[round(s.intersect(q).Volume(),2) for q in e],'거리',[round(s.distance(q),1) for q in e])
print('늘린 벽-낮은 덮개',[round(c2.intersect(q).Volume(),2) for q in e],[round(c2.distance(q),2) for q in e])
for s,n in((m2,'hp_module_lower_front3'),(c2,'harness_drive_cover_low')):
    cq.exporters.export(cq.Workplane().add(s),O+n+'.step'); cq.exporters.export(cq.Workplane().add(s),O+n+'.stl',tolerance=.05,angularTolerance=.1); print(n,'물샘 없음',trimesh.load(O+n+'.stl').is_watertight)
