"""인증 224절 (넷째 판 09:13 STEP, 경첩 (575,140)): 흔들 판 모터·벨트를 움직이는 범위 전체로 돌려 나머지 부품과의 거리를 잼 (CAD 07:34 판 STEP, 읽기만). 나사 STL 은 나사 줄기를 점으로"""
import cadquery as cq,os,math,json,sys
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/';sys.path.insert(0,H)
from beltpath import loop
names=list(json.load(open(H+'out/parts.json')));names=[n if isinstance(n,str) else n['name'] for n in names]
P={}
for n in names:
    try:P[n]=cq.importers.importStep(D+n+'.step').val()
    except Exception as e:print('없음',n)
b=lambda n:P[n].BoundingBox();c=lambda n:((b(n).xmin+b(n).xmax)/2,(b(n).zmin+b(n).zmax)/2)
HM=(575.,140.);M=c('drum_motor_pulley');I=c('idler_pulley');C=c('drum_shell')
Rd=b('drum_shell').xlen/2
bb=b('drum_belt');print('모터',M,'풀리 y',b('drum_motor_pulley').ymin,b('drum_motor_pulley').ymax,'고정',I,b('idler_pulley').xlen,'벨트 y',bb.ymin,bb.ymax,'x',bb.xmin,bb.xmax,'z',bb.zmin,'드럼',C,Rd)
SW=[n for n in('drum_motor','drum_motor_pulley','motor_earth_bracket','motor_earth_spring','motor_swing_plate','drum_motor_cradle','motor_swing_collar_1','motor_swing_collar_2','motor_swing_collar_3','motor_swing_collar_4','motor_swing_stop_ring','motor_swing_spring_tab') if n in P]
IGN=set(SW)|{'drum_belt','motor_swing_spring','motor_swing_damper','motor_swing_pin_rear','motor_swing_spring_legs'}
def near(s,bx,lim):
    o=[]
    for n,q in P.items():
        if n in IGN:continue
        k=q.BoundingBox()
        if k.xmin>bx.xmax+lim or k.xmax<bx.xmin-lim or k.ymin>bx.ymax+lim or k.ymax<bx.ymin-lim or k.zmin>bx.zmax+lim or k.zmax<bx.zmin-lim:continue
        d=s.distance(q)
        if d<lim:o.append((round(d,1),n))
    return sorted(o)
def rot(s,a):return s.rotate(cq.Vector(HM[0],0,HM[1]),cq.Vector(HM[0],1,HM[1]),-a)   # cq 의 +y 회전은 z->x, 설계 부호 (x->z) 와 반대
def rp(p,a):
    k,s=math.cos(math.radians(a)),math.sin(math.radians(a));return(HM[0]+(p[0]-HM[0])*k-(p[1]-HM[1])*s,HM[1]+(p[0]-HM[0])*s+(p[1]-HM[1])*k)
t=rot(P['drum_motor_pulley'],9).BoundingBox();print('부호 확인 +9:',rp(M,9),((t.xmin+t.xmax)/2,(t.zmin+t.zmax)/2))
for a in(-14.5,-13,0,13,14.5):
    print('== 각',a,'모터 중심',[round(v,1) for v in rp(M,a)])
    for n in SW:
        s=rot(P[n],a);o=near(s,s.BoundingBox(),16 if n in('drum_motor','drum_motor_pulley') else 8);print('  ',n,o[:9])
th=1.0
for a in(-14.5,-13,0,13,14.5):
    m=rp(M,a);pts,L,w=loop([(C,Rd+1.15),(I,-(25+1.15)),(m,10+1.15)],n_arc=90)
    sol=[]
    f=[p for p in pts]
    for u,v in zip(f,f[1:]+f[:1]):
        l=math.dist(u,v)
        if l<.05:continue
        sol.append(cq.Workplane('XY').box(l+.5,bb.ymax-bb.ymin,2*th).val().rotate(cq.Vector(0,0,0),cq.Vector(0,1,0),-math.degrees(math.atan2(v[1]-u[1],v[0]-u[0]))).translate(cq.Vector((u[0]+v[0])/2,(bb.ymin+bb.ymax)/2,(u[1]+v[1])/2)))
    low=[s for s in sol if s.BoundingBox().zmin<560 and s.BoundingBox().xmax>300]
    cp=cq.Compound.makeCompound(low);ign={'drum_shell','idler_pulley'}
    o=[x for x in near(cp,cp.BoundingBox(),22) if x[1] not in ign];print('벨트 각',a,'길이',round(L),'감김',[round(x) for x in w],o[:10])
