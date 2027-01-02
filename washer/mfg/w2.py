"""세탁기 2차: 이음 홈, 실 자리, 클립, 나사 공구 길 (모든 나사, 머리 쪽 Ø 머리+1, 길이 90), 조립된 상태"""
import cadquery as cq,json,math,glob,os,re
V=cq.Vector;D='/mnt/project-files/washer/cad/parts/'
T={os.path.basename(f)[:-5]:cq.importers.importStep(f).val() for f in glob.glob(D+'*.step')}
CX,CZ=300,440
def ray(s,y,a,r0=20,r1=290):
    ar=math.radians(a);o=[]
    e=cq.Edge.makeLine(V(CX+r0*math.cos(ar),y,CZ+r0*math.sin(ar)),V(CX+r1*math.cos(ar),y,CZ+r1*math.sin(ar))).intersect(s)
    for q in (e.Edges() if e else []):
        b=q.BoundingBox();c=[math.hypot(x-CX,z-CZ) for x,z in((q.startPoint().x,q.startPoint().z),(q.endPoint().x,q.endPoint().z))];o.append((round(min(c),1),round(max(c),1)))
    return sorted(o)
for y in(277,278.5,279.5,280.5,281.5,283,284,285): print('이음',y,'앞',ray(T['tub_front'],y,40,250),'뒤',ray(T['tub_rear'],y,40,250),'고무',ray(T['tub_gasket'],y,40,250))
def ax(s,r,a): 
    ar=math.radians(a);x,z=CX+r*math.cos(ar),CZ+r*math.sin(ar);e=cq.Edge.makeLine(V(x,420,z),V(x,560,z)).intersect(s)
    return sorted((round(q.BoundingBox().ymin,1),round(q.BoundingBox().ymax,1)) for q in e.Edges()) if e else []
for r in(39.5,42,45,48,52,56): print('허브 둘레 반지름',r,'수지',ax(T['tub_rear'],r,90),'통',ax(T['bearing_housing'],r,90))
print('실~수조',round(T['shaft_seal'].distance(T['tub_rear']),3),'실~축',round(T['shaft_seal'].distance(T['shaft']),3),'앞 베어링~통',round(T['bearing_front'].distance(T['bearing_housing']),3))
for n in('bearing_spacer','shaft_seal','pulley','tub_gasket','tub_clip_Rb','motor_sleeve_1','hinge_door'): b=T[n].BoundingBox();print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for a in('tub_clip_Rb','tub_clip_Rt'): print(a,[(k,round(T[a].distance(T[k]),1)) for k in T if k!=a and T[a].distance(T[k])<6])
# 나사
src=open('/mnt/project-files/washer/cad/parts.json').read();
import sys;sys.path.insert(0,'/tmp/w2/wb')
import contextlib,io
os.chdir('/tmp/w2/wb')
with contextlib.redirect_stdout(io.StringIO()): import build as b
print(b.SCR[0])
bad=[]
for s in b.SCR:
    p,a=V(*s['p']),V(*s['ax']).normalized();r=s.get('hd',8)/2+.5
    t=cq.Solid.makeCylinder(r,90,p-a*(s.get('hh',3)+.3),a*-1)
    h=[k for k,q in b.P.items() if t.distance(q['s'])<.2 and not k.startswith('scr')]
    print(s['name'],[round(v,1) for v in s['p']],s['ax'],h)
