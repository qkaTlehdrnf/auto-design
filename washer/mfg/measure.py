import cadquery as cq,math
D='/mnt/project-files/washer/cad/parts/';V=cq.Vector;r=lambda n:cq.importers.importStep(D+n+'.step').val()
CX,CZ=300,440
T={n:r(n) for n in('tub_front','tub_rear','bearing_housing','bearing_front','bearing_rear','shaft_seal','shaft','pulley','side_panel_L','base_pan','rear_panel','drum_shell','motor','spider')}
def ray(s,y,a,r0=20,r1=290,st=.25):   # 반지름 방향 살
    ar=math.radians(a);o=[];on=False
    w=s.intersect(cq.Solid.makeCylinder(.05,r1-r0,V(CX+r0*math.cos(ar),y,CZ+r0*math.sin(ar)),V(math.cos(ar),0,math.sin(ar))))
    for q in w.Solids():
        if q.Volume()<1e-4: continue
        b=q.BoundingBox();c=[math.hypot(x-CX,z-CZ) for x,z in((b.xmin,b.zmin),(b.xmax,b.zmax))];o.append((round(min(c),1),round(max(c),1)))
    return sorted(o)
for y in(464.5,468,472,476,490,510,530,545,551.5): print('y',y,'갈비 사이 (90도) 수지',ray(T['tub_rear'],y,90),'베어링통',ray(T['bearing_housing'],y,90))
for y in(285,300,350,400,450,470): print('뒤 수조 벽 y',y,ray(T['tub_rear'],y,85,200))
for y in(90,150,200,250,275): print('앞 수조 벽 y',y,ray(T['tub_front'],y,100,200))
for a in(0,5,15,180,40,61): print('이음 테 각',a,'앞',ray(T['tub_front'],277,a,250),'뒤',ray(T['tub_rear'],283,a,250))
print('부피 cm3',{n:round(T[n].Volume()/1000) for n in('tub_front','tub_rear')})
def vol(a,b): return round(a.intersect(b).Volume())
# 앞 베어링을 앞에서 밀어 넣는 길 Ø72
p=cq.Solid.makeCylinder(36,30,V(CX,444,CZ),V(0,1,0));print('앞 베어링 길 (Ø72) 에 걸리는 수지',vol(p,T['tub_rear']));p=cq.Solid.makeCylinder(36.2,10,V(CX,463.6,CZ),V(0,1,0));print('길 여유 0.2 로 넓히면',vol(p,T['tub_rear']))
p=cq.Solid.makeCylinder(36,60,V(CX,550,CZ),V(0,1,0));print('뒤 베어링 길',vol(p,T['tub_rear']))
for n in('shaft','pulley','bearing_front','bearing_rear','bearing_housing','shaft_seal','spider'): b=T[n].BoundingBox();print(n,round(b.ymin,1),round(b.ymax,1))
print('풀리~뒤 베어링',round(T['pulley'].distance(T['bearing_rear']),2),'축 어깨~앞 베어링',round(T['shaft'].distance(T['bearing_front']),2),'베어링통 면 종류',[f.geomType() for f in T['bearing_housing'].Faces()])
for a,b in(('side_panel_L','base_pan'),('rear_panel','base_pan'),('rear_panel','side_panel_L')): print(a,b,round(T[a].distance(T[b]),2))
print('끼워맞춤 잃음 (Al-강, Ø72) 60도',round(72*11e-6*40,3),'85도',round(72*11e-6*65,3))
for t,k in((3,1),(8,1),(10.5,1)): print('식힘 시간 s, 살',t,round(t*t/(math.pi**2*.10)*math.log(8/math.pi**2*(240-50)/(110-50))))
