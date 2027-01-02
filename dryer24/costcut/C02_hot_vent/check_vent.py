"""새 부품 x 둘레 모든 부품 간섭·틈 (본 조립에서 빠지는 것 제외)"""
import cadquery as cq,os,json,numpy as np,sys
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('BASE',os.path.join(H,'..','..','hp10','out','parts')); D0=os.path.join(H,'..','..','hp10','out','parts')
I=lambda p: cq.importers.importStep(p).val()
def L(n):
    p=os.path.join(D,n+'.step'); return I(p if os.path.exists(p) else os.path.join(D0,n+'.step'))
J=json.load(open(H+'/parts_branch.json')); rm=set(J['_removed']); new=[n for n in J if not n.startswith('_')]
BB=json.load(open('/tmp/bb.json')); out=[]
N={n:I(f'{H}/parts/{n}.step') for n in new}
skip={'fan_housing_rear','hp_module_lower','rear_panel'}
pairs=[]
only=os.environ.get('ONLY')
for n in new:
    if only and n!=only: continue
    if n in skip: continue
    b=N[n].BoundingBox(); lo=np.array([b.xmin,b.ymin,b.zmin]);hi=np.array([b.xmax,b.ymax,b.zmax])
    for m,q in BB.items():
        q=np.array(q,float)
        if m in rm or m in new: continue
        if (q[:3]<hi+4).all() and (q[3:]>lo-4).all(): pairs.append((n,m))
    for m in new:
        if m>n or m in skip:
            if {n,m}=={'vent_rotor_closed','vent_rotor_open'}: continue
            b2=N[m].BoundingBox()
            if b2.xmin<hi[0]+4 and b2.xmax>lo[0]-4 and b2.ymin<hi[1]+4 and b2.ymax>lo[1]-4 and b2.zmin<hi[2]+4 and b2.zmax>lo[2]-4: pairs.append((n,m))
for n,m in sorted(set(pairs)):
    o=N[m] if m in N else L(m); v=N[n].intersect(o).Volume(); d=N[n].distance(o)
    if v>0.3 or d<3: out.append([n,m,round(v,1),round(d,2)])
for r in out: print(r)
if not only: json.dump(out,open(H+'/check_branch.json','w'),ensure_ascii=False,indent=1)
