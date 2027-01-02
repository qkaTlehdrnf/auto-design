"""뒤 롤러 받침 세 조각 (모두 접을 수 있음). 사용: python make.py <branch_roller/parts> <out>. 지역 좌표: 롤러 축 (0, y, -303)"""
import cadquery as cq,sys,os
V=cq.Vector;B,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
bx=lambda x0,x1,y0,y1,z0,z1: cq.Workplane().box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)).val()
cyl=lambda x,z,R,y0,y1:cq.Solid.makeCylinder(R,y1-y0,V(x,y0,z),V(0,1,0))
def fu(l):
    k=l[0]
    for q in l[1:]:k=k.fuse(q)
    return k.clean()
W=cq.importers.importStep(B+'/rear_bulkhead.step').val().intersect(bx(0,600,560,584.79,290,410))
def rel(s):   # 뒤벽 비드 비움 0.6
    for d in((0,0,0),(0,-.6,0),(.6,0,0),(-.6,0,0),(0,0,.6),(0,0,-.6)): s=s.cut(W.translate(V(*d)))
    return max(s.Solids(),key=lambda q:q.Volume())
glo=lambda q:q.rotate(V(0,0,0),V(0,1,0),-52.5).translate(V(300,0,538))
A=[bx(-32.1,32.1,519,521,-333,-289),bx(-27.9,27.9,549,551,-333,-289),bx(-32.1,32.1,519,569,-333,-331)]
for a,b in((-32.1,-30.1),(30.1,32.1)): A+=[bx(a,b,519,531,-327,-303),bx(a-4.2*(1 if a>0 else -1),b-4.2*(1 if a>0 else -1),549,561,-327,-303)]
A=fu(A).cut(cyl(0,-303,4.05,518,522)).cut(cyl(0,-303,3.2,548,552))
C=fu([bx(-30,-28,521.1,582.8,-331,-300),bx(28,30,521.1,582.8,-331,-300),bx(-30,30,580.8,582.8,-331,-300)]).cut(cyl(16,-312,7.5,579,584)).cut(cyl(-16,-312,7.5,579,584))
A=glo(A);C=glo(C)
for t in 'RL':
    old=cq.importers.importStep(f'{B}/rear_roller_bracket_{t}.step').val()
    F=old.intersect(bx(-10,610,582.8,584.8,200,500)).fuse(glo(bx(-30,30,582.8,584.8,-333,-300).cut(cyl(16,-312,2.75,582,585))) if t=='R' else glo(bx(-30,30,582.8,584.8,-333,-300).cut(cyl(16,-312,2.75,582,585))).mirror('YZ',V(300,0,0))).clean()
    for n,s in(('a',A),('c',C)):
        s=s if t=='R' else s.mirror('YZ',V(300,0,0)); s=rel(s) if n=='c' else s; cq.exporters.export(cq.Workplane(s),f'{O}/rear_roller_bracket_{n}_{t}.step')
    F=rel(F); cq.exporters.export(cq.Workplane(F),f'{O}/rear_roller_bracket_foot_{t}.step'); print(t,len(F.Solids()),F.isValid(),round(F.Volume()/1e3,1),round(A.Volume()/1e3,1),round(C.Volume()/1e3,1))
