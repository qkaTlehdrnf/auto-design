"""롤러 받침 2판: build_roller.py 치수 그대로 (단순 상자). case: B=발 전체 붙음, W=나사 셋 자리만 붙음, F=선반에 접은 날개"""
import sys,cadquery as cq,numpy as np,math
src=open('/root/mfg/check/belt/fe8.py').read().split("if case.startswith('c')")[0]
case=sys.argv[1];sys.argv=['x','q_'+case,case];exec(src)
RC=303.;ro=331.;A=math.radians(52.5)
cyl=lambda x,z,R,y0,y1:cq.Solid.makeCylinder(R,y1-y0,V(x,y0,z),V(0,1,0))
SC=[(-14,-292),(14,-292),(16,-312)]
if '4' in case: SC.append((-20,-335))
if '5' in case: SC=[(-14,-292),(14,-292),(20,-335)]
g=.4 if 'W' in case else 0
yf=584.8-g
b=[bx(-30,30,519,521,-333,-289),bx(-30,30,549,551,-333,-289),bx(-30,30,519,569,-333,-331),bx(-30,30,567,569,-333,-300),
   bx(-30,-28,519,yf,-333,-300),bx(28,30,519,yf,-333,-300),bx(-30,30,567,yf,-302,-300),bx(-30,30,582.8-g,yf,-343,-282)]
if 'n' not in case:
    sh=bx(560,599.2,519,583,345,347).fuse(bx(597.2,599.2,519,583,347,376))
    sh=sh.translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5)
    sh=sh.cut(bx(-60,60,500,600,-331.5,-200))
    sh=max(sh.Solids(),key=lambda q:q.Volume()); b.append(sh)
k=b[0]
for q in b[1:]: k=k.fuse(q)
for y in(519,549): k=k.cut(cyl(0,-RC,4.2,y,y+2))
if g:
    for x,z in SC: k=k.fuse(cyl(x,z,5.5,yf-.5,585.0))
W=bx(330,596,584.8,586,255,620).translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5)
d=bx(-30,30,586,587.6,-343,-283)
s=W.fuse(d).fuse(k).clean();print(case,'덩이',len(s.Solids()),s.isValid(),flush=True)
F=459
ax=lambda U:np.hypot(U[:,0],U[:,2]+RC)
H=lambda a,c:(lambda U:(ax(U)<4.3)&(U[:,1]>a)&(U[:,1]<c))
c,si=math.cos(A),math.sin(A)
def gl(U):
    x=c*U[:,0]-si*U[:,2];z=si*U[:,0]+c*U[:,2];return 300+x,538+z
fx=lambda U:((gl(U)[0]>595.9)|(gl(U)[0]<330.1)|(gl(U)[1]>619.9)|(gl(U)[1]<255.1))&(U[:,1]>584.5)
sc=lambda U:(gl(U)[0]>599.1)&(U[:,1]<583.1)&(np.hypot(gl(U)[1]-366,np.minimum(abs(U[:,1]-530),abs(U[:,1]-556)))<6)
bc=[(fx,(1,2,3))]
if 'n' not in case: bc.append((sc,(2,)))
if 'z' in case: bc.append((sc,(1,2,3)))
rf,X=solve(s,bc,[(H(518,522),(0,0,-F/2)),(H(548,552),(0,0,-F/2))],5)
u={};m=None
for l in open(name+'.frd'):
    if l.startswith(' -4'): m=l.split()[1]
    elif l.startswith(' -1') and m=='DISP': u[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(3)]
I=np.array(list(u));D_=np.array(list(u.values()));P=X[I-1];q=np.hypot(P[:,0],P[:,2]+RC)<4.3
print(case,'밀림 앞/뒤',[round(float(-D_[q&(P[:,1]>a)&(P[:,1]<e)][:,2].mean()),3) for a,e in((518,522),(548,552))],'옆',[round(float(D_[q&(P[:,1]>a)&(P[:,1]<e)][:,0].mean()),3) for a,e in((518,522),(548,552))],'뒤벽',round(float(np.abs(D_[(P[:,1]>584.9)][:,1]).max()),3),flush=True)
