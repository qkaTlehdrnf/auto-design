import cadquery as cq,glob,os
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
S={}
for f in glob.glob(p+'*.step'):
    s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.xmin<440 and b.xmax>160 and b.ymin<142 and b.ymax>2 and b.zmin<262 and b.zmax>30: S[os.path.basename(f)[:-5]]=s
for x in(200,300,400):
  for y in(20,60,90,103,110,118,123,130,138):
    r=[]
    ln=cq.Edge.makeLine(V(x,y,225),V(x,y,262))
    for n,s in S.items():
        c=s.intersect(ln) if ln.distance(s)<1e-6 else None
        if c is not None and c.Edges():
            for e in c.Edges(): b=e.BoundingBox(); r.append((round(b.zmin,1),round(b.zmax,1),n))
    print(x,y,sorted(r))
