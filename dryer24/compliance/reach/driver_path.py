exec(open('/tmp/chk1.py').read().split("import pickle")[0])
import cadquery as cq
cy=lambda r,a,b,y,z:cq.Workplane('YZ').center(y,z).circle(r).extrude(b-a).translate((a,0,0)).val()
for z in (824.0,834.0,843.5):
  for L,sh in((100,30),(120,40),(150,60)):   # 스터비·짧은·보통: 전체 길이, 날 길이. 손잡이 지름 30
    h=[]
    for r,a,b in((3.5,18,18+sh),(15,18+sh,18+L)):
      c=cy(r,a,b,30,z); h+=[(n,round(S[n].intersect(c).Volume())) for n in S if n not in('water_tank','drawer','band_drawer') and (lambda q:q.xmin<b and q.xmax>a and q.ymin<30+r and q.ymax>30-r and q.zmin<z+r and q.zmax>z-r)(S[n].BoundingBox()) and S[n].intersect(c).Volume()>1]
    print('축 z',z,'길이',L,'날',sh,h or '안 닿음')
# 윗판 앞 오른쪽이 들릴 때 안쪽: 빈 구역의 도는 부품
for n in S:
  b=S[n].BoundingBox()
  if ('drum' in n or 'belt' in n or 'ui' in n or 'pcb' in n): print(n,[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
