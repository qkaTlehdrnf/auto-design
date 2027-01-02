import check as C, json, sys, os, itertools, numpy as np, trimesh, manifold3d as m3, cadquery as cq, pickle
from concurrent.futures import ProcessPoolExecutor
def mk(n):
    s=cq.importers.importStep(f'out/parts/{n}.step').val(); out=[]
    for q in s.Solids():
        best=None
        for tol in (.01,.02,.005,.03):
            q2=q.copy(); v,t=q2.tessellate(tol,.1); V=np.array([p.toTuple() for p in v]); t=np.array(t)
            for dg in (5,4,3,6):
                u,inv=np.unique(np.round(V,dg),axis=0,return_inverse=True); f=inv.ravel()[t]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
                try: m=m3.Manifold(m3.Mesh(u.astype(np.float32),f.astype(np.uint32))); st=str(m.status()); vol=m.volume()
                except Exception as e: st='ERR '+str(e); vol=0
                best=(u,f,st,vol,q.Volume(),tol)
                if 'No error' in st: break
            if 'No error' not in best[2]:
                try:
                    me=m3.Mesh(V.astype(np.float32),t.astype(np.uint32)); me.merge(); m=m3.Manifold(me); w=m.to_mesh(); print(n,tol,'merge',m.status(),round(m.volume(),1)); best=(np.asarray(w.vert_properties)[:,:3],np.asarray(w.tri_verts),str(m.status()),m.volume(),q.Volume(),tol); vol=m.volume()
                except Exception as e: print(n,tol,e)
            if 'No error' in best[2] and abs(vol-best[4])<max(2,.01*best[4]): break
        out.append(best)
    return n,out
if __name__=='__main__':
    ns=list(C.R)
    with ProcessPoolExecutor(4) as ex: D=dict(ex.map(mk,ns))
    pickle.dump(D,open('/tmp/ov.pkl','wb'))
    for n in ns:
        for i,o in enumerate(D[n]):
            if 'No error' not in o[2] or abs(o[3]-o[4])>max(2,.005*o[4]): print('메시 나쁨',n,i,o[2],round(o[3],1),round(o[4],1),o[5])
    M={n:[m3.Manifold(m3.Mesh(o[0].astype(np.float32),o[1].astype(np.uint32))) for o in D[n] if 'ERR' not in o[2]] for n in ns}
    k=0
    for a,b in itertools.combinations(ns,2):
        if not C.bbo(C.R[a]['bb'],C.R[b]['bb'],.1): continue
        k+=1; v=sum((x^y).volume() for x in M[a] for y in M[b])
        if v>.5: print(a,b,round(v,2))
    print('쌍',k)
