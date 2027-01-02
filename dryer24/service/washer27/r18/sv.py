import cadquery as cq,json,math,os
V=cq.Vector;J=json.load(open('cad/parts.json'));S={s['name']:s for s in json.load(open('cad/screws.json'))}
C={}
def L(n):
    if n not in C:
        for d in('cad/parts','all'):
            f=f'{d}/{n}.step'
            if os.path.exists(f): C[n]=cq.importers.importStep(f).val();break
        else: C[n]=None
    return C[n]
def hit(s,skip,names,th=1):
    A=s.BoundingBox();o=[]
    for n in names:
        if n in skip:continue
        x=L(n)
        if x is None: continue
        B=x.BoundingBox()
        if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax:continue
        v=s.intersect(x).Volume()
        if v>th:o.append((n,round(v)))
    return o
ALL=list(J)+list(S)
