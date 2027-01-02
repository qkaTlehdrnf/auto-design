"""앞판 묶음을 10 올려 앞으로, 앞 가로대 끝을 오른쪽으로 밀어 위로: 걸리는 부품 (문턱 1 mm3). 앞판은 조작부·윗판·아래 덮개·고무 고리를 뺀 뒤"""
import cadquery as cq; from multiprocessing import Pool; V=cq.Vector
L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
N=['side_panel_L','side_panel_R','rail_front','rail_front_end','base_pan','front_strip','kick_shield','hose_overflow','overflow_trough','pump','dispenser_box','spring_rail_L','spring_rail_R','tub_front','cw_front_L','cw_front_R','hose_emergency','dispenser_lid']
S={n:L(n) for n in N+['front_panel','hinge_tap','door_lock']}
J=[(m,(0,0,z)) for m in('front_panel','hinge_tap','door_lock') for z in(2,6,10)]+[(m,(0,-y,10)) for m in('front_panel','hinge_tap','door_lock') for y in(2,5,9,15)]+[('rail_front_end',(x,0,0)) for x in(3,8,12.5)]+[('rail_front_end',(12.5,0,z)) for z in(3,8,20)]
def f(j):
    m,d=j; t=S[m].translate(V(*d)); A=t.BoundingBox(); o={}
    for n in N:
        if n==m: continue
        B=S[n].BoundingBox()
        if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
        q=t.intersect(S[n]); v=sum(s.Volume() for s in q.Solids())
        if v>1: b=q.BoundingBox(); o[n]=(round(v),[round(c) for c in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
    return m,d,o
if __name__=='__main__':
    with Pool(2) as p: [print(*r,flush=True) for r in p.imap(f,J,1)]
