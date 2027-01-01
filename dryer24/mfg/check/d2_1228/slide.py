exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
T0=L('top_panel'); skip=('top_panel','band_drawer','top_lock_bracket')+sk
q=T0.intersect(B2(230,262,630,655,825,840)); print('뒤 혀',[bb(s) for s in q.Solids()])
h=L('rear_panel_stiffener').intersect(B2(236,262,646.9,648.1,828,848)); print('채널 구멍 변',sorted({(round(e.BoundingBox().xmin,1),round(e.BoundingBox().xmax,1),round(e.BoundingBox().zmin,1),round(e.BoundingBox().zmax,1)) for e in h.Edges()}))
print('앞 왼쪽 아래 혀',[bb(s) for s in T0.intersect(B2(5,25,10,50,825,849)).Solids()])
# 고친 윗판: 옛 혀 지움, 뒤 플랜지 양 끝 자름, 새 혀 (x9~9.8 + 너트), 오른쪽 앞 걸이
T=T0.cut(B2(2,40,12,60,820,849.15),B2(-1,21.5,630,655,825,849.15),B2(578.5,601,630,655,825,849.15))
ton=B2(10,10.8,20,40,817,849.3).fuse(B2(6.8,10,26.5,33.5,820.5,827.5))
hk=B2(523,583,.8,2,843,848).fuse(B2(553,583,.8,19,846.8,848),B2(583,588.2,14,19,846.8,848)).clean()
br=B2(.8,2,18,42,814,846).fuse(B2(.8,12.2,18,42,814,815.2),B2(11,12.2,18,42,814,840)).cut(cq.Solid.makeCylinder(2.3,8,V(8,30,824),V(1,0,0)))
head=Xc(4,30,824,12.2,15)
print('받침',hit(br,('top_lock_bracket',)),'머리 (물통 포함)',hit(head,('top_lock_bracket',)),'걸이',hit(hk,('top_panel',)))
T=T.cut(B2(2,40,12,60,848.9,849.19)); A=T.fuse(ton,hk)
FIX={'side_panel_L':L('side_panel_L').cut(B2(4,11.6,18.5,41.5,848,850),B2(1.4,11.6,25,34.5,848,850)),'side_panel_R':L('side_panel_R').cut(B2(585,599.15,3,9.1,841.8,847.5)),'rear_panel_stiffener':L('rear_panel_stiffener').cut(B2(234.5,253,646.9,651,829.4,836.5),B2(340,359,646.9,651,829.4,836.5))}
def det(s):
    r={}
    for n,_ in hit(s,skip):
        if n in BD:
            for q in FIX.get(n,L(n)).intersect(s).Solids():
                if q.Volume()>.3: r.setdefault(n,[]).append((round(q.Volume(),1),bb(q)))
    v=s.intersect(br).Volume()
    if v>.1: r['받침']=round(v,1)
    return r
for dx in(0,-1,-2,-4,-4.6): print('왼쪽으로',dx,det(A.translate(V(dx,0,0))))
S=A.translate(V(-4.6,0,0))
for a in(.5,1,2,4,8,12,15): print('기울임',a,det(S.rotate(V(0,645.6,849.5),V(1,645.6,849.5),-a)))
for dy,dz in((-2,2),(-5,10),(-5,30)): print('빼기',dy,dz,det(S.rotate(V(0,645.6,849.5),V(1,645.6,849.5),-12).translate(V(0,dy,dz))))
print('무게 kg',hk.Volume()*7.85e-6,br.Volume()*7.85e-6)
c=cq.Compound.makeCompound([hk,br,ton]); cq.exporters.export(cq.Workplane(c),'top_slide_lock.step')
