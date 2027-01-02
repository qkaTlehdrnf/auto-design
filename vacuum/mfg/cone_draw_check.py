import cadquery as cq,math
V=cq.Vector
src=open('./build_cad.py').read()
i=src.index('def rev');
ns={};exec("import cadquery as cq,math\nfrom cadquery import Vector as V\n",ns)
import re
# 함수 정의와 상수만
head=src[:src.index('def air()')]
head='\n'.join(l for l in head.split('\n') if not l.startswith(('import sys','os.','sys.')))
exec(head,ns);globals().update({k:v for k,v in ns.items() if not k.startswith('__')})
L=lambda n:cq.importers.importStep(f'./{n}.step')
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector as SI
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
def cnt(w,lab):
    a=SI();a.Load(w.val().wrapped,1e-4);bad=0;tot=0;ex=[];vol=0
    for x in range(-52,53,2):
        for y in range(-52,53,2):
            a.Perform(gp_Lin(gp_Pnt(x+.13,y+.17,30),gp_Dir(0,0,1)),0,100);t=[]
            for q in sorted(a.WParameter(k+1) for k in range(a.NbPnt())):
                if not t or q-t[-1]>.05:t.append(q)
            if len(t)>=2:
                tot+=1
                if len(t)>=4:bad+=1;ex.append((round(math.hypot(x,y)),[round(30+q,1) for q in t]))
    print(lab,tot,'겹층',bad,ex[:3],ex[-2:])
def cntq(w,lab,zmax=100):
    cnt(w,lab)
def outer(T,hole):
    f=cyl(RI-.4,CT-2,CT)
    for i in range(NC):
        tf=lambda s:s.rotate((0,0,0),(0,1,0),T).translate((RC,0,CT)).rotate((0,0,0),(0,0,1),360/NC*i+25)
        f=f.union(tf(cone_body(RB+1.1,RTIP+1.0,top=6))).union(tf(box(0,8.5,RB-SW-1.1,RB+1.1,-SH-1.6,8),))
    f=f.union(cyl(24.5,46.2,47.6)).intersect(cyl(RI-.4,43.5,CT))
    return f.cut(cyl(hole,60,CT+1)) if hole else f
cnt(outer(25,0),'틈 메움'); 
for h in(28,30,31): cnt(outer(25,h),f'틈 메움 + 가운데 반지름 {h} 를 z60 위로 비움')
# 구멍을 위로 튼 핀: 축 방향으로 빠지는지 (이웃 사이클론 살과)
w=outer(25,30)
pin=[cone_tf(cone_body(RB,RTIP,ext=3,top=14),i).union(cone_tf(box(0,16,RB-SW,RB,-SH-.5,14),i)) for i in range(NC)]
for p in pin: w=w.cut(p)
print('덩이',len(w.solids().vals()),round(w.val().Volume()))
a=V(math.sin(math.radians(TILT))*math.cos(math.radians(25)),math.sin(math.radians(TILT))*math.sin(math.radians(25)),math.cos(math.radians(TILT)))
q=pin[0].val().scale(.999) if False else pin[0].val()
for t in(3,10,25,45,60): print('위로 튼 핀',t,round(sum(s.intersect(q.translate(a*t)).Volume() for s in w.solids().vals()),1))
print('핀끼리',[(t,round(pin[0].val().translate(a*t).intersect(pin[1].val().translate(V(a.x*math.cos(math.pi/6)-a.y*math.sin(math.pi/6),a.x*math.sin(math.pi/6)+a.y*math.cos(math.pi/6),a.z)*t)).Volume(),1)) for t in(0,30,60)])
