"""드럼 뒤 롤러 받침 + 뒤벽 평판 1.2 (단순 상자, gmsh + ccx 선형). 지역 좌표: 드럼 축 (0,0), 롤러 (0,-299), 힘은 -z 로 459 N"""
import sys,cadquery as cq,numpy as np,math
src=open('/root/mfg/check/belt/fe8.py').read().split("if case.startswith('c')")[0]
case=sys.argv[1];sys.argv=['x','q_'+case,case];exec(src)
RC=299.;ro=323.;A=math.radians(52.5)
cyl=lambda x,z,R,y0,y1:cq.Solid.makeCylinder(R,y1-y0,V(x,y0,z),V(0,1,0))
new='N' in case;rig='R' in case
SC=[(-14,-292),(14,-292)]
b=[bx(-14,14,519,521,-325,-287),bx(-14,14,549,551,-325,-287),bx(-14,14,519,569,-325,-323),bx(-14,14,567,569,-325,-300),bx(-14,14,567,584.8,-302,-300),bx(-14,-12,567,584.8,-325,-300),bx(12,14,567,584.8,-325,-300),bx(-22,22,582.8,584.8,-302,-282)]
if new:   # 고친 안: 옆 살을 앞 뺨까지 잇고, 발을 바깥 (반지름 345) 까지, 나사 넷
    SC=[(-24,-292),(24,-292),(-20,-335),(20,-335)]
    b=[bx(-14,14,519,521,-325,-287),bx(-14,14,549,551,-325,-287),bx(-14,14,519,584.8,-325,-323),bx(-14,-12,519,584.8,-325,-303),bx(12,14,519,584.8,-325,-303),bx(-32,32,582.8,584.8,-343,-323),bx(-32,-12,582.8,584.8,-343,-282),bx(12,32,582.8,584.8,-343,-282)]
if 'S' in case:   # 옆판까지 잇는 2.0 선반 (옆판은 앞뒤 y 만 잡는다고 봄)
    Sx=594 if 'S' in case else 0
    sh=bx(552,596,519,584.8,352,354).fuse(bx(594,596,519,584.8,335,375))
    b.append(sh.translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5))
g=.2
k=b[0]
for q in b[1:]: k=k.fuse(q)
for y in(519,549): k=k.cut(cyl(0,-RC,4.2,y,y+2))
if 'w' in case: 
    k=k.cut(bx(-60,60,584.8-g,586,-400,-250))
    for x,z in SC: k=k.fuse(cyl(x,z,5.5,584.8-g-.5,584.8))
W=bx(330,596,584.8,586,255,620)     # 오른 아래 뒤벽, 테두리 고정
W=W.translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5)
W=W if not rig else bx(-60,60,584.8,586,-360,-262)
d=bx(-24,24,586,587.6,-302,-283) if not new else bx(-34,34,586,587.6,-345,-280)
s=W.fuse(d).fuse(k).clean();print(case,'덩이',len(s.Solids()),s.isValid())
F=459
ax=lambda U:np.hypot(U[:,0],U[:,2]+RC)
H=lambda a,c:(lambda U:(ax(U)<4.3)&(U[:,1]>a)&(U[:,1]<c))
c,si=math.cos(A),math.sin(A)
def gl(U):   # 지역 -> 전역 x,z
    x=c*U[:,0]-si*U[:,2];z=si*U[:,0]+c*U[:,2];return 300+x,538+z
p=W.BoundingBox()
t=V(0,0,-RC).transform if 0 else None
fx=(lambda U:(gl(U)[0]>595.9)|(gl(U)[0]<330.1)|(gl(U)[1]>619.9)|(gl(U)[1]<255.1)&(U[:,1]>584.5)) if not rig else (lambda U:(U[:,1]>585.9)&(U[:,1]<588))
rf,X=solve(s,[(fx,(1,2,3))]+([(lambda U:(gl(U)[0]>595.9)&(U[:,1]<582),(2,))] if 'S' in case else []),[(H(518,522),(0,0,-F/2)),(H(548,552),(0,0,-F/2))],5)
u={};m=None
for l in open(name+'.frd'):
    if l.startswith(' -4'): m=l.split()[1]
    elif l.startswith(' -1') and m=='DISP': u[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(3)]
I=np.array(list(u));D_=np.array(list(u.values()));P=X[I-1];q=np.hypot(P[:,0],P[:,2]+RC)<4.3
print('  롤러 바깥 밀림 앞/뒤 뺨',[round(float(-D_[q&(P[:,1]>a)&(P[:,1]<e)][:,2].mean()),2) for a,e in((518,522),(548,552))],'뒤벽 앞뒤 최대',round(float(np.abs(D_[(P[:,1]>584.7)][:,1]).max()),2),'힘점 전역',[round(float(v[0])) for v in gl(np.array([[0,0,-RC]]))])
