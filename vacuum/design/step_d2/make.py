# VS1 겉모습 둘째 안 D2 (디자인): 법률 판정 (USD818222S1) 대로 목은 네모난 곧은 다리, 윗면은 배터리까지 이어진 기운 한 면. python d3.py <neck|lid|batt|draw>
import cadquery as cq,math,os,sys
J=sys.argv[1]; HY=float(os.environ.get('HY','36.5')); L=lambda n:cq.Workplane().add(cq.importers.importStep(f'stl/{n}.step').val()); W=cq.Workplane; O='d2'; os.makedirs(O,exist_ok=True)
cyl=lambda r,z0,z1:W('XY',origin=(0,0,z0)).circle(r).extrude(z1-z0)
def box(x0,x1,y0,y1,z0,z1): return W().add(cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0)))
SL,Z0=float(os.environ.get('SL','.0733')),180.03
def under(d=0): return W('XZ',origin=(0,100,0)).polyline([(-300,-200),(100,-200),(100,Z0+SL*100-d),(-300,Z0-SL*300-d)]).close().extrude(200)
def out(n,w):
    s=w.val() if w.solids().size()==1 else cq.Compound.makeCompound(w.solids().vals()); s.exportStl(f'{O}/{n}.stl',.05,.1); s.exportStep(f'{O}/{n}.step'); print(n,'덩어리',w.solids().size(),'cm3',round(s.Volume()/1e3,2))
if J=='neck':      # 배터리 상자와 같은 폭 73 의 네모 다리, 앞 끝은 비스듬히 자름. 윗면 가운데에 검은 전선 덮개
    rake=lambda d:W('XZ',origin=(0,100,0)).polyline([(-50,-20),(112-d,-20),(112-d,0),(129.5-d,53.5),(129.5-d,80),(-50,80)]).close().extrude(200)
    f=box(20,160,-HY,HY,.6,53.2).edges('|X').fillet(3).intersect(rake(0)).faces('>X').edges().fillet(1.5)
    i=box(15,160,-HY+1.5,HY-1.5,2.1,51.7).intersect(rake(1.6))
    s=f.cut(i).cut(cyl(55.0,-5,80)).cut(W('YZ',origin=(100,0,25)).circle(20).extrude(60)).cut(box(120,140,-5.6,5.6,42,51.7)).cut(box(100,125,-5.2,5.2,-2,10))
    strip=box(40,140,-13,13,53.1,53.35).intersect(rake(1.2)).cut(cyl(58.4,0,80)); out('neck',s); out('strip',strip)
if J=='lid':       # 돌려 여는 혀 셋을 살리려고 뚜껑은 둥글게 두되, 윗면은 테 없이 기운 한 면이고 뒤의 다리·배터리로 이어짐
    o=cyl(55,174.2,200).intersect(under()); k=cyl(53.5,170,200).intersect(under(1.5)); out('lid',o.cut(k))
    b=box(-73.7,0,-36.5,36.5,164,200).cut(cyl(55.35,150,210)).intersect(under()); b=b.cut(box(-72.2,0,-35,35,160,200).cut(cyl(56.9,150,210)).intersect(under(1.5))); out('bridge',b)
    u=box(-72,-60,-20,20,160,200).intersect(under(-.05)).cut(under(1.0)); out('ui_window',u)
if J=='batt':
    zb=Z0-SL*74; top=W('XZ',origin=(0,100,0)).polyline([(-300,-200),(-74,-200),(-74,zb),(-164,161.2),(-300,161.2-136*(zb-161.2)/90)]).close().extrude(200)
    def hull(x0,x1): return W('YZ',origin=(x0,0,0)).moveTo(-36.5,200).lineTo(-36.5,97).lineTo(36.5,97).lineTo(36.5,200).close().extrude(x1-x0).edges('|X and <Z').fillet(11.5).intersect(top)
    o=hull(-164,-88).faces('<X').edges().fillet(4); out('batt_case',o.faces('>Z').edges('#Y or |Y').fillet(1.0) if 0 else o); out('batt_front',hull(-87.6,-74.2)); add=hull(-164,-74.2).cut(box(-170,-70,-50,50,90,159.5)); print('배터리 위로 늘어난 높이', add.val().BoundingBox().zmax, '늘어난 옆벽+뒤벽 cm3 (살 2)', round((2*90*(zb+161.2)/2-2*90*159.5+73*(161.2-159.5))*2/1e3,2))
if J=='draw': out('filter_drawer',L('filter_drawer').intersect(cyl(54.9,90,130)))
