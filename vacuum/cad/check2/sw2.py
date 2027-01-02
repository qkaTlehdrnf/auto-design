import check as C, sys, math, numpy as np, manifold3d as m3, cadquery as cq
from check import R,bbo
from sw_setup import setup
from concurrent.futures import ProcessPoolExecutor
STEP=float(sys.argv[2])
def tom(q):
    for tol in (.01,.02,.005):
        v,t=q.tessellate(tol,.1); V=np.array([p.toTuple() for p in v]); u,i=np.unique(np.round(V,5),axis=0,return_inverse=True); f=i.ravel()[np.array(t)]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
        try: return m3.Manifold(m3.Mesh(u.astype(np.float32),f.astype(np.uint32)))
        except Exception:
            try: me=m3.Mesh(V.astype(np.float32),np.array(t).astype(np.uint32)); me.merge(); return m3.Manifold(me)
            except Exception: pass
MM={}
def M(n):
    if n not in MM:
        out=[]; bx=lambda a,b:cq.Workplane().box(2000,400,b-a,centered=(True,True,False)).translate((0,0,a)).val()
        for q in C.L(n).Solids():
            m=tom(q)
            if m is None:
                zc0={'shroud_core':[[-90,37.95,38.05,60]],'rear_L':[[-60,z_,200] for z_ in (64.70,64.64,64.6,64.0,64.9)],'fh_hose':[[-60,38.03,200],[-60,37.68,200],[-60,37.6,37.75,200],[-60,20,37.5,37.8,60,200],[-60,30,45,200]]}[n]
                best=None
                for zc in zc0:
                    o_=[(p.Volume(),tom(p)) for a,b in zip(zc,zc[1:]) for p in q.intersect(bx(a,b)).Solids()]; bad_=sum(x[0] for x in o_ if x[1] is None)
                    if best is None or bad_<best[0]: best=(bad_,o_)
                    if bad_==0: break
                out+=best[1]
            else: out.append((q.Volume(),m))
        for o in out:
            if o[1] is None: print('메시 안 됨',n,round(o[0],1),flush=True)
        MM[n]=[o[1] for o in out if o[1] is not None]
    return MM[n]
def bb(m): b=m.bounding_box(); return (b[0],b[3],b[1],b[4],b[2],b[5])
def run(t):
    nm,(grp,vec,n,step,rot),sk=t; W={}; oth=[k for k in R if k not in grp]
    if isinstance(vec[0],tuple):
        pts=[(0,0,0)]+list(vec); path=[tuple(np.array(p)+(np.array(q)-np.array(p))*k/4) for p,q in zip(pts,pts[1:]) for k in range(1,5)]
    else: path=[tuple(v*d for v in vec) for d in np.arange(STEP,n*step+1e-6,STEP)]
    for g in grp:
        for m0 in M(g):
            if rot: m0=m0.rotate((0,0,rot))
            if 'cup' in grp: m0=m0.translate((-3,0,0))
            for p in path:
                m=m0.translate(tuple(float(c) for c in p)); b=bb(m)
                for o in oth:
                    if bbo(b,R[o]['bb']):
                        v=sum((m^x).volume() for x in M(o))
                        if v>.05:
                            w=W.setdefault((g,o),[0,None,0]); w[2]+=1
                            if v>w[0]: w[0]=v; w[1]=tuple(round(float(c),1) for c in p)
    return nm,[(k[0],k[1],round(v[0],2),v[1],v[2],k[1] in sk) for k,v in W.items()],len(path)
if __name__=='__main__':
    sw,skip=setup(); T=[(k,v,skip.get(k,[])) for k,v in sw.items()]
    with ProcessPoolExecutor(4) as ex:
        for nm,w,n in ex.map(run,T):
            print('##',nm,'자리',n)
            for x in sorted(w,key=lambda x:-x[2]):
                if not x[5]: print('   ',x[:5])
            print('    뗀 것으로 본 부품:',sorted({(x[1],max(y[2] for y in w if y[1]==x[1])) for x in w if x[5]}),flush=True)
