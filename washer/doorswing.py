"""문을 0~110도 열 때 문 부품과 앞판·조임 테·문 고무 앞쪽·잠금의 가장 가까운 거리 (메시, 0.1 mm 꼴 오차). 축 = hinge_pin 가운데"""
import json,os,numpy as np,cadquery as cq,fcl,trimesh
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); L=lambda n:cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val()
def bvh(n):
    v,f=L(n).tessellate(.1,.15); v=np.array([p.toTuple() for p in v]); f=np.array(f); m=fcl.BVHModel(); m.beginModel(len(v),len(f)); m.addSubModel(v,f); m.endModel(); return m
b=L('hinge_pin').BoundingBox(); ax,ay=(b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2; print('축',ax,ay)
D=[n for n in J if J[n]['g']=='D' and n not in('hinge_pin',)]; F=['front_panel','gasket_clamp_front','door_gasket','door_lock']
M={n:bvh(n) for n in D+F}; out={}
for f in F:
    w=[]
    for a in [0,.5,1,2,3,4,6,8]+list(range(10,111,5)):
        t=np.radians(a); best=(99,'')
        for s in (1,):
            c,q=np.cos(t),np.sin(t); R=np.array([[c,-q,0],[q,c,0],[0,0,1.]]); p=np.array([ax,ay,0]); T=fcl.Transform(R,p-R@p)
            for d in D:
                r=fcl.DistanceResult(); x=fcl.distance(fcl.CollisionObject(M[d],T),fcl.CollisionObject(M[f]),fcl.DistanceRequest(),r); best=min(best,(round(x,2),d))
        w.append((a,)+best)
    out[f]=sorted(w,key=lambda x:x[1])[:3]; print(f,'가까운 세 자리 (각도, mm, 부품):',out[f],flush=True)
json.dump(out,open(H0+'/doorswing.json','w'),ensure_ascii=False)
