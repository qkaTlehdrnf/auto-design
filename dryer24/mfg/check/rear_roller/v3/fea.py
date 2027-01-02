"""롤러 받침 2판: build_roller.py 치수 그대로 (단순 상자). case: B=발 전체 붙음, W=나사 셋 자리만 붙음, F=선반에 접은 날개"""
import sys,cadquery as cq,numpy as np,math
src=open('/tmp/w2/fe8l.py').read().split("if case.startswith('c')")[0]
case=sys.argv[1];sys.argv=['x','/tmp/w2/fe3/q_'+case,case];exec(src)
RC=303.;ro=331.;A=math.radians(52.5)
cyl=lambda x,z,R,y0,y1:cq.Solid.makeCylinder(R,y1-y0,V(x,y0,z),V(0,1,0))
SC=[(-14,-292),(14,-292),(16,-312)]
if '4' in case: SC.append((-20,-335))
if '5' in case: SC=[(-14,-292),(14,-292),(20,-335)]
g=.4 if 'W' in case else 0
yf=584.8-g
if 'U' in case:
    b=[bx(-32,32,519,521,-333,-289),bx(-32,32,549,551,-333,-289),bx(-30,30,519,569,-333,-331),
       bx(-30,-28,519,582.8-g,-331,-300),bx(28,30,519,582.8-g,-331,-300),bx(-30,30,580.8-g,582.8-g,-331,-300).cut(cyl(16,-312,6.7,570,590)),bx(-30,30,582.8-g,yf,-343,-282)]
    for xa in((-32,-30),(30,32)):
        b+= [bx(xa[0],xa[1],519,531,-327,-303),bx(xa[0],xa[1],549,561,-327,-303)]
else:
    b=[bx(-30,30,519,521,-333,-289),bx(-30,30,549,551,-333,-289),bx(-30,30,519,569,-333,-331),bx(-30,30,567,569,-333,-300),
       bx(-30,-28,519,yf,-333,-300),bx(28,30,519,yf,-333,-300),bx(-30,30,567,yf,-302,-300),bx(-30,30,582.8-g,yf,-343,-282)]
if 'n' not in case:
    zs=352 if 'H' in case else 345;sh=bx(555,599.2,519,583,zs,zs+2).fuse(bx(597.2,599.2,519,583,zs+2,376))
    if 'G' in case: sh=sh.fuse(bx(555,599.2,581,583,zs,376))
    if 'E' in case: sh=sh.fuse(bx(584,599.2,581,583,zs,376)).fuse(bx(586,594,582.5,585,zs+6,374))
    sh=sh.translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5)
    sh=sh.cut(bx(-60,60,500,600,-331.5,-200))
    sh=max(sh.Solids(),key=lambda q:q.Volume()); b.append(sh)
k=b[0]
for q in b[1:]: k=k.fuse(q)
for y in(519,549): k=k.cut(cyl(0,-RC,4.2,y,y+2))
if g:
    for x,z in SC: k=k.fuse(cyl(x,z,5.5,yf-.5,585.0))
W=bx(330,596,584.8,586,255,620).translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5)
glo=lambda q:q.translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5)
W=W.fuse(glo(bx(594.8,596,566,586,255,620)))
if 'T' in case: W=W.fuse(glo(bx(595.9,597.3,570,580,360,372)))
if 'P' in case: W=W.fuse(glo(bx(500,594.9,582.8,584.8,300,400).cut(cq.Solid.makeCylinder(283,4,V(300,582,538),V(0,1,0)))))
if 'Q' in case: W=W.fuse(glo(bx(500,594.9,582.8,584.8,285,440).cut(cq.Solid.makeCylinder(283,4,V(300,582,538),V(0,1,0)))))
d=bx(-30,30,586,587.6,-343,-283) if 'K' not in case else bx(-45,45,586,587.6,-360,-283)
W=W.fuse(bx(330,596,584.8,586,255,620).translate(V(-300,0,-538)).rotate(V(0,0,0),V(0,1,0),52.5));s=W.fuse(d).fuse(k).clean();print(case,'덩이',len(s.Solids()),s.isValid(),flush=True)
F=459
c,si=math.cos(A),math.sin(A)
s=s.rotate(V(0,0,0),V(0,1,0),-52.5).translate(V(300,0,538))
def loc(U):
    X=U[:,0]-300;Z=U[:,2]-538;return np.c_[c*X+si*Z,U[:,1],-si*X+c*Z]
H=lambda a,e:(lambda U:(lambda L:(np.hypot(L[:,0],L[:,2]+RC)<4.3)&(U[:,1]>a)&(U[:,1]<e))(loc(U)))
fx=lambda U:((U[:,0]>595.9)|(U[:,0]<330.1)|(U[:,2]>619.9)|(U[:,2]<255.1))&(U[:,1]>584.5)
sc=lambda U:(U[:,0]>599.1)&(U[:,1]<583.1)&(np.hypot(U[:,2]-366,np.minimum(abs(U[:,1]-530),abs(U[:,1]-556)))<6)
bc=[(lambda U:fx(U)&(U[:,0]<594),(1,2,3)),(lambda U:(U[:,0]>595.95)&(U[:,0]<596.05)&(U[:,1]>566)&(abs(U[:,2]%60-30)<6),(2,3))] if 'e' not in case else [(lambda U:fx(U)&(U[:,0]<595.8),(1,2,3)),(lambda U:fx(U)&(U[:,0]>595.8),(2,))]
if 'n' not in case: bc.append((sc,(2,3) if 'Z' in case else (1,2,3) if 'X' in case else (2,)))
Fv=(F/2*si,0,-F/2*c)
rf,X=solve(s,bc,[(H(518,522),Fv),(H(548,552),Fv)],5)
u={};m=None
for l in open(name+'.frd'):
    if l.startswith(' -4'): m=l.split()[1]
    elif l.startswith(' -1') and m=='DISP': u[int(l[3:13])]=[float(l[13+12*i:25+12*i]) for i in range(3)]
I=np.array(list(u));D_=np.array(list(u.values()));P=loc(X[I-1]);D_=np.c_[c*D_[:,0]+si*D_[:,2],D_[:,1],-si*D_[:,0]+c*D_[:,2]];q=np.hypot(P[:,0],P[:,2]+RC)<4.3
print(case,'밀림 앞/뒤',[round(float(-D_[q&(P[:,1]>a)&(P[:,1]<e)][:,2].mean()),3) for a,e in((518,522),(548,552))],'옆',[round(float(D_[q&(P[:,1]>a)&(P[:,1]<e)][:,0].mean()),3) for a,e in((518,522),(548,552))],'뒤벽',round(float(np.abs(D_[(P[:,1]>584.9)][:,1]).max()),3),flush=True)
