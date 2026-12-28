import trimesh,glob,os,numpy as np
from trimesh.collision import CollisionManager as CM
P='/mnt/project-files/dryer24/hp10/out/parts/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in sorted(glob.glob(P+'*.stl'))}
W=[k for k in M if any(w in k for w in('hose','drain','ntc_amb','siphon','pallet','motor_e','grommet','harness'))]
for k in W: print(k,M[k].bounds.round(1).tolist())
cm=CM()
for k,m in M.items(): cm.add_object(k,m)
for k in W:
    if not any(w in k for w in('hose','drain','ntc','siphon')): continue
    r=[]
    b=M[k].bounds
    for o,m in M.items():
        if o==k or (m.bounds[0]>b[1]+4).any() or (m.bounds[1]<b[0]-4).any(): continue
        c=CM(); c.add_object('a',m); d=c.min_distance_single(M[k])
        if d<4: r.append((round(d,2),o))
    print(k,sorted(r)[:12],flush=True)
out=[(k,M[k].bounds.round(1).tolist()) for k in M if M[k].bounds[0][0]<-.3 or M[k].bounds[1][0]>600.3 or M[k].bounds[1][1]>659.5]
print('밖',out)
