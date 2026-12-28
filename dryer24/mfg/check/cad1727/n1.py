import trimesh,glob,os,numpy as np,fcl,json
P='/mnt/project-files/dryer24/hp10/out/parts/'
def mk(m):
    b=fcl.BVHModel(); b.beginModel(len(m.vertices),len(m.faces)); b.addSubModel(m.vertices,m.faces); b.endModel(); return fcl.CollisionObject(b,fcl.Transform())
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(P+'*.stl')}
d=json.load(open('/mnt/project-files/dryer24/hp10/out/parts.json')); print(len(M),len(d))
K=[k for k in M if any(q in k for q in('hose','siphon','harness','cord','pump','clip','drain','check','sump','divider','overflow'))]
for k in K:
    m=M[k]; v=d.get(k,{}); print(k,'단계',v.get('step'),m.bounds.round(1).tolist(),'부피',round(abs(m.volume)/1000,2),v.get('volume_cm3'))
O={k:mk(m) for k,m in M.items()}
for a in('hose_pump_out','hose_overflow','siphon_return','harness_drive','harness_ui'):
    if a not in M: continue
    A=M[a]; r=[]
    for k,m in M.items():
        if k==a or (m.bounds[0]>A.bounds[1]+8).any() or (m.bounds[1]<A.bounds[0]-8).any(): continue
        q=fcl.distance(O[a],O[k],fcl.DistanceRequest(),fcl.DistanceResult())
        if q<8: r.append((round(float(q),1),k))
    print('가까운 것',a,sorted(r)[:16])
