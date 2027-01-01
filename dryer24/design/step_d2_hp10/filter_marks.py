"""필터 1 (보풀), 2 (바닥) 의 볼록 번호와 바닥 필터 손잡이. 설계 최신 STEP 에 덧붙여 새 STEP 을 만든다. 금형은 앞 (-y) 으로 빠짐"""
import cadquery as cq,os,math
D=os.path.dirname(os.path.abspath(__file__))+'/'; P=os.path.abspath(D+'../../hp10/out/parts')+'/'; V=cq.Vector
FONT=os.environ.get('FONT','')
box=lambda a,b,c,d,e,f:cq.Solid.makeBox(b-a,d-c,f-e,V(a,c,e))
def big(s): return max(s.Solids(),key=lambda q:q.Volume())
def text(t,h):      # x-z 평면 글자, 키 h, 가운데 원점, 뒤 (+y) 로 20
    s=cq.Workplane('XZ').text(t,h*1.4,-20,kind='bold').val() if hasattr(cq.Workplane('XZ').text(t,h*1.4,-20,kind='bold').val(),'BoundingBox') else None
    b=s.BoundingBox(); return s.translate(V(-(b.xmin+b.xmax)/2,-b.ymin,-(b.zmin+b.zmax)/2)),h/(b.zmax-b.zmin)
# ---- 필터 1: 손잡이 윗면을 앞으로 19도 기울임
Y0,Z0,Y1,Z1=64.5,345.5,77.5,350.; A=math.atan2(Z1-Z0,Y1-Y0)
def roof(dz,x0,x1): # 비탈에서 dz 내린 면의 위쪽 전부
    z=lambda y:Z0+(y-Y0)*math.tan(A)+dz
    return cq.Workplane('YZ',origin=(x0,0,0)).polyline([(60,z(60)),(90,z(90)),(90,z(90)+40),(60,z(60)+40)]).close().extrude(x1-x0).val()
def filter1():
    s=cq.importers.importStep(P+'lint_filter.step').val(); sol=s.Solids(); m=max(sol,key=lambda q:q.Volume()); rest=[q for q in sol if q is not m]
    cav=box(282,318,66.5,77.5,335,347)
    new=m.fuse(box(281,319,65.5,78.5,342,349)).cut(roof(0,270,330)).cut(cav.cut(roof(-2.6,270,330)))
    t,k=text('1',1); h=7.5; sl=h*k      # 비탈 위 키 7.5 → 앞에서 본 키는 sin 배
    g=t.transformGeometry(cq.Matrix([[sl*1.0,0,0,300],[0,1,0,0],[0,0,sl*math.sin(A),0]]))
    zc=Z0+(71.6-Y0)*math.tan(A); g=g.translate(V(0,60,zc)); d=.5/math.sin(A)
    band=roof(0,270,330).cut(roof(d*math.tan(A),270,330))
    new=new.fuse(g.intersect(band).intersect(box(270,330,64.5,79.5,340,351.5))).clean()
    return new,rest
SX=(200.,400.)
plates=[cq.Solid.makeCylinder(5.95,.8,V(x,.3,228),V(0,1,0)) for x in SX]
def flap():      # 자석을 x54·534 에서 x200·400 으로 옮김: 필터 2 가 없으면 붙을 곳이 없어 덮개가 안 닫힘
    f=big(cq.importers.importStep(P+'kick_flap.step').val())
    for x in(60.,540.): f=f.fuse(box(x-6.5,x+6.5,-1.9,f_back,221.5,234.5))
    for x in SX: f=f.fuse(box(x-8,x+8,-1,0,220,236)).cut(box(x-6.05,x+6.05,-1.8,3.1,221.95,234.05))
    return f.clean()
f_back=0.
# ---- 필터 2: 앞판 가운데 오목 + 가운데 손잡이 40 x 34, 앞면 같은 높이, 번호는 0.5 파고 0.5 볼록
def filter2():
    s=big(cq.importers.importStep(P+'plinth_filter_cassette.step').val()); cx,cz,W,H,G,DEP,T=300,143.,104,36,40,22,2.0
    dr=lambda x0,x1,z0,z1,y0,y1,a:cq.Workplane('XZ',origin=((x0+x1)/2,y0,(z0+z1)/2)).rect(x1-x0,z1-z0).extrude(-(y1-y0),taper=a).val()
    out=box(cx-W/2-T,cx+W/2+T,3.0,1.5+DEP+T,cz-H/2-T,cz+H/2+T); inn=dr(cx-W/2,cx+W/2,cz-H/2,cz+H/2,1.0,1.5+DEP,1.5)
    grip=cq.Workplane('XZ',origin=(cx,1.5+DEP,cz)).rect(G+1,H-10).extrude(DEP,taper=1.5).val(); core=cq.Workplane('XZ',origin=(cx,1.5+DEP+T+1,cz)).rect(G+1-2*T,H-10-2*T).extrude(DEP+T+1-T-.5,taper=1.5).val()
    s=s.fuse(out).cut(inn).fuse(grip).cut(core)
    # 옆면 결: 앞뒤 방향 (y) 줄, 솟음 0.5, 너비 1.2, 간격 3 → 언더컷 없음, 젖은 손의 물이 골로 빠짐
    wide=cq.Workplane('XZ',origin=(cx,1.5+DEP,cz)).rect(G+2,H-10).extrude(DEP,taper=1.5).val()
    for k in range(-3,4): s=s.fuse(wide.intersect(box(cx-30,cx+30,3.0,1.5+DEP,cz+3*k-.6,cz+3*k+.6)))
    s=s.cut(core)
    for x0,x1 in((165.9,167.5),(432.5,434.1)):      # 스펀지 뒤 턱 1.5 (스펀지가 눌려 자리를 냄)
        for z in(75,143,211): s=s.fuse(box(x0,x1,138.8,140,z-10,z+10))
    for x in SX:      # 덮개 자석이 붙는 STS430 원판 자리 (앞면 y0.3)
        s=s.fuse(cq.Solid.makeCylinder(8,1.6,V(x,.5,228),V(0,1,0))).cut(cq.Solid.makeCylinder(6,.8,V(x,.3,228),V(0,1,0)))
    t,k=text('2',1); h=16.; g=t.transformGeometry(cq.Matrix([[h*k,0,0,cx],[0,1,0,1.5],[0,0,h*k,cz]])).intersect(box(cx-20,cx+20,1.5,2.0,cz-20,cz+20))
    pan=box(cx-14,cx+14,1.0,2.0,cz-10.5,cz+10.5)
    return s.cut(pan).fuse(g).clean()
if __name__=='__main__':
    a,rest=filter1(); b=filter2(); c=flap(); print('덮개',len(c.Solids()),'덮개~필터 틈',round(c.distance(b),2),'겹침',round(c.intersect(b).Volume(),2),'원판~자석',.3)
    cq.exporters.export(cq.Workplane().add(c),D+'kick_flap_interlock.step'); cq.exporters.export(cq.Workplane().add(cq.Compound.makeCompound(plates)),D+'filter2_strikes.step')
    for n,s in(('filter1',a),('filter2',b)):
        q=s.BoundingBox();print(n,'덩어리',len(s.Solids()),[round(v,2) for v in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)],'부피',round(s.Volume()))
    cq.exporters.export(cq.Workplane().add(cq.Compound.makeCompound([a.Solids()[0]]+rest)),D+'lint_filter_mark1.step');cq.exporters.export(cq.Workplane().add(b),D+'plinth_filter_cassette_mark2.step')
    for n,s in(('f1',a),('f2',b)): cq.exporters.export(cq.Workplane().add(s),os.path.expanduser(f'~/work/{n}.stl'),tolerance=.03,angularTolerance=.1)
