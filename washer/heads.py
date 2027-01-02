"""나사 머리가 다른 부품과 겹치는지, 머리 밑을 받치는 살이 있는지 (잡는 부품, 축 둘레 12점). check.py 는 나사를 안 봄."""
import contextlib,io,math,cadquery as cq,occvol
with contextlib.redirect_stdout(io.StringIO()): import build as b
V=cq.Vector; bad=0
BB={n:p['s'].BoundingBox() for n,p in b.P.items()}
def near(q,c,r=7): return c.xmin-r<q.x<c.xmax+r and c.ymin-r<q.y<c.ymax+r and c.zmin-r<q.z<c.zmax+r
import re
src=open(b.__file__).read()
for s in b.SCR:
    p,a=V(*s['p']),V(*s['ax']); hs=s['s']; u=a.cross(V(.123,.77,.31)).normalized(); w=a.cross(u); d=s['d']
    # 머리 = 나사 모양에서 축 쪽을 뺀 것
    box=cq.Solid.makeCylinder(20,20,p,a*-1); head=hs.intersect(box); ov=[]
    for n,P in b.P.items():
        if near(p,BB[n]):
            v=head.intersect(P['s']).Volume()
            if v>1: ov.append((n,round(v,1)))
    hb=max((head.Volume()/math.pi/max(1e-6,1))**.5,0); ok=0; R=d/2+ (d*.9-d/2)*.6
    for k in range(12):
        t=2*math.pi*k/12; q=p+u*(R*math.cos(t))+w*(R*math.sin(t)); e=cq.Edge.makeLine(q-a*.1,q+a*.6)
        if any((lambda r: r and sum(x.Length() for x in r.Edges())>.2)(e.intersect(b.P[c]['s'])) for c in s['clamp']): ok+=1
    if ov or ok<9: bad+=1; print(s['name'],'머리 겹침',ov,'받침',ok,'/12',s['clamp'])
print('볼 것',bad,'/',len(b.SCR))
