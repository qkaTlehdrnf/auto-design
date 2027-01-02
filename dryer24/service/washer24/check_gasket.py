"""서비스) 문 고무 뒤 조임 테에 닿는 길 (곧은 봉, 수조 들기). washer/cad/parts 의 STEP 사본 폴더에서 돌림. 고무와 손 크기는 안 봄"""
import cadquery as cq, glob, math, os
V=cq.Vector; P={f[:-5]:cq.importers.importStep(f).val() for f in glob.glob('*.step')}; CX,CZ=300,440
b=P['gasket_clamp_tub'].BoundingBox(); 
off=('door_gasket','gasket_clamp_tub','gasket_clamp_front')
obs={n:s for n,s in P.items() if n not in off}
def rod(a,r,rad,y0=-60,y1=73,dz=0):
    t=math.radians(a); return cq.Solid.makeCylinder(rad,y1-y0,V(CX+r*math.cos(t),y0,CZ+r*math.sin(t)),V(0,1,0))
def hit(s,lift=0):
    o=[]
    for n,x in obs.items():
        if lift and n in('tub_front','cw_front_L','cw_front_R','drum_front','heater','heater_cover'): x=x.translate(V(0,0,lift))
        v=s.intersect(x).Volume() if s.BoundingBox().ymax>x.BoundingBox().ymin else 0
        if v>1: o.append((n,round(v)))
    return o
for rad,r in((2.5,181.6),(1.5,181.5)):
    bad={a:h for a in range(0,360,15) if (h:=hit(rod(a,r,rad)))}; print('곧은 봉 반지름',rad,'자리',r,'막힌 각',bad)
# 스프링 (아래 270도) 집게: 스프링 양 끝, 수조 높이마다
s=P['gasket_clamp_tub']
for L in(0,3,5,8,10,13):
    # 수조를 L 들면 테와 스프링도 L 위로. 앞에서 본 선에서 스프링이 앞판에 가리는 높이
    low=440-185.5+L; lip=440-184.2; print('들기',L,'스프링 아래 끝이 입술보다 위로',round(low-lip,1), '집게 봉 r2.5 스프링 중심', hit(cq.Solid.makeCylinder(2.5,133,V(282,-60,440-182.6+L),V(0,1,0)),L))
for n in('door_lock','hinge_fixed','front_panel','cw_front_L','cw_front_R'):
    d=P[n].distance(P['gasket_clamp_tub']); print(n,'테까지',round(d,2))
