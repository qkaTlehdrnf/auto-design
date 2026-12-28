import cadquery as cq,glob
P='/mnt/project-files/dryer24/hp10/out/parts/'
L=lambda p:cq.Compound.makeCompound(cq.importers.importStep(p).solids().vals())
S={}
for f in glob.glob(P+'*.step'):
    n=f.split('/')[-1][:-5]
    if n in('ts_R_gasket','aux_condenser'): continue
    s=cq.importers.importStep(f).val(); b=s.BoundingBox()
    if b.xmin<600 and b.xmax>415 and b.ymin<520 and b.ymax>130 and b.zmin<260: S[n]=s
G=max(L(P+'ts_R_gasket.step').Solids(),key=lambda s:s.Volume()); S['gasket']=G
def ln(p,q,a):
    r={}
    for n,s in S.items():
        b=s.BoundingBox()
        if any(max(p[i],q[i])<lo or min(p[i],q[i])>hi for i,(lo,hi) in enumerate(((b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)))): continue
        e=cq.Edge.makeLine(cq.Vector(*p),cq.Vector(*q)).intersect(s).Edges()
        if e: r[n]=sorted((round(getattr(i.BoundingBox(),a+'min'),1),round(getattr(i.BoundingBox(),a+'max'),1)) for i in e)
    return r
for z in(40,70,150,230,243): print('앞쪽 z',z,'x432.4',ln((432.4,132,z),(432.4,152,z),'y'),'| x431',ln((431,132,z),(431,152,z),'y'))
for z in(38,150,243): print('뒤쪽 z',z,ln((432.4,292,z),(432.4,303,z),'y'))
print('x길 y145 z150',ln((415,145,150),(460,145,150),'x'))
print('주머니 밑',ln((431,170,15),(431,170,37),'z'))
print('모터 솔 뒤',ln((525,480,125),(525,560,125),'y'),'나사 뒤',ln((525,480,64),(525,600,64),'y'))
F=cq.importers.importStep('/tmp/dh3/front_panel.step').val()
print('창 x',sorted((round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1)) for e in cq.Edge.makeLine(cq.Vector(200,.4,800),cq.Vector(600,.4,800)).intersect(F).Edges()))
