import trimesh,glob,os,numpy as np,fcl
P='/mnt/project-files/dryer24/hp10/out/parts/'
def mk(m,t=None):
    b=fcl.BVHModel(); b.beginModel(len(m.vertices),len(m.faces)); b.addSubModel(m.vertices,m.faces); b.endModel(); return fcl.CollisionObject(b,fcl.Transform(t if t is not None else np.zeros(3)))
def lo(n): return trimesh.load(P+n+'.stl')
for base,shifts in(('lint_housing',(0,-2,-4,-6,-8,-12)),('lint_filter',(0,-2,-4,-6))):
    h=lo(base); O=[]
    for f in glob.glob(P+'*.stl'):
        n=os.path.basename(f)[:-4]
        if n==base or n.startswith('lint'): continue
        m=trimesh.load(f); a,b=m.bounds
        if (a>h.bounds[1]+1).any() or (b<h.bounds[0]-[1,14,1]).any(): continue
        O.append((n,m))
    for s in shifts:
        c=mk(h,np.array([0,s,0.])); hit=[n for n,m in O if fcl.collide(c,mk(m),fcl.CollisionRequest(),fcl.CollisionResult())]
        print(base,s,hit)
b=lo('front_bulkhead'); print('앞 칸막이',b.bounds.round(1).tolist())
