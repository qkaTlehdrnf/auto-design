"""덮개를 220·224 내린 자리와 모자 받침, 나사, 모세관 다리 길의 틈 (흔들 판 -14.5~+14.5도)"""
exec(open('tool9.py').read().split("for x,y in((476")[0])
c0=S.pop('capillary_cap')[0];S.pop('capillary_tube');S.pop('hp_module_upper',None)
c1=c0.cut(bx(440,600,343,360,200,400))
print('벽 뗀 덮개 상자',c1.BoundingBox().ymax, round(c0.Volume()*1.05e-3,1),round(c1.Volume()*1.05e-3,1),'g')
mv=[n for n in S if 'motor' in n]
def rep(k,b):
    print(k,near(b,40)[:5],'흔들 묶음',min((round(b.distance(S[n][0].rotate(V(575,0,140),V(575,1,140),a)),1),n,a) for a in(-14.5,-7,0,7,14.5) for n in mv),flush=True)
for dz in(-220,-224): rep(f'덮개 벽 없음 {dz}',c1.translate(V(0,0,dz)))
rep('덮개 벽 있음 -220',c0.translate(V(0,0,-220)))
rep('모자',bx(480,545,300,340,23.3,36.4)); rep('발',bx(468,545,258,340,21.3,23.2))
for x,y in((476,278),(540,278),(515,320)): rep(f'공구 {x},{y}',cq.Solid.makeCylinder(4.5,500,V(x,y,27 if y<300 else 88),V(0,0,1)))
rep('다리 길 (533~541, 304~312)',bx(533,541,304,312,88,290)); rep('다리 길 (492~500, 304~312)',bx(492,500,304,312,88,255))
t=cq.importers.importStep(D+'capillary_tube.step').val()
for p in((442,198),(561,342)): 
    q=t.intersect(bx(p[0]-4,p[0]+4,p[1]-4,p[1]+4,250,310));B=q.BoundingBox();print(p,round(B.zmin,1),round(B.zmax,1))
