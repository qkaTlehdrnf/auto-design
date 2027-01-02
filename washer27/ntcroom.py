import json; exec(open('b_head.py').read())
L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
J=json.load(open('cad/parts.json')); S={n:L(n) for n in J}
for x in (419,412,267,274):
  for z in (211,):
    e=yc(13,58,83.9,x,z); e2=yc(8,87.1,125,x,z); o=[]
    for n,s in S.items():
        for q in (e,e2):
            A,B=q.BoundingBox(),s.BoundingBox()
            if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
            d=q.distance(s)
            if d<6: o.append((n,round(d,1)))
    print(x,z,o)
