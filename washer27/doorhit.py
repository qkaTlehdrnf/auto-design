"""문 부품끼리와 문 둘레 부품의 겹침만 빠르게"""
import cadquery as cq,json
J=json.load(open('cad/parts.json')); L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
SC={s['name']:s for s in json.load(open('cad/screws.json'))}
D=[n for n in J if J[n]['g']=='D']+[n for n in SC if SC[n]['g']=='D' and 'trim' not in n]+['front_panel','door_lock','door_gasket','finger_guard','hinge_fixed','hinge_tap','door_lock_roof']+[n for n in SC if 'hfix' in n or 'earth' in n or 'tap_box' in n]+['earth_nut','guard_sleeve_x2']
S={n:L(n) for n in D}; B={n:s.BoundingBox() for n,s in S.items()}
for i,a in enumerate(D):
    for b in D[i+1:]:
        if (a in SC and SC[a]['into']==b) or (b in SC and SC[b]['into']==a): continue
        p,q=B[a],B[b]
        if p.xmin>q.xmax or q.xmin>p.xmax or p.ymin>q.ymax or q.ymin>p.ymax or p.zmin>q.zmax or q.zmin>p.zmax: continue
        c=S[a].intersect(S[b]); v=c.Volume()
        if v>.5: k=c.BoundingBox(); print(a,b,round(v,1),[round(x,1) for x in (k.xmin,k.xmax,k.ymin,k.ymax,k.zmin,k.zmax)])
print('끝')
