import cadquery as cq,glob,os,trimesh
P='/mnt/project-files/dryer24/hp10/out/parts/'; O='/root/mfg/check/airpath_cfd/'; V=cq.Vector; L=lambda n:cq.importers.importStep(P+n+'.step').val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
c=L('harness_drive_cover').fuse(B(146.5,148.5,2.5,36.5,37.5,160)).fuse(B(141.5,148.5,35,36.5,37.5,160)).clean()
b=c.BoundingBox(); print('덮개',c.isValid(),len(c.Solids()),round(c.Volume()/1e3,1),'지금',round(L('harness_drive_cover').Volume()/1e3,1))
cq.exporters.export(cq.Workplane().add(c),O+'harness_drive_cover_z160.step'); cq.exporters.export(cq.Workplane().add(c),O+'harness_drive_cover_z160.stl',tolerance=.02)
print('물샘 없음',trimesh.load(O+'harness_drive_cover_z160.stl').is_watertight)
for f in sorted(glob.glob(P+'*.stl')):
    n=os.path.basename(f)[:-4]; q=trimesh.load(f).bounds
    if n!='harness_drive_cover' and q[0][0]<150 and q[1][0]>140 and q[0][1]<38 and q[1][1]>1 and q[0][2]<162 and q[1][2]>25:
        try: s=L(n)
        except Exception:
            print(n,'STEP 없음', q.round(1).tolist()); continue
        print(n,'겹침',round(c.intersect(s).Volume(),1),'거리',round(c.distance(s),2))
