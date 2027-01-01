"""07:34 판: 뒤판만 뗀 상태에서 뒤에서 Ø12 공구가 흔들 판·풀리 받침 면까지 곧게 닿는 자리 지도 (받침판·벨트·흔들 부품은 뺌)"""
import cadquery as cq,os
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
skip=('idler','rear_panel','drum_belt','drive_bracket','motor_swing','defl_')
for f in sorted(os.listdir(D)):
    n=f[:-5]
    if not f.endswith('.step') or any(k in n for k in skip): continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>440 and q.xmin<598 and q.ymax>386 and q.zmax>230 and q.zmin<330: S[n]=(s,q)
print(sorted(S))
X=range(450,593,8)
for z in range(238,327,8):
    row='';why={}
    for x in X:
        c=cq.Solid.makeCylinder(6,254,V(x,640,z),V(0,-1,0));B=c.BoundingBox()
        h=[n for n,(s,q) in S.items() if not(q.xmin>B.xmax or q.xmax<B.xmin or q.ymin>B.ymax or q.ymax<B.ymin or q.zmin>B.zmax or q.zmax<B.zmin) and c.distance(s)<=0]
        row+='.' if not h else str(min(len(h),9))
        for n in h: why[n]=why.get(n,0)+1
    print(z,row,why,flush=True)
