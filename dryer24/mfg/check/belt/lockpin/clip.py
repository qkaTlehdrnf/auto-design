import cadquery as cq,glob,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
O={}
for f in glob.glob(D+'*.step'):
    O[os.path.basename(f)[:-5]]=cq.importers.importStep(f).val()
bb=lambda s:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(s.BoundingBox())]
def near(n,R=3):
    s=O[n];b=s.BoundingBox();r=[]
    for k,q in O.items():
        if k==n: continue
        c=q.BoundingBox()
        if c.xmin>b.xmax+R or c.xmax<b.xmin-R or c.ymin>b.ymax+R or c.ymax<b.ymin-R or c.zmin>b.zmax+R or c.zmax<b.zmin-R: continue
        d=s.distance(q)
        if d<R: r.append((k,round(d,1)))
    return sorted(r,key=lambda t:t[1])
for n in ("aux_pclip","dis_pclip_2","capillary_cap"):
    print(n,bb(O[n]),near(n))
