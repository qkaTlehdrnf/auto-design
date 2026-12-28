from fem import *
"""추가: 기본 A 레일(높이 2 m, 두께 0.4 m)의 진입 단차, A 레일만 있을 때 B 높이 잔류력, 얇은 레일, 홈 바닥 자기장"""
SetNumThreads(1); o={}
m=M2(rail2d('A2'),.05,3)
o['A2']={str(z):[float(q) for q in m.solve(1.9e6,z=z)[:3]] for z in(-.1,0,2.3,2.6)}; print(o,flush=True)
m=M2(rail2d('lane',groove=.024),.05,3); zz=np.linspace(.8,1.7,19)
def bx(z):
    m.solve(1.9e6,z=z); xp=-.826; b=[]
    for q in zz:
        h=0.
        for zl,sg in LEGS: ex=xp-XC; ez=q-z-zl; h+=sg*1.9e6/2/np.pi*ez/(ex*ex+ez*ez)
        b.append(mu0*(h-grad(m.phi)(m.mesh(xp,q))[0]))
    return np.array(b)
o['plateB']=[]
for z in(-.4,-.1,.2,.5,.8,1.0,1.25):
    b=bx(z); o['plateB'].append([z,float(np.trapezoid(b*b,zz)),float(abs(b).max())]); print(o['plateB'][-1],flush=True)
for tb,g,tag in((.36,0.,'thin_transfer0.4'),(.46,.024,'thin_lock0.5')):
    m=M2(rail2d('lane',groove=g,tb=tb),.05,3)
    o[tag]={str(z):[float(q) for q in m.solve(1.9e6,z=z)[:3]] for z in(-.1,.3,.7,1.25)}; print(tag,o[tag],flush=True)
json.dump(o,open('extra2d.json','w'),indent=1)
