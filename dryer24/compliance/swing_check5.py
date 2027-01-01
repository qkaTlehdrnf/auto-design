"""인증 225절: 다섯째 판 STEP, 224절의 네 자리만. 경첩 (575,140) 둘레 -14.5/0/+14.5"""
import cadquery as cq,json,sys
H='/mnt/project-files/dryer24/hp10/';D=H+'out/parts/'
names=[n if isinstance(n,str) else n['name'] for n in json.load(open(H+'out/parts.json'))]
old=set(sys.argv[1:]);print(len(names),[n for n in names if any(k in n for k in('guard','aux_fan','fan','wire','loop','edge','rubber','swing','clip'))])
P={n:cq.importers.importStep(D+n+'.step').val() for n in names}
for n in('drum_motor','drum_motor_pulley'):
    for f in cq.Workplane(obj=P[n]).faces('%CYLINDER').vals():
        g=f._geomAdaptor().Cylinder();a=g.Axis().Location();b=f.BoundingBox()
        if abs(a.X()-525)<.1 and abs(a.Z()-125)<.1:print(n,'Ø',round(2*g.Radius(),1),'y',round(b.ymin,1),round(b.ymax,1))
SW=[n for n in names if n in('drum_motor','motor_swing_plate','drum_motor_cradle','motor_swing_spring_tab','motor_earth_bracket','drum_motor_pulley')]
for n in names:
    if n.startswith(('motor_swing','drum_motor','defl')) :print(n,'덩이',[round(s.Volume()) for s in P[n].Solids()],[round(v) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(P[n].BoundingBox())])
ign=set(SW)|{'drum_belt'}
for a in(-14.5,0,14.5):
    print('==',a)
    for n in SW:
        s=P[n].rotate(cq.Vector(575,0,140),cq.Vector(575,1,140),-a);B=s.BoundingBox();o=[]
        for m,q in P.items():
            if m in ign or m.startswith('motor_swing_collar') or m=='motor_swing_stop_ring':continue
            k=q.BoundingBox();L=17 if n in('drum_motor','drum_motor_cradle') else 8
            if k.xmin>B.xmax+L or k.xmax<B.xmin-L or k.ymin>B.ymax+L or k.ymax<B.ymin-L or k.zmin>B.zmax+L or k.zmax<B.zmin-L:continue
            d=s.distance(q)
            if d<L:o.append((round(d,1),m))
        print('  ',n,sorted(o)[:10],flush=True)
