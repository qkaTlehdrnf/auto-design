"""거꾸로 돌 때: 아이들러 1 이 멈춤 턱까지 물러나며 내놓는 벨트를 아이들러 2 가 다 받는가"""
import sys,math
sys.path.insert(0,'/mnt/project-files/dryer24/hp10')
from beltpath import loop
C=(300,538);R=280.15;M=(525,125);r=12.15;PIV=(545,215)
I0=(505,284.3)
def rot(p,t,o=PIV): a=math.radians(t);dx,dz=p[0]-o[0],p[1]-o[1];return(o[0]+dx*math.cos(a)+dz*math.sin(a),o[1]-dx*math.sin(a)+dz*math.cos(a))
def L(i1,i2=None,d=32):
    c=[(C,R),(i1,-27.15),(M,r)]+([(i2,-(d/2+2.15))] if i2 else []);return loop(c)
print('아이들러 1 팔 각도별 길이',[(t,round(L(rot(I0,t))[1])) for t in(-12,-6,0,6,12,16)])
for nm,pts,d in(('설계 (577,380) Ø32',[(577-k,380) for k in(0,5,10,15,20)],32),('생산기술 안 z230 Ø50',[(565-k,230) for k in(0,5,10,15,20,25)],50),('z200 Ø50',[(560-k,200) for k in(0,5,10,15,20)],50)):
    for p in pts:
        try:
            _,l,w=L(I0,p,d);ok=math.dist(p,C)-d/2-278
            print(nm,p,'길이 +%.1f'%(l-L(I0)[1]),'감김',[round(x) for x in w[1:]],'드럼까지',round(ok,1),'옆판 안쪽 (x599.2)',round(599.2-p[0]-d/2,1))
        except ValueError: print(nm,p,'안 닿음')
_,l,w=L(I0);print('지금 길이',round(l),w)
# 팔 2.5 판 (폭 22) 의 휨·비틀림: 풀리 힘은 벨트 가운데 y370, 팔 판 가운데는 CAD 에서
import cadquery as cq
D='/mnt/project-files/dryer24/hp10/out/parts/';A=cq.importers.importStep(D+'idler_arm.step').val()
ys=sorted((round(f.Center().y,2),round(f.Area())) for f in A.Faces() if f.geomType()=='PLANE' and abs(f.normalAt().y)>.9 and f.Area()>500);print('팔 큰 면',ys)
ym=sum(y for y,_ in ys)/len(ys);off=abs(ym-370);b=22;t=2.5;G=79000;E_=206000
from beltpath import tangent
pts=[tangent(C,R,I0,-27.15),tangent(I0,-27.15,M,r)]
u=lambda a,b:tuple((b[i]-a[i])/math.dist(a,b) for i in(0,1))
a1,a2=u(pts[0][1],pts[0][0]),u(pts[1][0],pts[1][1]);F=(a1[0]+a2[0],a1[1]+a2[1]);f=math.hypot(*F);F=(F[0]/f,F[1]/f)
ar=u(PIV,I0);al=abs(F[0]*ar[0]+F[1]*ar[1]);pe=math.sqrt(1-al*al);Ln=math.dist(PIV,I0)
print('어긋남',round(off,2),'힘 방향',[round(x,2) for x in F],'팔과 나란한 몫',round(al,2),'직각 몫',round(pe,2),'팔 길이',round(Ln))
for N in(170,300,441,660):
    m=N*off;s=6*m*al/(b*t*t);tau=3*m*pe/(b*t*t);ph=math.degrees(m*pe*Ln/(G*b*t**3/3));be=math.degrees(m*al*Ln/(E_*b*t**3/12))
    print(N,'N: 상당 응력',round(math.sqrt(s*s+3*tau*tau)),'MPa, 비틀림',round(ph,2),'도, 휨',round(be,2),'도')
