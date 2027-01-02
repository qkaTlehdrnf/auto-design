# C 조각의 반만 파낸 자리를 메우고 접힘 R2/R4 를 넣음; 선반은 그 자리만 물림
import cadquery as cq,os
B='/mnt/project-files/dryer24/costcut/R_roller5/parts/'
O=os.path.dirname(os.path.abspath(__file__))+'/'
L=lambda n:cq.importers.importStep(B+n+'.step').val()
U=cq.Vector(.6088,0,.7934);  # 접힘과 직각 (C 의 폭)
c=L('rear_roller_bracket_c_R');s=L('rear_roller_shelf_R')
f=max((f for f in c.Faces() if f.normalAt().z>.7),key=lambda f:f.normalAt().dot(f.Center()));n=f.normalAt()
g=max((f for f in c.Faces() if f.normalAt().z<-.7),key=lambda f:f.normalAt().dot(f.Center()))
hi=n.dot(f.Center());lo=n.dot(g.Center());e=n.cross(cq.Vector(0,1,0));e=e if e.x<0 else e.multiply(-1)
ed=max((h for h in c.Faces() if h.normalAt().x>.7 and h.Area()>100),key=lambda h:h.Area());n2=ed.normalAt();s1=n2.dot(ed.Center())
print('폭',round(hi-lo,2),'끝',round(s1,2))
# 메울 조각: 폭 hi-26..hi, 끝에서 26 안쪽, y 579.8~581.8
pl=cq.Plane(origin=(n.multiply(hi-26)+n2.multiply(s1-26)).toTuple(),xDir=n.toTuple(),normal=(0,1,0))
v=pl.yDir.dot(n2)
rec=cq.Workplane(pl).rect(26,26*(1 if v>0 else -1),centered=False).extrude(2).val().translate(cq.Vector(0,579.8,0))
hole=cq.Workplane('XZ').center(557.3,360.8).circle(7.5).extrude(-600).val()
rec=rec.cut(hole)
c2=c.fuse(rec).clean()
w=cq.Workplane(obj=c2)
def pick(y,ds):
    r=[]
    for q in c2.Edges():
        m=q.Center()
        if q.geomType()=='LINE' and q.Length()>15 and abs(m.y-y)<.01 and abs(abs(q.tangentAt(.5).dot(n2))-1)<.01 and min(abs(n.dot(m)-d) for d in ds)<.05: r.append(q)
    return r
a=pick(579.8,(lo+2,hi-2));print('안 모서리',len(a));c3=c2.fillet(2,a);c2=c3
b=pick(581.8,(lo,hi));print('바깥 모서리',len(b));c3=c3.fillet(4,b)
s2=s.cut(cq.Workplane('XY').box(20,6,4,centered=False).translate((560,579.3,344)).val())
def rep(nm,x):
    print(nm,'부피',round(x.Volume()),'덩이',len(x.Solids()),'유효',x.isValid())
rep('C',c3);rep('선반 앞',s);rep('선반',s2)
for m in('rear_bulkhead','rear_roller_bracket_R','rear_roller_bracket_a_R'):
    o=cq.importers.importStep((O if m=='rear_roller_bracket_R' else B)+m+'.step').val()
    for nm,x in(('C',c3),('선반',s2)): 
        try:v=x.intersect(o).Volume()
        except Exception:v=0
        print(nm,m,'겹침',round(v,2),'거리',round(x.distance(o),2))
try:v=c3.intersect(s2).Volume()
except Exception:v=0
print('C-선반 겹침',round(v,2),'거리',round(c3.distance(s2),2))
for nm,x in(('bracket_c_v5',c3),('shelf_v5',s2)):
    for t in 'RL':
        y=x if t=='R' else x.mirror('YZ',cq.Vector(300,0,0))
        cq.exporters.export(cq.Workplane(obj=y),O+f'{nm}_{t}.step')
