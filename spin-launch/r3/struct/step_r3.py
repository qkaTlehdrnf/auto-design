"""r3 썰매 뒤끝 1.26 m + 꼬리 연장: 저온 코일 상자, 상온 요람, 링크 고리와 핀. 개념 형상(볼트, 용접, 필렛 일부 생략)."""
import cadquery as cq
from math import sin,cos,radians
O='/mnt/project-files/spin-launch/r3/struct/'; Y0,YE,Y1=-5900.,-4000.,-2740.; R=405.; Ro=R+3.3
bx=lambda x0,x1,y0,y1,z0,z1: cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
pol=lambda q,y0,y1: cq.Workplane('XZ').polyline(q).close().extrude(-(y1-y0)).translate((0,y0,0))
cyl=lambda r,y0,y1: cq.Workplane('XZ').circle(r).extrude(-(y1-y0)).translate((0,y0,0))
yc=YE+352
def trk(r,x0,x1): return cq.Workplane('YZ').center(yc,360).circle(r).extrude(x1-x0).translate((x0,0,0)).union(bx(x0,x1,yc,Y1,360-r,360+r))
U=lambda l:(lambda a:[a:=a.union(b) for b in l[1:]][-1] if len(l)>1 else a)(l[0])
# 저온 상자(윗절반)
band=trk(352,-905,-814).cut(trk(330,-906,-813)); inner=trk(240,-905,-814).cut(trk(233,-906,-813))
cold=trk(352,-913,-905).union(trk(352,-814,-807)).union(band).union(inner).union(bx(-913,-807,yc-200,Y1,0,30).cut(bx(-905,-814,yc-201,Y1+1,-1,0)))
def fil(cz,sz,r):
    b=bx(-905,-905+r,yc,Y1,min(cz,cz+sz*r),max(cz,cz+sz*r)); return b.cut(cyl(r,yc-1,Y1+1).translate((-905+r,0,cz+sz*r)))
for q in((120,-1,24),(127,1,6),(600,1,24),(593,-1,6),(690,-1,12)): cold=cold.union(fil(*q))
sty=[YE+490+180*i for i in range(5)]   # 상온 요람 리브와 같은 자리
for y in sty: cold=cold.union(bx(-905,-814,y-4,y+4,128,592))
coil=trk(329,-903,-816).cut(trk(241,-904,-815)).cut(cold)
# 상온 요람
w=bx(-614,-609.5,-4400,Y1,0,698).union(bx(-614,-609.5,Y0,-4400,0,408.3)).union(bx(-609.5,0,Y0,Y1,R,Ro)).union(cyl(Ro,Y0,Y1).cut(cyl(R,Y0-1,Y1+1)).intersect(bx(0,900,Y0,Y1,0,900)))
w=w.union(bx(-609.5,0,-4700,Y1,Ro,Ro+4)).union(cyl(Ro+4,-4700,Y1).cut(cyl(Ro-.5,-4701,Y1+1)).intersect(bx(0,900,-4700,Y1,0,900)))
ribs=[YE+11]+[YE+130+180*i for i in range(7)]+[YE-180-360*i for i in range(5)]
for y in ribs:
    a,b=y-5,y+5; full=y>-4400; top=[(-609.5,Ro),(-90,Ro),(-90,Ro+21),(-250,Ro+51),(-530,698),(-609.5,698)] if full else [(-609.5,Ro),(-90,Ro),(-90,Ro+21),(-250,Ro+51),(-530,698),(-609.5,698)]
    for q in([(-609.5,0),(-430,0),(-430,330),(-310,382),(-150,R),(-609.5,R)],top,[(-614,698),(-530,698),(-555,728),(-614,728)]): w=w.union(pol(q,a,b))
    w=w.union(cyl(Ro+31,a,b).cut(cyl(Ro-.5,a-1,b+1)).intersect(bx(-90,900,a,b,0,900))).union(bx(-430,-424,y-20,y+20,0,330))
sym=lambda s:s.union(s.mirror('XY'))
cold,w=sym(cold),sym(w)
# 링크: 고리(두 핀 둘레 경주트랙) + 핀 + 클레비스 귀
def link(y,z,rp,t,wd,ear,ro):
    xa,xb=-774.,-654.; s=lambda r,d:cq.Workplane('XZ').center((xa+xb)/2,z).slot2D(xb-xa+2*r,2*r).extrude(-d).translate((0,y-d/2,0))
    loop=s(rp+t,wd).cut(s(rp,wd+2)); L=wd+2+2*ear; pins=[(cyl(rp-.05,y-L/2,y+L/2).cut(cyl(10,y-L,y+L)) if rp>20 else cyl(rp-.05,y-L/2,y+L/2)).translate((x,0,z)) for x in(xa,xb)]; ears=[]
    for x,xf in((xa,-807.),(xb,-614.)):
        for sg in(-1,1):
            y0=y+sg*(wd/2+1); y0,y1=sorted((y0,y0+sg*ear)); e=cyl(ro,y0,y1).translate((x,0,z)).union(bx(min(x,xf),max(x,xf),y0,y1,z-ro,z+ro)); e=e.intersect(bx(-807,-614,y0,y1,z-ro-1,z+ro+1)); ears.append(e.cut(cyl(rp,y0-1,y1+1).translate((x,0,z))))
    return loop,pins,ears
LO,PI,EA=[],[],[]
for y in sty:
    for z,g in((0,(22,10,50,16,45)),(124,(15,5,30,8,25)),(597,(15,5,30,8,25)),(694,(15,5,30,8,25))):
        for zz in ((z,-z) if z else (0,)):
            l,p,e=link(y,zz,*g); LO.append(l);PI+=p;EA+=e
for s in(1,-1):
    for a in(-50,0,50): l,p,e=link(yc-341*cos(radians(a)),s*(360+341*sin(radians(a))),22,10,50,16,45); LO.append(l);PI+=p;EA+=e
comp=lambda l:cq.Compound.makeCompound([v for x in l for v in x.vals()])
A=cq.Assembly()
A.add(cold,name='cold_box_Ti64_20K',color=cq.Color(.45,.6,.8)); A.add(coil,name='coil_upper',color=cq.Color(.8,.65,.4)); A.add(coil.mirror('XY'),name='coil_lower',color=cq.Color(.8,.65,.4)); A.add(w,name='warm_cradle_Ti64',color=cq.Color(.65,.68,.7))
A.add(comp(LO),name='links_S2_glass',color=cq.Color(.95,.85,.3)); A.add(comp(PI),name='pins',color=cq.Color(.3,.3,.3)); A.add(comp(EA),name='clevis_ears',color=cq.Color(.55,.6,.6))
A.save(O+'sled_rear_end_r3.step')
kg=lambda s,r:s.val().Volume()*r if hasattr(s,'val') else s.Volume()*r
print('valid',cold.val().isValid(),w.val().isValid(),coil.val().isValid()); print('kg cold',kg(cold,4.43e-6),'warm',kg(w,4.43e-6),'loops',kg(comp(LO),2e-6),'pins',kg(comp(PI),8.19e-6),'ears',kg(comp(EA),4.43e-6),'n',len(LO))
m=cold.intersect(coil); print('겹침 cold-coil mm3',m.val().Volume() if m.vals() else 0); m=comp(EA).intersect(comp(LO)); print('ear-loop',m.Volume())
import pickle; [cq.exporters.export(cq.Workplane(obj=o) if not hasattr(o,'vals') else o,f'/home/user/w/r3s/{n}.stl',tolerance=1,angularTolerance=.15) for n,o in dict(cold=cold,coil=coil,coil2=coil.mirror('XY'),warm=w,links=comp(LO),pins=comp(PI),ears=comp(EA)).items()]
