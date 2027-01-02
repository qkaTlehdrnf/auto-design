import sys,os
os.chdir('/root/work/h27s');sys.path.insert(0,'.');sys.argv=['x','25','mid','A','12']
import pg,probe,trimesh,cadquery as cq,numpy as np
D='/mnt/project-files/dryer27/cad/door540/';probe.H,probe.HZ=.5,1.0
r=cq.importers.importStep(D+'door_ring.step');b=r.val().BoundingBox()
print("부피 step/stl",round(r.val().Volume()),round(pg.M["door_ring"].volume),[round(v,1) for v in pg.M["door_ring"].bounds[1]],round(b.xmax,1))
M=dict(pg.M)
m=M['door_ring'].section(plane_origin=(0,0,530.3),plane_normal=(0,0,1)).vertices;k=m[:,0]>575;print(sorted({(round(float(a),1),round(float(c),1)) for a,c in m[k][:,:2]})[-12:])
m=M['finger_guard'].section(plane_origin=(0,0,530.3),plane_normal=(0,0,1)).vertices;print(sorted({(round(float(a),1),round(float(c),1)) for a,c in m[:,:2]})[:12])
for cut in(0,1.3,2.0):
    if cut:
        q=r.cut(cq.Workplane().box(20,40,74.2,centered=False).translate((585.5-cut,-30,530-37.1)));f=f'/tmp/r{cut}.stl';cq.exporters.export(q,f,tolerance=.03);M['door_ring']=trimesh.load(f,force='mesh');print(cut,'깎은 mm3',round(r.val().Volume()-sum(s.Volume() for s in q.solids().vals())))
    print(cut,[(a,d,n,min(g),max(g),at) for a,d,n,g,at in probe.run(M,pg.door,(597.5,-22.),530.,9,half=126,dias=(12,14),reach=40,back=5.6,shift=(1.1,.8,-.9),step=1.0) if n],flush=True)
