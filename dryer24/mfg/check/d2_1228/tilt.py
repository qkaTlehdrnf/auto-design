exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
import math
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
T0=L('top_panel'); skip=('top_panel','band_drawer')+sk
cut=T0.cut(B2(-1,16.8,630,655,825,849.15),B2(583.2,601,630,655,825,849.15))
def det(s):
    r={}
    for n,_ in hit(s,skip):
        if n in BD:
            for q in L(n).intersect(s).Solids():
                if q.Volume()>.3: r.setdefault(n,[]).append((round(q.Volume(),1),bb(q)))
    return r
for nm,T in(('지금',T0),('뒤 플랜지 양 끝 자름',cut)):
    print('==',nm)
    for a in(0,1,3,6,9,12,15): print(a,'도, 앞 %.0f'%(647*math.sin(math.radians(a))),det(T.rotate(V(0,645.6,849.5),V(1,645.6,849.5),-a)))
    for dy,dz in((-1,0),(-2,2),(-4,4),(-5,10),(-5,25)): print('12도 + 이동',dy,dz,det(T.rotate(V(0,645.6,849.5),V(1,645.6,849.5),-12).translate(V(0,dy,dz))))
for n in('side_panel_R','side_panel_L','rear_panel'):
    if n in BD: print(n,[bb(q) for q in L(n).intersect(B2(-1,601,635,655,838,851)).Solids()])
