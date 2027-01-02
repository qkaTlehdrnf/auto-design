"""문 메시용 형상: 누름 테 (강판 t, 나사 막대 포함) 와 레이저 용접 줄만 붙은 경첩판. python3 fea_door_geo.py 1.5"""
import sys,os
T=float(sys.argv[1]); exec(open('b_head.py').read())
i=open('b_body.py').read(); ls=i[i.index('def ringsec'):].split('\n'); f=[ls[0]]
for l in ls[1:]:
    if l and not l[0].isspace(): break
    f.append(l)
exec('\n'.join(f))
L=lambda n:cq.importers.importStep(f'cad/parts/{n}.step').val()
os.makedirs('fea/door_step',exist_ok=True)
S=lambda s,n:cq.exporters.export(cq.Workplane(obj=s),f'fea/door_step/{n}.step')
c=L('door_inner'); ro=c
for a in (60,-60,105,-105,150,-150): ro=U(ro,yc(3.04,-23.4,-7.9,*pol(235.5,a)))
AP=((549.7,642.8),(549.7,417.2))      # r17
for x,z in AP: ro=U(ro,yc(3.04,-8.0,-6.45,x,z))
print('누름 테 g',c.Volume()*7.85e-3,len(ro.Solids())); S(ro,'clamp15')
h=L('hinge_door'); gap=U(ringsec(30,60,224,249,-25.1,-25.0),ringsec(-60,-30,224,249,-25.1,-25.0))
for s in(1,-1):
    for a0,a1,r in((31,46.5,229),(50,57,232),(50,57,241)):
        a=sorted((s*a0,s*a1)); gap=gap.cut(ringsec(a[0],a[1],r-.8,r+.8,-25.2,-24.9))

h2=h.cut(gap)
print(len(h2.Solids()),h.Volume()-h2.Volume()); S(h2,'hinge_weld')
for x,z in AP: h2=U(h2,yc(1.7,-27.9,-25,x,z))
h2=max(h2.Solids(),key=lambda q:q.Volume()); S(h2,'hinge_weld')
g_=L('glass_rest')
for x,z in AP: g_=U(g_,yc(3.04,-25.0,-8.0,x,z))
print('채널',len(g_.Solids()),g_.Volume()*7.85e-3); S(g_,'rest')
