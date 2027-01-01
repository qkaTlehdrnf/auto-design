# 바닥 필터: 주머니와 손잡이를 바닥까지 내려 위로 빠지는 안쪽 코어에 안 걸리게 함 + 격자 위 테 (실이 닿을 면)
import cadquery as cq,numpy as np,glob,os
d='/mnt/project-files/dryer24/design/step_d2_hp10/';p='/mnt/project-files/dryer24/hp10/out/parts/'
L=lambda f:cq.importers.importStep(f).val()
B=lambda a,b,c,e,f,g:cq.Workplane().box(b-a,e-c,g-f,centered=False).translate((a,c,f)).val()
o=L(p+'plinth_filter_cassette.step');m=L(d+'plinth_filter_cassette_mark2.step')
s=m.cut(B(246,354,0.4,25.6,44,163))
s=s.fuse(B(246,354,23.5,25.5,45,163),B(246,248,1.5,25.5,45,163),B(352,354,1.5,25.5,45,163),B(246,354,1.5,25.5,161,163))
s=s.cut(B(282,318,3.9,25.6,47,170))
s=s.fuse(B(280,320,2,4,45,163),B(280,282,2,25.5,45,163),B(318,320,2,25.5,45,163),B(280,320,2,25.5,45,47))
for k in range(35):   # 앞뒤 방향 줄 (디자인 결, 솟음 0.5, 간격 3)
    z=50+3*k
    for x in(280,320): s=s.fuse(cq.Workplane('XZ',origin=(x,4,z)).circle(.5).extrude(-19).val())
s=s.fuse(m.intersect(B(284,316,1.4,4,131,154.9)))
s=s.fuse(B(164,436,122,124,240,243.2),B(164,436,122,130.5,242,243.2)).clean()   # 테는 스펀지 (z47~242) 위. 스펀지 높이 그대로
print('한 덩이',s.isValid(),len(s.Solids()),'g',[round(v.Volume()/1000*1.05) for v in(o,m,s)])
cq.exporters.export(cq.Workplane(s),'plinth_filter_cassette_mfg.step')
b=s.BoundingBox()
for f in glob.glob(p+'*.step'):
    q=os.path.basename(f)[:-5]
    if q in('plinth_filter_cassette','plinth_sponge'): continue
    t=L(f);c=t.BoundingBox()
    if c.xmin<b.xmax and c.xmax>b.xmin and c.ymin<b.ymax and c.ymax>b.ymin and c.zmin<b.zmax and c.zmax>b.zmin:
        v=s.intersect(t).Volume()
        if v>.5: print('겹침',q,round(v,1))
