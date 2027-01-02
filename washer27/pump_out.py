"""작은 막이 판과 배수 펌프를 앞으로 곧게 뺄 때 걸리는 부품 (문턱 1 mm3). 아래 덮개·걸쇠·호스·나사는 먼저 뗌. 고무 꽂이는 꼭지가 눌러 지나가는 몫."""
import cadquery as cq,os
V=cq.Vector; L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
skip={'kick_flap','kick_latch_1','kick_latch_2','pump_hatch','hose_sump','pump','hose_emergency','hose_drain','scr_pump_1','scr_hatch_1','scr_hatch_2'}; S={}
for f in os.listdir('cad/parts'):
    n=f[:-5]
    if n in skip: continue
    s=L(n); b=s.BoundingBox()
    if b.xmax>480 and b.zmin<130 and b.ymin<200: S[n]=(s,b)
for n in('pump_hatch','pump'):
    for y in(0,2,5,10,15,25,40,70,110,170):
        t=L(n).translate(V(0,-y,0)); A=t.BoundingBox()
        for m,(s,B) in S.items():
            if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
            q=t.intersect(s); v=sum(x.Volume() for x in q.Solids())
            if v>1: b=q.BoundingBox(); print(n,-y,m,round(v),[round(c) for c in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
print('끝, 본 부품',len(S))
