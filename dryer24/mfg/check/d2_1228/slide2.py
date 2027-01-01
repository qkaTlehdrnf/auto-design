# 설계 21:29 판 (앞에서 곧게 조이는 T20, x10 y19.6 z828) 에 밀어 푸는 걸이를 넣어 봄
exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
T0=L('top_panel'); skip=('top_panel','band_drawer','top_clip_R')+sk
print('윗판 뒤 플랜지',[bb(s) for s in T0.intersect(B2(-1,601,640,652,835,836)).Solids()]); print('지금 클립',bb(L('top_clip_R')),'받침',bb(L('top_lock_bracket')))
T=T0.fuse(B2(246.2,253.2,647,650.4,833,833.8),B2(351.2,358.2,647,650.4,833,833.8)).cut(B2(3,6,19,21,820,849.15),B2(230,246.2,647.05,652,829,835),B2(253.2,262,647.05,652,829,835),B2(336,351.2,647.05,652,829,835),B2(358.2,366,647.05,652,829,835),B2(-1,21.5,630,655,825,849.15),B2(578.5,601,630,655,825,849.15))
hk=B2(523,583,.8,2,843,848).fuse(B2(553,583,.8,19,846.8,848),B2(583,588.2,14,19,846.8,848)).clean()
print('걸이 자리',hit(hk,skip)); A=T.fuse(hk)
F0={'side_panel_R':L('side_panel_R').cut(B2(585,599.15,3,9.1,841.8,847.5)),'side_panel_L':L('side_panel_L').cut(B2(1,17,14.5,22,848,850))}
G=L('rear_panel_stiffener').cut(B2(241,253.8,646.9,648.1,829.4,836.5),B2(346,358.8,646.9,648.1,829.4,836.5))
def det(s,FX):
    r={}
    for n,_ in hit(s,skip):
        if n in BD:
            for q in FX.get(n,L(n)).intersect(s).Solids():
                if q.Volume()>.3: r.setdefault(n,[]).append((round(q.Volume(),1),bb(q)))
    return r
R=lambda dx,a,dy:A.translate(V(dx,0,0)).rotate(V(0,645.6,849.5),V(1,645.6,849.5),-a).translate(V(0,dy,0))
print('옆판 그대로, 왼쪽 4.6',det(R(-4.6,0,0),{}))
FX=dict(F0,rear_panel_stiffener=G)
for p in((0,0,0),(-1,0,0),(-2,0,0),(-3.5,0,0),(-4.6,0,0),(-4.6,.7,0),(-4.6,1,0),(-4.6,1,-1),(-4.6,1,-2),(-4.6,1,-3),(-4.6,1,-4),(-4.6,3,-4),(-4.6,6,-4),(-4.6,12,-4)): print(p,det(R(*p),FX))
cq.exporters.export(cq.Workplane(hk),'top_slide_hook.step')
