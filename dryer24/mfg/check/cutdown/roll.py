import cadquery as cq,os,math
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
for f in sorted(os.listdir(D)):
    if not f.endswith('.step'): continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.ymax>470 and q.ymin<590 and q.zmin<480: S[f[:-5]]=(s,q)
for n in('drum_shell','drum_rear_head','rear_felt_seal','rear_duct','fan_housing_rear','pipe_discharge'):
    if n in S: q=S[n][1];print(n,[round(v) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
for side in(-1,1):
    for a in(20,25,30,35,40,45,50,55,60):
        x=300+side*298.5*math.sin(math.radians(a));z=538-298.5*math.cos(math.radians(a));o=[]
        for y0,y1 in((500,520),(525,545)):
            b=cq.Solid.makeCylinder(21,y1-y0+4,V(x,y0,z),V(0,1,0));B=b.BoundingBox();r=[]
            for n,(s,q) in S.items():
                if n.startswith('drum') or q.xmin>B.xmax+4 or q.xmax<B.xmin-4 or q.ymin>B.ymax+2 or q.ymax<B.ymin-2 or q.zmin>B.zmax+4 or q.zmax<B.zmin-4: continue
                d=b.distance(s)
                if d<4: r.append((round(d,1),n))
            o.append(((y0,y1),r[:5]))
        print(side,a,round(x),round(z),o,flush=True)
