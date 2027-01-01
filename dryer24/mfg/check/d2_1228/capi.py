exec(open('/root/mfg/check/d2_1228/stop.py').read().split("print([ (n")[0])
for n in BD:
    if 'capill' in n or 'drier' in n or 'dryer_f' in n or 'pipe_liquid' in n: print(n,bb(L(n)),len(L(n).Solids()))
t=L('capillary_tube'); s=L('capillary_spool')
print('관~받침 거리',round(t.distance(s),2))
b=t.BoundingBox(); O=[]
for n in BD:
    if n in('capillary_tube',) : continue
    q=bb(L(n))
    if q[0]<b.xmax+12 and q[1]>b.xmin-12 and q[2]<b.ymax+12 and q[3]>b.ymin-12 and q[4]<b.zmax+12 and q[5]>b.zmin-12:
        d=t.distance(L(n))
        if d<10: O.append((round(d,1),n))
print(sorted(O))
belt=L('drum_belt'); i=t.intersect(belt)
import OCP
from OCP.BRepExtrema import BRepExtrema_DistShapeShape as DS
for n in('drum_belt','drum_shell','evaporator','ntc_evap_in','drive_bracket'):
    d=DS(t.wrapped,L(n).wrapped); p=d.PointOnShape1(1); q=d.PointOnShape2(1); print(n,round(d.Value(),1),[round(v,1) for v in(p.X(),p.Y(),p.Z())],[round(v,1) for v in(q.X(),q.Y(),q.Z())])
