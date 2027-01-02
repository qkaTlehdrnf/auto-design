"""문 0~107도 여닫기: 문 (D) 대 멈춘 부품 (F·B). 축 x597.5, y-22"""
import cadquery as cq,json
from multiprocessing import Pool
J=json.load(open('cad/parts.json')); SC=json.load(open('cad/screws.json'))
G={**{k:v['g'] for k,v in J.items()},**{s['name']:s['g'] for s in SC}}
L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
D=[n for n in G if G[n]=='D' and not n.startswith('scr_trim')]
def f(n):
    s=L(n); F={m:L(m) for m in ('front_panel','door_lock','door_lock_roof','door_gasket','finger_guard','hinge_fixed','hinge_tap','kick_flap','cw_front_R')}; o=[]
    for a in (0,4,8,15,25,40,60,85,100,104,107):
        t=s.rotate(cq.Vector(597.5,-22,0),cq.Vector(597.5,-22,1),a)
        for m,q in F.items():
            A,B=t.BoundingBox(),q.BoundingBox()
            if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
            v=t.intersect(q).Volume()
            if v>.5: o.append((a,m,round(v,1)))
    return n,o
if __name__=='__main__':
    with Pool(4) as p: r=[x for x in p.imap_unordered(f,D) if x[1]]
    print('걸림',len(r)); [print(x) for x in r]
