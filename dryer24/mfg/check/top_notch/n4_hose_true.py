import trimesh,glob,os,numpy as np
from trimesh.collision import CollisionManager as CM
P='/mnt/project-files/dryer24/hp10/out/parts/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in sorted(glob.glob(P+'*.stl'))}
R=dict(pump=[(125,340,105),(125,340,135),(60,340,135),(60,615,135),(12,615,135),(12,615,812),(12,608,812),(100,608,812),(100,608,800),(100,614,800)],fill=[(45,630,800),(45,563,800)],overflow=[(30,470,646),(30,470,640),(13,470,640),(13,470,100),(13,370,100),(112,370,100),(112,370,84)])
vol=lambda n:sum(abs(M[k].volume) for k in M if k==n)/1e3
for n,k in(('pump','hose_pump_out'),('fill','hose_fill'),('overflow','hose_overflow')):
    p=R[n]; L=sum(np.linalg.norm(np.subtract(a,b)) for a,b in zip(p,p[1:])); print(n,'길이',round(L),'있어야 할 부피',round(L*np.pi*(16-6.25)/1e3,1),'STL',round(vol(k),1),'속 물 mL',round(L*np.pi*6.25/1e3,1))
    for a,b in zip(p,p[1:]):
        c=trimesh.creation.cylinder(radius=4,segment=[a,b],sections=24); r=[]
        for o,m in M.items():
            if o.startswith(('hose','drain','siphon')) or (m.bounds[0]>c.bounds[1]+5).any() or (m.bounds[1]<c.bounds[0]-5).any(): continue
            q=CM(); q.add_object('a',m); d=q.min_distance_single(c)
            if d<5: r.append((round(float(d),1),o))
        print('  ',a,b,sorted(r)[:8],flush=True)
