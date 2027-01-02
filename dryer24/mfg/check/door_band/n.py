import cadquery as cq,math,glob
V=cq.Vector;L=lambda n:cq.importers.importStep(n).val()
P='/mnt/project-files/dryer24/hp10/out/parts/'
R0=L(glob.glob('/mnt/project-files/dryer24/design/**/bowl_fix/in24/door_ring.step',recursive=True)[0])
def yc(d,y0,y1,x,z):return cq.Solid.makeCylinder(d/2,y1-y0,V(x,y0,z),V(0,1,0))
def rev(p,a0,a1):return cq.Workplane('XY').polyline(p).close().revolve(a1-a0,(0,0,0),(0,1,0)).val().rotate(V(0,0,0),V(0,1,0),-a1).translate(V(300,0,530))
BO=[(404.8,711.4),(245.8,732.4),(118.6,634.8),(118.6,425.2),(245.8,327.6),(404.8,348.6)];LA=[(88.6,521.),(88.6,539.)]
M5=[(447.5,377.),(462.,394.),(447.5,683.),(462.,666.)]
import json
I,O,T=200.,218.1,1.6;A1,A0=35.5,51.
def band(g=0,front=None):
    y0=-25-g if front is None else front
    f=rev([(I-g,y0),(O+g,y0),(O+g,-19+g),(O-T-g,-19+g),(O-T-g,-23.4+g),(I+T+g,-23.4+g),(I+T+g,-12.5+g),(I-g,-12.5+g)],A0,360-A0)
    e=[(I-g,y0),(O-T+g,y0),(O-T+g,-23.4+g),(I+T+g,-23.4+g),(I+T+g,-12.5+g),(I-g,-12.5+g)]
    return f.fuse(rev(e,A1-g/3,A0+.5),rev(e,-A0-.5,-A1+g/3))
b=band()
for x,z in BO+LA:b=b.fuse(yc(6,-27.4,-24.9,x,z)).cut(yc(3.3,-30,-20,x,z))
for x,z in M5:b=b.cut(yc(5.5,-30,-20,x,z))
b=max(b.clean().Solids(),key=lambda q:q.Volume());print('테',round(b.Volume()),'mm3',round(b.Volume()*7.85e-3),'g',b.isValid(),flush=True)
cq.exporters.export(cq.Workplane(b),'door_band_c.step')
R=R0.cut(band(.3)).cut(band(.3,-31.))
print('고리 덩이',[round(q.Volume()) for q in R.Solids()],flush=True);R=max(R.Solids(),key=lambda q:q.Volume())
S=L(P+'door_seal_soft.step');H=L(P+'hinge_door.step');G=L(P+'door_bowl.step')
for n,s in(('밀봉재',S),('사발',G),('경첩판',H)):print(n,round(s.intersect(b).Volume(),2),round(s.distance(b),2),flush=True)
for t in(-1,-6,-14):print('앞으로',t,round(b.translate(V(0,t,0)).intersect(R).Volume(),2),flush=True)
for a in(2,5,10,20,40):
    for sgn in(1,-1):
        q=b.rotate(V(525,-22,0),V(525,-22,1),sgn*a);c=q.Center()
        if c.y<b.Center().y:print('문',a,'밀봉재 겹침',round(q.intersect(S).Volume(),2),'틈',round(q.distance(S),2),flush=True)
