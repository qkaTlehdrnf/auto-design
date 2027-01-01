"""넷째 판 (09:13) STEP: 흔들기 부딪침, 귀 길, 받침판 남은 살, 스프링 자리, 걸기 여유. 각도 + 반시계"""
import cadquery as cq,os,math
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;H=(575.,140.)
stale=('idler_arm','idler_stop','idler_torsion');S={}
for f in sorted(os.listdir(D)):
    n=f[:-5]
    if not f.endswith('.step') or any(k in n for k in stale): continue
    try: s=cq.importers.importStep(D+f).val();q=s.BoundingBox()
    except Exception: continue
    if q.xmax>440 and q.ymax>340 and q.ymin<645 and q.zmin<320: S[n]=(s,q)
R=lambda b,t,P=H:b.rotate(V(P[0],0,P[1]),V(P[0],-1,P[1]),t)
def rp(p,t,P=H):
    c,q=math.cos(math.radians(t)),math.sin(math.radians(t));return(P[0]+(p[0]-P[0])*c-(p[1]-P[1])*q,P[1]+(p[0]-P[0])*q+(p[1]-P[1])*c)
mv=[n for n in S if n.startswith(('drum_motor','motor_earth','motor_swing_plate','motor_swing_collar','motor_swing_stop','motor_swing_spring_tab'))]
fx={n:v for n,v in S.items() if n not in mv and n!='drum_belt'}
def near(b,skip=(),k=3):
    B=b.BoundingBox();o=[]
    for n,(s,q) in fx.items():
        if n in skip: continue
        if q.xmin>B.xmax+25 or q.xmax<B.xmin-25 or q.ymin>B.ymax+25 or q.ymax<B.ymin-25 or q.zmin>B.zmax+25 or q.zmax<B.zmin-25: continue
        d=b.distance(s);o.append((round(d,1),round(b.intersect(s).Volume()) if d<1e-3 else 0,n))
    return sorted(o)[:k]
print('움직이는 것',mv)
for t in(-14.5,0,14.5):
    for n in mv: print(t,n,near(R(S[n][0],t)),flush=True)
cyl=lambda d,a,b,x,z:cq.Solid.makeCylinder(d/2,b-a,V(x,a,z),V(0,1,0))
print('스프링~',near(S['motor_swing_spring'][0],k=5))
for d in(40,44): 
    for y1 in(563,575,586,600,615,640): print('스프링 자리 Ø',d,'y518~',y1,[n for dd,v,n in near(cyl(d,518,y1,*H),('motor_swing_spring','motor_swing_spring_legs','motor_swing_pin_rear','motor_swing_post'),9) if dd==0],flush=True)
for t in(-14.5,-13,0,14.5):
    p=rp((525,240),t);print('귀',t,[round(v,1) for v in p],'뒤 Ø12 길 막음',[n for d,v,n in near(cyl(12,386,640,*p),('rear_panel',),9) if d==0],flush=True)
for z in(282,):
    for x in(482,550): print('나사',x,[n for d,v,n in near(cyl(12,386,640,x,z),('rear_panel',),9) if d==0])
db=S['drive_bracket'][0];q=db.BoundingBox();print('받침판',[round(v) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
for z in range(215,272,6):
    sl=db.intersect(cq.Workplane('XY').box(400,2.8,.5).translate((500,383.5,z)).val());print(z,[(round(a.BoundingBox().xmin),round(a.BoundingBox().xmax)) for a in sl.Solids()])
pl=S['motor_swing_plate'][0]
for n,s in(('판',pl),('받침판',db)): print(n,'구멍',sorted({(round(f.BoundingBox().center.x,1),round(f.BoundingBox().center.z,1),round(f.BoundingBox().xlen,1)) for f in s.Faces() if f.geomType()=='CYLINDER' and abs(f.BoundingBox().xlen-f.BoundingBox().zlen)<.2 and f.BoundingBox().ylen<5 and f.BoundingBox().xlen<26}))
