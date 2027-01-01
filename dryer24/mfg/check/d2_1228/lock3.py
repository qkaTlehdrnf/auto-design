exec(open('/root/mfg/check/d2_1228/lock.py').read().split("print('물통")[0])
def mv(s,dy,dz): return s.translate(V(0,dy,dz))
T=L('top_panel'); skip=('top_panel',)
for dy,dz in((0,0),(-1,0),(-2,0),(-5,0),(-5,3),(-5,10),(0,3)): print('윗판 이동 y',dy,'z',dz,[h for h in hit(mv(T,dy,dz),skip) if h[1]>.5])
print('띠',bb(L('band_control_homelip')))
print([ (n,bb(L(n))) for n in BD if 'band' in n])
# 걸이 조각: 윗판 앞 턱 안쪽에 점용접, 날개가 오른 옆판 위 턱 밑으로
B2=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
P=[B2(560,583,.8,2,843,848),B2(560,583,.8,19,846.8,848),B2(583,595,14,19,846.8,848)]
S=P[0].fuse(P[1],P[2]).clean()
print('조각',hit(S,skip),'윗판과',S.intersect(T).Volume(),'부피',S.Volume())
for dy,dz in((-3,0),(-5,0),(-5,3),(-5,8)): print('조각 이동',dy,dz,[h for h in hit(mv(S,dy,dz),skip)])
cq.exporters.export(cq.Workplane(S),'top_front_hook.step')
