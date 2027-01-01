# 새 구멍 (600,147,363) 에서 가장 좁은 곳 (436,143,291) 으로 막대 (인증 150절). 지금 CAD 로 닿는 것과 틈
import cadquery as cq,glob,os
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;S={}
A=V(600,147,363);T=V(436,143,291);u=(T-A).normalized()
env=cq.Solid.makeCylinder(12,205,A-u*12,u);eb=env.BoundingBox()
for f in glob.glob(p+'*.step'):
    if 'FAST' in f or 'capillary' in f or 'finned' in f: continue
    if os.path.getsize(f)>4e6: continue
    s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.xmax>eb.xmin and b.xmin<eb.xmax and b.ymax>eb.ymin and b.ymin<eb.ymax and b.zmax>eb.zmin and b.zmin<eb.zmax: S[os.path.basename(f)[:-5]]=s
print('길이',round((T-A).Length,1),'둘레 부품',sorted(S))
def run(tag,A,T,r,extra):
    u=(T-A).normalized();rod=cq.Solid.makeCylinder(r,(T-A).Length+extra,A,u)
    d={n:round(rod.distance(s),2) for n,s in S.items()}
    print(tag,'닿음',{n:round(rod.intersect(S[n]).Volume(),1) for n,v in d.items() if v==0},'가까움',{n:v for n,v in d.items() if 0<v<4},flush=True)
run('6 mm, 좁은 곳까지',A,T,3,0)
run('6 mm, 6 더 (좁은 구간 x436~442 를 다 지남)',A,T,3,6)
for dz in(-1,1): run(f'끝 z{dz:+d}',A,T+V(0,0,dz),3,6)
for dy in(-2,2): run(f'끝 y{dy:+d}',A,T+V(0,dy,0),3,6)
run('축만 (틈 가운데인지)',A,T,.05,6)
