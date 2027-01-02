import cadquery as cq,json,math,glob
V=cq.Vector;J=json.load(open('parts.json'));S={s['name']:s for s in json.load(open('screws.json'))};C={}
def L(n):
    if n not in C:C[n]=cq.importers.importStep(f'parts/{n}.step').val()
    return C[n]
def head(s):  # 나사 머리·몸 (머리 Ø2d, 높이 .7d; 축은 안쪽 방향으로 봄)
    d=s['d'];a=V(*s['ax']);p=V(*s['p']);return a,p,d
def hit(s,skip=(),th=1,names=None):
    A=s.BoundingBox();o=[]
    for n in (names or J):
        if n in skip:continue
        B=L(n).BoundingBox()
        if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax:continue
        v=s.intersect(L(n)).Volume()
        if v>th:o.append((n,round(v)))
    return o
def drv(n,rad=3.5,l=100,skip=()):
    a,p,d=head(S[n]);b=a*-1;st=p+b*(0.75*d+.5);return hit(cq.Solid.makeCylinder(rad,l,st,b),skip)
