"""세제함 통 꺼내는 길: 윗판, 서랍, 앞 가로대 왼쪽 도막, 급수 호스를 뗀 뒤 오른쪽 9 -> 위 105. 세제함 호스는 늘어난 채 따라 올라와 위에서 조임쇠를 풂"""
import json,os,trimesh,numpy as np,fcl,cadquery as cq,sys
H0=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H0+'/cad/parts.json')); MV=['dispenser_box','dispenser_lid']; OFF={'top_panel','rail_strap','drawer','drawer_front','hose_inlet','hose_disp',*MV}
def mesh(n):
    v,f=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val().tessellate(.15,.2); v=np.array([p.toTuple() for p in v]); m=fcl.BVHModel(); m.beginModel(len(v),len(f)); m.addSubModel(v,np.array(f)); m.endModel(); return m,v.min(0),v.max(0)
M=[mesh(n) for n in MV]; lo=np.min([m[1] for m in M],0)-15; hi=np.max([m[2] for m in M],0)+[15,15,110]; R=[]
for n in J:
    if n in OFF or J[n]['g']=='T': continue
    b=cq.importers.importStep(f'{H0}/cad/parts/{n}.step').val().BoundingBox()
    if b.xmax<lo[0] or b.xmin>hi[0] or b.ymax<lo[1] or b.ymin>hi[1] or b.zmax<lo[2] or b.zmin>hi[2]: continue
    F=fcl.CollisionObject(mesh(n)[0]); best=(99,0)
    for p in [(x,0,0) for x in np.arange(0,9.1,1)]+[(9,0,z) for z in np.arange(1,106,2)]:
        for m,_,_ in M:
            o=fcl.CollisionObject(m,fcl.Transform(np.eye(3),np.array(p,float))); d=fcl.distance(o,F,fcl.DistanceRequest(),fcl.DistanceResult())
            if p!=(0,0,0) and d<best[0]: best=(round(d,2),tuple(float(q) for q in p))
    R.append((best[0],n,best[1]))
R.sort(); print('가까운 것 (mm, 부품, 자리)',R[:8]); json.dump(R,open(H0+'/cad/disp_out.json','w'),ensure_ascii=False)
