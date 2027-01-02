# VS1 겉모습 고친 안 D1 (디자인). 안쪽 부품 자리는 그대로, 겉만. python d2.py <neck|cap|batt|draw>
import cadquery as cq,math,os,sys
J=sys.argv[1]; L=lambda n:cq.Workplane().add(cq.importers.importStep(f'stl/{n}.step').val()); W=cq.Workplane; os.makedirs('d1',exist_ok=True)
cyl=lambda r,z0,z1:W('XY',origin=(0,0,z0)).circle(r).extrude(z1-z0)
ring=lambda a,b,z0,z1:W('XY',origin=(0,0,z0)).circle(a).circle(b).extrude(z1-z0)
def box(x0,x1,y0,y1,z0,z1): return W().add(cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0)))
def out(n,w):
    s=w.val() if w.solids().size()==1 else cq.Compound.makeCompound(w.solids().vals()); s.exportStl(f'd1/{n}.stl',.05,.1); s.exportStep(f'd1/{n}.step'); print(n,'덩어리',w.solids().size(),'cm3',round(s.Volume()/1e3,2))
if J=='neck':
    def sec(x,hy,z0,z1,r): return cq.Sketch().rect(2*hy,z1-z0).vertices().fillet(r)._faces.Faces()[0].outerWire().moved(cq.Plane(origin=(x,0,(z0+z1)/2),xDir=(0,1,0),normal=(1,0,0)).location)
    neck=lambda o:W().add(cq.Solid.makeLoft([sec(16,53-o,.6+o,53.2-o,5),sec(100,25-o,1.4+o,53.2-o,12),],True)).union(W().add(cq.Solid.makeLoft([sec(99.9,25-o,1.4+o,53.2-o,12),sec(129,22.-o,2.6+o,52.4-o,17)],True)))
    full=neck(0); skin=full.cut(neck(1.8)).cut(cyl(55.0,-5,80)).cut(box(-80,20,-80,80,-20,90))
    lip=full.intersect(box(127,129,-40,40,-9,60)).cut(W('YZ',origin=(120,0,25)).circle(20).extrude(20)).cut(box(120,135,-5.6,5.6,42,51.7)).cut(box(120,135,-5.2,5.2,0,10))
    skin=skin.union(lip).cut(box(103,112,-5,5,-2,6)); out('neck',skin)
    pl=W('XY',origin=(0,0,3.4)).polyline([(20,-50),(99,-17),(99,17),(20,50)]).close().extrude(2.9).union(W('XY',origin=(0,0,43.7)).polyline([(20,-50),(99,-17),(99,17),(20,50)]).close().extrude(2.9)).cut(cyl(55,-10,60))
    print('판 cm3',sum(s.Volume() for s in pl.solids().vals())/1e3,'덮개 밖',sum(s.Volume() for s in pl.cut(full).solids().vals()))
if J=='cap':      # 건조기 문을 닮은 윗면: 금속 테 + 검은 원판
    T=W('XZ').polyline([(50.5,176),(50.5,178.4),(52,179),(55.3,176.6),(55.3,171),(50.5,171)]).close().revolve(360,(0,0,0),(0,1,0)).edges('>Z').fillet(.5); out('cap_ring',T)
    out('cap_disc',cyl(50.3,176,178.0).edges('>Z').fillet(.5))
if J=='batt': out('batt_case',box(-164,-88,-36.5,36.5,97,159.5).edges('|X').fillet(11.5).faces('<X').edges().fillet(6)); out('batt_front',box(-87.6,-74,-36.5,36.5,97,159.5).edges('|X').fillet(11.5))
if J=='draw': out('filter_drawer',L('filter_drawer').intersect(cyl(54.9,90,130)))
