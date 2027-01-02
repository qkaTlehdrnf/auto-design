import cadquery as cq,collections,math
s=cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/rear_duct.step').val()
b=s.BoundingBox();print([round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],round(s.Volume()/1000))
# y 로 빼는 금형: 법선이 y 와 거의 직각 아닌 면은 됨. 옆 구멍/언더컷 = y 방향 선이 살을 두 번 넘게 지나는 자리
import numpy as np
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector as I
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
t=I();t.Load(s.wrapped,1e-4);m={}
st=5
for x in np.arange(b.xmin+1,b.xmax,st):
    for z in np.arange(b.zmin+1,b.zmax,st):
        t.Perform(gp_Lin(gp_Pnt(x,b.ymin-5,z),gp_Dir(0,1,0)),0,200)
        y=sorted({round(t.Pnt(i).Y(),1) for i in range(1,t.NbPnt()+1)})
        if len(y)>2 and len(y)%2==0: m[(round(x),round(z))]=y
print('두 겹 자리',len(m))
# 묶기
seen=set()
for k in m:
    if k in seen: continue
    q=[k];seen.add(k);g=[]
    while q:
        a=q.pop();g.append(a)
        for dx in(-5,0,5):
            for dz in(-5,0,5):
                for ex in(-1,0,1):
                    n=(a[0]+dx+ex,a[1]+dz)
                    if n in m and n not in seen: seen.add(n);q.append(n)
    xs=[a[0] for a in g];zs=[a[1] for a in g];print(len(g),'x',min(xs),max(xs),'z',min(zs),max(zs),'보기',m[g[0]],m[g[-1]])
