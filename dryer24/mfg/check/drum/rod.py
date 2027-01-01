# 6 mm 막대: 오른 옆판을 뗀 채 드럼 접선 방향으로 흡입관~드럼 사이에 들어가는지 (y 훑기)
import cadquery as cq,glob,os,math
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
S={}
for f in glob.glob(p+'*.step'):
    n=os.path.basename(f)[:-5]
    s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.xmax>425 and b.ymin<260 and b.ymax>115 and b.zmax>280 and b.zmin<420 and not n.startswith('capillary'): S[n]=s
if 'pipe_suction' in S: S['pipe_suction']=S['pipe_suction'].translate(V(0,0,-3 if S['pipe_suction'].BoundingBox().zmax>290 else 0))
a=math.radians(29);r=278+3.2
P=V(300+r*math.sin(a),0,538-r*math.cos(a));d=V(math.cos(a),0,math.sin(a))
for y in(126,135,143,150,160,175):
    rod=cq.Solid.makeCylinder(3,230,V(P.x,y,P.z)-d*15,d)
    print(y,[(n,round(rod.intersect(s).Volume())) for n,s in S.items() if rod.distance(s)==0],'관까지',round(rod.distance(S['pipe_suction']),1),flush=True)
print('옆판 구멍 (z383, y147) 으로 넣는 경우')
for z in(380,383,386):
    q=V(437,147,292.2);e=V(595.4,147,z);u=(e-q).normalized()
    rod=cq.Solid.makeCylinder(3,215,q-u*15,u)
    print(z,[(n,round(rod.intersect(s).Volume(),1)) for n,s in S.items() if rod.distance(s)==0])
