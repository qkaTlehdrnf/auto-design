"""물통 빼기 (앞으로 0~560), 급수 다리 내리기 (위에서), 쟁반 넣기 (앞에서): 표면 점으로 겹침 깊이"""
import trimesh,numpy as np,os,sys,json
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));D=os.environ.get('BASE',os.path.join(H,'..','..','hp10','out','parts'))
def ld(p): return trimesh.load(p,process=True)
T=ld(D+'/water_tank.stl'); A=ld(H+'/parts/tank_tray.stl'); B=ld(H+'/parts/fill_bridge.stl')
parts=sorted(T.split(only_watertight=False),key=lambda m:-m.extents.prod())
def pts(ms,n):
    return np.vstack([trimesh.sample.sample_surface(m,n,seed=1)[0] for m in ms]+[m.vertices for m in ms])
def job(a):
    k,t=a
    if k=='tank': P=PT+[0,-t,0]; M=(('tank_tray',A),('fill_bridge',B))
    else: P=PB+[0,0,t]; M=(('tank_tray',A),)
    r=[]
    for n,m in M:
        lo,hi=m.bounds; q=P[((P>lo)&(P<hi)).all(1)]
        if not len(q): r.append((n,0,0)); continue
        c=m.contains(q); q=q[c]
        if not len(q): r.append((n,0,0)); continue
        d=trimesh.proximity.closest_point(m,q)[1]; i=d.argmax(); r.append((n,int(len(q)),round(float(d.max()),2),q[i].round(1).tolist()))
    return k,t,r
PT=pts([T],15000); PB=pts([B],8000)
if __name__=='__main__':
    J=[('tank',t) for t in(0,3,6,12,30,60,120,190,270,300,420,540)]+[('bridge',t) for t in(0,2,10,20,36)]
    with Pool(3) as p: R=p.map(job,J,1)
    for r in R: print(r)
    json.dump(R,open(H+'/check_motion.json','w'))
