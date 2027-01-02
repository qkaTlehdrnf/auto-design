"""서비스 부서) 24인치 세탁기 W10 분해 길을 CAD 로 잼. python3 svc_access.py <washer 폴더> . 부품 STEP 을 0.3 mm 로 삼각형화해 fcl 로 닿음을 봄.
밀기: 부품 묶음을 한 방향으로 2~5 mm 씩 옮기며 남은 부품과 닿는지. 공구: 나사 머리에서 바깥으로 지름 8 mm 봉."""
import sys,os,json,contextlib,io,numpy as np,trimesh,cadquery as cq
H=sys.argv[1]; sys.path.insert(0,H); J=json.load(open(H+'/cad/parts.json')); M={}
def mesh(s): v,f=s.tessellate(.3,.3); return trimesh.Trimesh([p.toTuple() for p in v],f,process=False)
for n in J: M[n]=mesh(cq.importers.importStep(f'{H}/cad/parts/{n}.step').val())
with contextlib.redirect_stdout(io.StringIO()): import build as b
SC={s['name']:s for s in b.SCR}
def mgr(ns):
    m=trimesh.collision.CollisionManager()
    for n in ns: m.add_object(n,M[n])
    return m
def slide(mv,out,d,dist,step=3,start=0):
    """mv 를 d 로 dist 까지. 처음부터 닿아 있던 쌍은 간격 0 이라 빼지 않고 물림 깊이 0.6 넘을 때만 센다"""
    st=mgr([n for n in J if n not in out and n not in mv]); hit={}
    for n in mv:
        o=trimesh.collision.CollisionManager(); o.add_object(n,M[n])
        for k in range(start,int(dist/step)+1):
            T=np.eye(4); T[:3,3]=np.array(d)*k*step; o.set_transform(n,T)
            r,names,data=st.in_collision_other(o,return_names=True,return_data=True)
            for c in data:
                a=[x for x in c.names if x!=n]; a=a[0] if a else n
                if c.depth>.6 and (n,a) not in hit: hit[(n,a)]=k*step
    return {f'{a} x {c}':v for (a,c),v in hit.items()}
def tool(name,out,r=4,L=None,side=-1):
    s=SC[name]; a=np.array(s['ax']); p=np.array(s['p'])-a*(s['d']*.6+2); L=L or 300
    c=trimesh.creation.cylinder(r,segment=[p,p-a*L]); st=mgr([n for n in J if n not in out]); _,names=st.in_collision_single(c,return_names=True); return sorted(names)
def bb(n): return [[round(float(x),1) for x in y] for y in M[n].bounds]
TB=[n for n in J if n.startswith('transport')]
