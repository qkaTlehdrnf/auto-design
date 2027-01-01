import cadquery as cq,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
new=max(os.path.getmtime(D+f) for f in os.listdir(D) if f.endswith('.step'))
for f in sorted(os.listdir(D)):
    if not f.endswith('.step') or os.path.getmtime(D+f)<new-3600: continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>440 and q.ymin<400 and q.ymax>230 and q.zmax>15: S[f[:-5]]=(s,q)
def near(b,lim=12):
    B=b.BoundingBox();o=[]
    for n,(s,q) in S.items():
        if q.xmin>B.xmax+lim or q.xmax<B.xmin-lim or q.ymin>B.ymax+lim or q.ymax<B.ymin-lim or q.zmin>B.zmax+lim or q.zmax<B.zmin-lim: continue
        d=b.distance(s)
        if d<lim: o.append((round(d,1),n))
    return sorted(o)[:8]
bx=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
for x,y in((476,334),(470,334),(525,285),(525,280),(480,300)): print('공구 Ø9',x,y,near(cq.Solid.makeCylinder(4.5,600,V(x,y,26),V(0,0,1)),1))
print('발',near(bx(455.5,535,258,342,21.3,23.2)));print('아래 판',near(bx(460,586,292,305.2,23.3,75)));print('기둥',near(bx(497,533,304,330,23.3,256)))
