"""제안: 고정 풀리 받침을 오른쪽 나사 (550,282) 둘레로 돌려 내려 둔 채 드럼을 넣고, 올려서 왼쪽 나사 (482,282) 로 잠금"""
import cadquery as cq,os,math,sign as s
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;P=(550.,282.)
def rt(p,t):
    c,q=math.cos(math.radians(t)),math.sin(math.radians(t));return(P[0]+(p[0]-P[0])*c-(p[1]-P[1])*q,P[1]+(p[0]-P[0])*q+(p[1]-P[1])*c)
m=s.rt(s.MOT,-9);keep=s.DF
for t in(0,10,20,25,30):
    s.DF=rt(keep,t);L=s.length(m);print('내림',t,'도 풀리',[round(v) for v in s.DF],'벨트 길',round(L[0]),L[1],'가장 짧은 벨트 (2179) 여유',round(2179-L[0],1))
box=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
cyl=lambda d,a,b,x,z:cq.Solid.makeCylinder(d/2,b-a,V(x,a,z),V(0,1,0))
mv=cyl(50,365,376,505,284.3).fuse(box(474,558,379,382,274,290)).fuse(cyl(44,379,382,505,284.3))
ear0=box(540,560,378,381,110,252).fuse(cyl(20,378,381,550,246))
skip=('idler','drum_belt','defl_','motor_swing','drum_motor')
S={}
for f in sorted(os.listdir(D)):
    n=f[:-5]
    if not f.endswith('.step') or any(k in n for k in skip): continue
    try: x=cq.importers.importStep(D+f).val();q=x.BoundingBox()
    except Exception: continue
    if q.xmax>440 and q.xmin<600 and q.ymax>360 and q.ymin<386 and q.zmax>60 and q.zmin<330: S[n]=x
def near(b): return sorted((round(b.distance(x),1),n) for n,x in S.items())[:4]
for t in(0,12,25): print('받침 내림',t,near(mv.rotate(V(P[0],0,P[1]),V(P[0],-1,P[1]),t)),flush=True)
H=(565.,90.)
for t in(-11,-9,0,19,21): 
    e=ear0.rotate(V(H[0],0,H[1]),V(H[0],-1,H[1]),t);print('귀',t,'당김 구멍',[round(v) for v in s.rt((550,246),t)],near(e),'받침과',round(e.distance(mv),1),flush=True)
