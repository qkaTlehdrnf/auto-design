import json,trimesh,numpy as np
from trimesh.collision import CollisionManager
O='/tmp/hp2/hp2/out/parts/'; P=json.load(open('/tmp/hp2/hp2/out/parts.json')); F=json.load(open('/tmp/hp2/hp2/out/fasteners.json'))
F=F if isinstance(F,list) else list(F.values())
fs=[f for f in F if any(k in f['name'] for k in('scr_pal','scr_mod_141','scr_mod_464'))]
print(json.dumps(fs[0],ensure_ascii=False)[:500])
import os
base=[n for n,p in P.items() if (p['step']<=8 or p['module']=='M3') and os.path.exists(O+n+'.stl') and not n.startswith('scr')]
steps={n:P[n]['step'] for n in P}
print([n for n in base if P[n]['step']>8])
cm=CollisionManager()
fn={f['name'] for f in F}
for n in base:
    if n in fn: continue
    try: cm.add_object(n,trimesh.load(O+n+'.stl'))
    except Exception as e: print(n,e)
def cyl(a,b,r): return trimesh.creation.cylinder(radius=r,segment=[a,b],sections=24)
for f in fs:
    p=np.array(f.get('pos') or f.get('at') or f.get('p'),float); d=np.array(f.get('dir') or f.get('axis') or f.get('d'),float); u=-d/np.linalg.norm(d)
    hd=f.get('head_h',3.5)
    res=[]
    for r in(3.5,4,5,6):
        for L in(25,70,150,400):
            h,nm=cm.in_collision_single(cyl(p+u*(hd+.6),p+u*(hd+.6+L),r),return_names=True)
            if h: res.append((2*r,L,sorted(nm)[:3])); break
        else: res.append((2*r,'ok'))
    print(f['name'],p,u,res)
print('---')
pal=trimesh.load(O+'hp_pallet.stl'); aux=trimesh.load(O+'aux_bracket.stl'); bp=trimesh.load(O+'base_pan.stl')
print('pallet',pal.bounds.round(1).tolist(),'aux',aux.bounds.round(1).tolist())
def hits(m,x,y):
    l,_,_=m.ray.intersects_location([[x,y,120]],[[0,0,-1]]); return sorted(round(float(q[2]),1) for q in l if q[2]<30)
cand=[]
for x in range(446,599,3):
    for y in list(range(20,320,4))+list(range(500,636,3)):
        if cm.in_collision_single(cyl((x,y,27),(x,y,440),6.5)): continue
        a=[hits(pal,x+dx,y+dy) for dx,dy in((0,0),(5,0),(-5,0),(0,5),(0,-5))]; b=[hits(aux,x+dx,y+dy) for dx,dy in((0,0),(5,0),(-5,0),(0,5),(0,-5))]
        if all(a) or all(b): cand.append((x,y,'pal' if all(a) else 'aux'))
for k in('pal','aux'):
    c=[q for q in cand if q[2]==k]; print(k,len(c)); 
    if c:
        import collections
        d=collections.defaultdict(list); [d[y].append(x) for x,y,_ in c]
        for y in sorted(d): print(y,min(d[y]),max(d[y]),len(d[y]),end=' | ')
        print()
print('+++')
def cr(m,x,y,w): return all(hits(m,x+a,y+b) for a,b in((0,0),(w,0),(-w,0),(0,w),(0,-w)))
print('rear-left pallet',[(x,y) for x in range(462,515,2) for y in range(174,200,2) if cr(pal,x,y,5) and not cm.in_collision_single(cyl((x,y,27),(x,y,440),6))])
for r in(3.5,4,5,6): print('aux r',r,[(x,y) for x in range(466,598,2) for y in range(584,636,2) if cr(aux,x,y,3) and not cm.in_collision_single(cyl((x,y,29),(x,y,440),r))][:60])
