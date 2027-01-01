exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
def mv(s,dy,dz): return s.translate(V(0,dy,dz))
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
T=L('top_panel'); skip=('top_panel',)
def det(s,sk=skip):
    r=[]
    for n,_ in hit(s,sk):
        if n in BD:
            for q in L(n).intersect(s).Solids(): r.append((n,bb(q)))
    return r
for dy,dz in((1,0),(3,0),(5.5,0),(5.5,3),(5.5,8),(5.5,20),(-5,8),(-5,10)): print('y',dy,'z',dz,det(mv(T,dy,dz)))
# 기울임: 뒤 아래 모서리를 축으로 앞을 듦
import math
for a in(.3,.7,1.0): print('앞 들기 %.0f mm'%(650*math.tan(math.radians(a))),det(T.rotate(V(0,650,840),V(1,650,840),-a)))
for n in ('top_panel','rear_panel_stiffener'):
    q=L(n).intersect(B2(240,254,625,655,820,851)); print(n,[bb(s) for s in q.Solids()])
    for x in(247,):
        for z in(833,836,839,842,845,848): print(n,z,[bb(s) for s in L(n).intersect(B2(x,x+.4,600,655,z,z+.3)).Solids()])
P=[B2(560,583,.8,2,843,848),B2(560,583,.8,19,846.8,848),B2(583,595,14,19,846.8,848)]
S=P[0].fuse(P[1],P[2]).clean()
for dy,dz in((0,0),(3,0),(5.5,0),(5.5,3)): print('조각',dy,dz,det(mv(S,dy,dz)))
