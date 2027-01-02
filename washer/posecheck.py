"""동역학이 낸 실제 자세(회전 포함)로 매달린 묶음과 고정 부품의 최소 거리. 자세는 cad/poses.json, 흔들림 배수 SC."""
import json,sys,os,numpy as np,cadquery as cq,occvol,fcl
from multiprocessing import Pool
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); SC=float(sys.argv[1]) if len(sys.argv)>1 else 1.2
Q=json.load(open(H0+('/cad/poses_full.json' if sys.argv[2:]==['full'] else '/cad/poses.json'))); P0=np.array(Q['pts']); 
def rig(D):
    A=P0-P0.mean(0); B=P0+D*SC; c=B.mean(0); U,_,Vt=np.linalg.svd(A.T@(B-c)); R=Vt.T@np.diag([1,1,np.linalg.det(Vt.T@U.T)])@U.T
    return R,c-R@P0.mean(0)
def mesh(n):
    s=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val(); v,f=s.tessellate(.4,.25); v=np.array([p.toTuple() for p in v]); m=fcl.BVHModel(); m.beginModel(len(v),len(f)); m.addSubModel(v,np.array(f)); m.endModel(); return m
FX=[n for n in J if J[n]['g'] in 'FDW']; MV=[n for n in J if J[n]['g']=='M' or n=='pulley']
def work(ms):
    F={n:fcl.CollisionObject(mesh(n)) for n in FX}; out=[]
    for m in ms:
        o=fcl.CollisionObject(mesh(m)); 
        for f in FX:
            best=(1e9,None); 
            for i,(R,t) in enumerate(T):
                o.setTransform(fcl.Transform(R,t))
                r=fcl.DistanceResult(); d=fcl.distance(o,F[f],fcl.DistanceRequest(),r)
                if d<best[0]: best=(d,i)
                if best[0]<=0: break
            if best[0]<12: out.append((round(best[0],1),m,f,Q['poses'][best[1]][0],round(Q['poses'][best[1]][1])))
    return out
if len(sys.argv)>2 and sys.argv[2]!='full': Q['poses']=[('물이 끝까지 찬 고장 (인증)',0,np.tile([0,0,float(sys.argv[2])],(len(P0),1)).tolist())]   # python3 posecheck.py 1.0 -52
L=np.array([p[2] for p in Q['poses']]).reshape(len(Q['poses']),-1)   # 자세를 대표 40개로 (가장 먼 것부터)
sel=[int(np.abs(L).sum(1).argmax())]; d=np.linalg.norm(L-L[sel[0]],axis=1)
while len(sel)<min(48,len(L)): k=int(d.argmax()); sel.append(k); d=np.minimum(d,np.linalg.norm(L-L[k],axis=1))
Q['poses']=[Q['poses'][k] for k in sel]; T=[rig(np.array(p[2])) for p in Q['poses']]
if __name__=='__main__':
    print('대표 자세 사이 최대 거리(11점 합)',round(float(d.max()),1),'mm, 배수',SC)
    with Pool(3) as po: R=sorted(sum(po.map(work,[MV[i::12] for i in range(12)],1),[]))
    for r in R[:40]: print(r)
    json.dump(R,open(H0+('/cad/posecheck_full.json' if len(sys.argv)>2 else '/cad/posecheck.json'),'w'),ensure_ascii=False)
