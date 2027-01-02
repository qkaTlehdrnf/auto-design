import cadquery as cq
V=cq.Vector
for nm,D,dz in(('건조기','/mnt/project-files/dryer24/hp10/out/parts/',0),('세탁기','/mnt/project-files/washer/cad/parts/',-90)):
    r=cq.importers.importStep(D+'door_ring.step').val();h=cq.importers.importStep(D+'hinge_door.step').val()
    for x,z in((439.1,370+dz),(439.1,690+dz),(456.5,387+dz),(456.5,673+dz)):
        o=[]
        for y in(-9,-12,-14,-15.5,-15.9,-17,-20,-24.5,-26):
            f=[]
            for R in(3.0,4.3,5.5):
                t=cq.Solid.makeCylinder(R+.2,.1,V(x,y,z),V(0,1,0)).cut(cq.Solid.makeCylinder(R-.2,.1,V(x,y,z),V(0,1,0)));f.append(round(100*t.intersect(r).Volume()/t.Volume()))
            o.append((y,f))
        print(nm,(x,z),'고리 살 % (반지름 3, 4.3, 5.5):',o)
    print('경첩판~고리',h.distance(r),round(h.intersect(r).Volume(),1))
