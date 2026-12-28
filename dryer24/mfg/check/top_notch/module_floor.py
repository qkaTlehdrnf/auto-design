import cadquery as cq
s=cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/hp_module_lower.step').val(); V=cq.Vector
def L(a,b,ax): return [(round(getattr(e.BoundingBox(),ax+'min'),1),round(getattr(e.BoundingBox(),ax+'max'),1)) for e in cq.Edge.makeLine(V(*a),V(*b)).intersect(s).Edges()]
print('바닥 y=',{(x,h):sorted(L((x,0,h),(x,560,h),'y')) for x in(154.5,170,300,420,437,445) for h in(36.3,37.2,38.2,39.5,42,46)})
print('좌우 x',{(y,h):sorted(L((90,y,h),(480,y,h),'x')) for y in(120,150,230,285,320,340,376,450) for h in(36.5,40,43,45.5)})
print('바닥 두께',{(x,y):sorted(L((x,y,15),(x,y,60),'z')) for x in(160,300,440) for y in(20,110,170,250,320,500)})
print('---')
print('칸막이 y298 x방향',{h:sorted(L((149,298,h),(456,298,h),'x')) for h in(36.1,37,38.5,42,50,60,69,71)})
print('섬프 창',{h:sorted(L((151.5,290,h),(151.5,390,h),'y')) for h in(36.5,40,45,47)})
b=cq.Solid.makeBox(299,2.5,8.5,V(153,107,36)); 
import glob,os
for f in glob.glob('/mnt/project-files/dryer24/hp10/out/parts/*.step'):
    n=os.path.basename(f)
    if n.startswith(('plinth','hp_mod','evap','ts_','harness')):
        q=cq.importers.importStep(f).val(); v=q.intersect(b).Volume()
        if v>.5: print('턱과 겹침',n,round(v))
q=cq.importers.importStep('/mnt/project-files/dryer24/hp10/out/parts/condensate_pump.step').val(); print('펌프',[round(q.BoundingBox().zmin,1)])
import math
for h in(3,4,4.65,5,8):
    v=0
    for i in range(299):
        d=h-(i+.5)*math.tan(math.radians(1)); v+=max(0,d)*242/1000
    print('수위 z',36+h,'뒤 방 mL',round(v))
