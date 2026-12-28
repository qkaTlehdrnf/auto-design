import cadquery as cq,math
L=lambda n:cq.Compound.makeCompound(cq.importers.importStep(n+'.step').solids().vals())
R,H,F=L('door_ring'),L('hinge_door'),L('glass_foam')
def top(s,r,a):
    p=cq.Vector(300+r*math.cos(a),-45,530+r*math.sin(a)); c=cq.Edge.makeLine(p,p+cq.Vector(0,40,0)).intersect(s); y=[e.BoundingBox().ymin for e in c.Edges()]; return min(y) if y else None
tot=sup=0
for d in range(3,360,12):
    a=math.radians(d); row=[]
    for k in range(25):
        r=220.25+.25*k; f=top(F,r,a)
        if f is None: continue
        y=[t for t in(top(R,r,a),top(H,r,a)) if t is not None]; b=min(y) if y else 99; fb=-27.6 if d not in() else 0
        tot+=1; ok=b<-27.0; sup+=ok; row.append((r,ok))
    s=[r for r,o in row if o]; print(d,'폼 폭 점',len(row),'받쳐짐',len(s),(min(s),max(s)) if s else '-')
print('받쳐진 비율 %.0f %%'%(100*sup/tot))
for d in(20,60,90,150,200,270): 
    a=math.radians(d); r=[x/4 for x in range(210*4,229*4) if (top(R,x/4,a) or 0)<-27.5]; print(d,'고리 턱 (y -27.6) 반지름',(r[0],r[-1]) if r else None)
