"""10 kg 판 합본: 디자인 step_d2 의 본체를 뒤로 7 mm 늘리고, 서랍을 hp10 물통으로 다시 만든다"""
import cadquery as cq,re,sys
D='/mnt/project-files/dryer24/design/concept_d2.py'; S=sys.argv[1]
src=open(D).read(); a=src.index('def box('); b=src.index('P["drawer"] = dr')+len('P["drawer"] = dr')
def drawer(SRC):
    g={}; exec('import os,sys,math,json\nimport cadquery as cq\n'+re.search(r'CX, CZ, RD.*?\nV = cq.Vector\n',src,re.S)[0]+src[a:b],{'SRC':SRC,**g},ns:={'SRC':SRC}) if 0 else None
    ns={'SRC':SRC}; exec('import os,sys,math,json\nimport cadquery as cq\n'+re.search(r'CX, CZ, RD.*?\nV = cq.Vector\n',src,re.S)[0]+src[a:b],ns)
    return ns['P']['drawer'].cut(ns['box'](-5,605,-9,0,776.85,860))
L=lambda p:cq.importers.importStep(p)
old=L(S+'/d2/drawer.step').val(); chk=drawer('/mnt/project-files/dryer24/hp2/out/parts').val() 
print('서랍 재현 부피',round(old.Volume()),round(chk.Volume()))
new=drawer(S+'/parts'); print('10kg 서랍',round(new.val().Volume()),new.val().isValid(),len(new.solids().vals()))
lost=cq.Workplane().add(chk).cut(cq.Workplane().add(old))      # 디자인이 서랍을 만든 뒤 더 깎은 곳 (문 옆 비탈)
if lost.solids().vals(): new=new.cut(lost); print('더 깎은 곳',round(sum(s.Volume() for s in lost.solids().vals())),'서랍',round(new.val().Volume()),new.val().isValid(),len(new.solids().vals()))
B=L(S+'/d2/body.step'); bx=lambda y0,y1:cq.Workplane().add(cq.Solid.makeBox(700,y1-y0,900,cq.Vector(-50,y0,-10)))
f=B.intersect(bx(-50,300)); r=B.intersect(bx(300,700)); m=B.intersect(bx(300,307))
nb=f.union(m).union(r.translate((0,7,0))); v=nb.val(); bb=v.BoundingBox(); print('본체',v.isValid(),round(B.val().Volume()),round(v.Volume()),bb.ymin,bb.ymax,len(nb.solids().vals()))
cq.exporters.export(new,S+'/d2/drawer.step'); cq.exporters.export(nb,S+'/d2/body.step')
P=lambda n:L(f'{S}/parts/{n}.step').val()
for n in('tank_housing','drum_shell','front_bulkhead','drum_front_ring'): 
    q=P(n); print(n,'겹침',round(new.val().intersect(q).Volume(),1),'거리',round(new.val().distance(q),2))
