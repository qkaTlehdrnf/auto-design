exec(open('/tmp/chk1.py').read().split("import pickle")[0])
import cadquery as cq
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
print('foam',[(n,[round(v,1) for v in (lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(S[n].BoundingBox())]) for n in S if 'corner_foam' in n])
L=S['side_panel_L']
print('턱 따냄?',round(L.intersect(B(9,15.8,626,645.3,848.3,849.3)).Volume(),1),'(가득이면',round(6.8*19.3*.8,1),')')
near=[n for n in S if S[n].distance(B(0,30,630,675,840,850))<.01]; print(near)
# x 별 y-z 지도: 막힌 곳
for x in(5.,12.,15.65,18.6):
  print('x',x)
  for z in(849.6,849.1,848.8,848.6,848.2,847.8,847.2,846,842):
    r=''
    for y in [640+.5*i for i in range(0,50)]:
      c='.'
      p=cq.Vector(x,y,z)
      for n in near:
        if any(s.isInside(p,1e-4) for s in S[n].Solids()): c={'side_panel_L':'L','top_panel':'T'}.get(n,'F' if 'foam' in n else 'R'); break
      r+=c
    print(f'{z:7}',r)
