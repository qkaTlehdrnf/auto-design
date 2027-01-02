"""문 경첩 Ø10 꼴 (2027-01-02 KST). QA 가 Ø6 핀 꼴의 걸기 시험 불합격을 찾음 (220 N 에 핀 899 MPa).
핀 Ø10 하나, 고정 쪽 부시 가운데 사이 150, 문 쪽 눈 (강관) 은 부시 바로 바깥 (하중 면 끝끼리 1.5), 겉 원통 반길이 102 (24인치와 공통).
좌표는 27인치 (24인치는 x -72.5). 위아래 대칭이라 180도 돌려 왼쪽에도 씀."""
import cadquery as cq,math,os
V=cq.Vector; X0,Y0,Z0=597.5,-22.,530.
S24=__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/base24/"   # 얼린 사본
def L(p): return cq.importers.importStep(p).val() if len(cq.importers.importStep(p).vals())==1 else cq.Compound.makeCompound([q for s in cq.importers.importStep(p).vals() for q in s.Solids()])
def box(a,b,c,d,e,f): return cq.Solid.makeBox(b-a,d-c,f-e,V(a,c,e))
def zc(D,a,b,x=X0,y=Y0): return cq.Solid.makeCylinder(D/2,b-a,V(x,y,a),V(0,0,1))
def yc(D,a,b,x,z): return cq.Solid.makeCylinder(D/2,b-a,V(x,a,z),V(0,1,0))
def pz(pts,a,b): return cq.Workplane("XY").workplane(offset=a).polyline(pts).close().extrude(b-a).val()
def one(s): s=s.clean(); return max(s.Solids(),key=lambda q:q.Volume())
def pm(f):
    """+z 쪽 꼴을 만들어 아래에도 (z 530 거울)"""
    a=f(); return a,a.mirror("XY",V(0,0,Z0))
def earp(g=0.):
    """눈으로 가는 혀의 넓은 자리: 바깥 모서리를 비스듬히 (306 MPa 였던 들어간 모서리)"""
    return [(560,Z0+T0-g),(583+g,Z0+T0-g),(583+g,Z0+73-g),(585.5+g,Z0+80.5-g),(587.5,Z0+83.-g),(589.5,Z0+83.5-g),(X0,Z0+83.5-g),(X0,Z0+95.5+g),(590,Z0+95.5+g),(583.5+g,Z0+99.5+g),(570.3+g,Z0+112+g),(551+g,Z0+136+g),(543,Z0+136+g),(540,Z0+112),(546.8,Z0+98),(552.6,Z0+85),(557,Z0+72)]
def pxz(pts,y0,y1): return cq.Workplane("XZ",origin=(0,y0,0)).polyline(pts).close().extrude(-(y1-y0)).val()
T0,T1=48.,70.   # 눌러 내리는 깊이가 0 -> 4.5 로 이어지는 자리 (끊으면 들어간 모서리 569 MPa)
JOG=[(530,-28),(572,-28),(583,-23.5),(X0,-23.5),(X0,-20.5),(582.4,-20.5),(571.4,-25),(530,-25)]   # 혀를 4.5 뒤로 꺾어 핀 가운데를 지나게 (생산기술 ①)
AR=(60.,82.); BU=(68.,82.); EY=(83.5,95.5); BAR=(31.3,102.)    # 가운데에서 (고정 팔, 부시 몸통, 문 쪽 눈, 겉 원통)
SCR=((600.5,Z0-45),(600.5,Z0+45),(590.5,Z0-88),(590.5,Z0+88)); LOC=((589.5,Z0-70),(589.5,Z0+70))
ARM=[(585,2.),(585,0.),(586.6,-10.),(588.5,-22.),(597.5,-22.),(601.,-13.7),(597.,-12.6),(596.,-7.),(602.,0.),(602.,2.)]
def fixed():
    s=box(585,614.5,0,5,Z0-96,Z0+96).fuse(box(583.7,590,0,5,Z0-96,Z0-83),box(583.7,590,0,5,Z0+83,Z0+96)).intersect(yc(484,-1,6,372.5,Z0))
    for m in pm(lambda: pz(ARM,Z0+AR[0],Z0+AR[1]).fuse(zc(18,Z0+AR[0],Z0+AR[1]))): s=s.fuse(m)
    s=s.cut(box(560,640,0,5,0,999).cut(yc(484,-1,6,372.5,Z0)))
    s=s.cut(zc(12.,Z0-99,Z0+99)).clean()
    for m in pm(lambda: zc(12.6,Z0+61,Z0+68)): s=s.cut(m)   # 안쪽 끝 60~61 은 Ø12 턱 (접점 고리를 가둠, 생산기술 13절)
    for m in pm(lambda: zc(18,Z0+BU[0]-1,Z0+BU[1]).cut(zc(12,Z0+BU[0]-2,Z0+BU[1]+1))): s=s.fuse(m)
    for x,z in SCR: s=s.cut(yc(5.5,-1,6,x,z))
    s=s.clean(); ed=[q for q in s.Edges() if q.geomType()=="CIRCLE" and abs(q.Center().y-5)<.01 and q.Length()>60]
    if ed: s=s.chamfer(2.5,None,ed)   # 앞판 오목 벽의 R 을 피함
    for z in(TAP3[1],1060-TAP3[1]): s=s.cut(box(584,586,-1,6,z-6,z+6))   # 상자 잡는 M3 머리와 1.7 넘게 떨어지게
    for x,z in LOC: s=s.fuse(yc(4.,4.9,7.2,x,z))
    return one(s)
def bushes():
    """턱 쪽 안 모서리 R0.5: 핀에 닿는 가장자리의 한 점 262 MPa 를 낮춤 (QA 2027-01-02 04:33)"""
    def f():
        s=zc(12,Z0+BU[0],Z0+BU[1]).fuse(zc(14,Z0+BU[1],Z0+BU[1]+1.25)).cut(zc(10,0,999)).clean(); e=Z0+BU[1]+1.25
        return s.fillet(.5,[k for k in s.Edges() if k.geomType()=="CIRCLE" and abs(k.Center().z-e)<.01 and abs(k.radius()-5)<.01])
    return pm(f)
def contacts():
    """접지: 고정 눈 안의 핀 둘레 접점 고리 둘 (STS301 강한 급 0.15, 폭 5.5, 물결 다섯의 C 꼴). 핀이 들어간 꼴: 반지름 5.02~6.28"""
    def f():
        n=5; P=[]
        for k in range(0,181): a=math.radians(10+340*k/180); q=5.65+.55*math.cos(n*(a-math.radians(10))*360/340); P.append((X0+q*math.cos(a),Y0+q*math.sin(a),q,a))
        o=[(X0+(q+.075)*math.cos(a),Y0+(q+.075)*math.sin(a)) for _,_,q,a in P]; i=[(X0+(q-.075)*math.cos(a),Y0+(q-.075)*math.sin(a)) for _,_,q,a in P]
        return pz(o+i[::-1],Z0+61.3,Z0+66.8)
    return cq.Compound.makeCompound(list(pm(f)))
# 위쪽은 부시 턱이 문 무게를 받음: 실제로는 문이 CAD 보다 0.25 내려앉아 위 틈 0, 아래 틈 1.75
def screws():
    """고정 나사 M5x14 넷 (T25, 머리 Ø9.5 x3): 바깥 둘은 막이 강 통 위, 안쪽 둘은 바닥 위. QA 메시용"""
    return cq.Compound.makeCompound([yc(9.5,y-3.,y,x,z).fuse(yc(5.,y-.1,y+14,x,z)) for (x,z),y in zip(SCR,(0,0,-3.1,-3.1))])
def gsleeves(): return cq.Compound.makeCompound([yc(8.,-3.1,0,x,z).cut(yc(5.3,-4,1,x,z)) for x,z in SCR[2:]])   # 막이의 강 통
TAP3=(581.5,575.)   # 보강 상자를 앞판에 따로 잡는 M3x8 (생산기술 16절)
def tapscrew(): return yc(5.5,3.1,5,*TAP3).fuse(yc(3.,4.9,13.,*TAP3))
def pin():
    p=one(zc(10,Z0-96,Z0+96)); p=p.chamfer(2.,.5,[e for e in p.Edges() if e.geomType()=="CIRCLE"]); p=p if p.isValid() else one(zc(10,Z0-94,Z0+94).fuse(zc(9,Z0-96,Z0+96)))
    for z in(Z0-89.5,Z0+89.5): p=p.cut(cq.Workplane("XY").polyline([(4.5,z-2.5),(5.2,z-3.71),(5.2,z+3.71),(4.5,z+2.5)]).close().revolve(360,(0,0,0),(0,1,0)).val().rotate(V(0,0,0),V(1,0,0),90).translate(V(X0,Y0,0)))     # 둘레 홈 (폭 5, 깊이 0.5): 눌림 나사가 걸림
    p=p.cut(zc(3.3,Z0-97,Z0-86.5)).cut(zc(3.3,Z0+86.5,Z0+97))   # 양 끝 M4 깊이 8 (빼는 나사산)
    return one(p)
SET=math.radians(300.)   # 눌림 나사 방향 (문을 열면 왼쪽을 봄)
def setscr(d,a,b,z):
    u=V(math.cos(SET),-math.sin(SET),0); return cq.Solid.makeCylinder(d/2,b-a,V(X0,Y0,z)+u*a,u)
def sets(): return [setscr(4,4.5,11.0,Z0+s*89.5) for s in(-1,1)]
JOGB=[(530,-28),(577.,-28),(583,-25.14),(X0,-25.14),(X0,-22.14),(582.4,-22.14),(576.4,-25),(530,-25)]   # 높이 62: 깊이 2.86, 꺾임은 x576.5 부터 (세탁기 유리 받침 통 (571.5, +-57) 둘레 Ø9 를 평평하게)
def ramp():
    sec=lambda p,z: cq.Wire.makePolygon([V(x,y,z) for x,y in p],close=True)
    flat=[(x,-28. if i<4 else -25.) for i,(x,_) in enumerate(JOGB)]
    return cq.Solid.makeLoft([sec(flat,Z0+T0),sec(JOGB,Z0+62)],True).fuse(cq.Solid.makeLoft([sec(JOGB,Z0+62),sec(JOG,Z0+T1)],True)).clean()
def beads(k=5.6,z0=None,ex=0.):
    """눈 용접 줄 (앞뒤, 목 3.0; 3.5 를 넘지 말 것): 판 면과 관 사이 세모, 바깥 끝은 3 mm 에 걸쳐 줄어듦"""
    def tri(sg,f,z):
        y=Y0+sg*1.5; q=f*k; x=lambda u: X0-math.sqrt(81-u*u); u=1.5+q
        return cq.Wire.makePolygon([V(x(1.5)-q,y-sg*.3,z),V(x(1.5)-q,y,z),V(x(u),Y0+sg*u,z),V(x(u)+1.2,Y0+sg*(u-.6),z),V(x(1.5)+1.5,y-sg*.3,z)],close=True)
    o=[]
    for sg in(-1,1):
        o+=[cq.Solid.makeLoft([tri(sg,1.,z0 or Z0+EY[0]),tri(sg,1.,Z0+EY[1]+ex)],True),cq.Solid.makeLoft([tri(sg,1.,Z0+EY[1]+ex),tri(sg,.35,Z0+EY[1]+3+ex)],True).intersect(pxz(earp(.4 if ex else 0.),-40,0))]
    return o
def eyes(plate,hole=True):
    """문 쪽 경첩판: 옛 말린 눈을 떼고 이음매 없는 강관 (바깥 18, 안 10) 을 용접"""
    s=plate.cut(box(583.,620,-40,0,Z0-70,Z0+70))
    for m in pm(lambda: box(568.,620,-40,0,Z0+T0,Z0+125)): s=s.cut(m)
    for m in pm(lambda: ramp().fuse(pz(JOG,Z0+T1,Z0+136)).intersect(pxz(earp(),-40,0)).fuse(zc(18,Z0+EY[0],Z0+EY[1]))): s=s.fuse(m)
    for b in beads():
        for k in b.Solids(): s=s.fuse(k,k.mirror("XY",V(0,0,Z0)))
    lim=box(300,900,-60,0,0,999)
    s=s.cut(zc(10,0,999))
    for z in(Z0-89.5,Z0+89.5)*hole: s=s.cut(setscr(3.3,0,12,z))
    for x,z in((567.2,458.),(567.2,602.)): s=s.cut(yc(3.3,-32,-19,x,z))   # 세탁기 유리 받침 통 M4 탭 (door_frame.GLASS 와 같게; 혀를 다시 붙인 뒤 뚫어야 남음)
    return one(s.intersect(lim))
def door_gap(r,rib=False):
    """문 테·고리: 고정 눈이 도는 자리 (반지름 +1.2) 와 문 쪽 눈·경첩판 혀 자리 비우기"""
    for m in pm(lambda: zc(20.4,Z0+AR[0]-1,Z0+EY[0]).fuse(zc(19.,Z0+EY[0]-.3,Z0+96.5)).fuse(box(583,X0,-28.,-16.,Z0+EY[0]-.3,Z0+EY[1]+.5)).fuse(pxz(earp(.4),-28.4,-24.65)).fuse(pxz(earp(.4),-28.4,-19.9).cut(box(0,570.5,-40,0,0,999)))): r=r.cut(m)
    r=r.cut(box(585.5,597.,-28.,-16.,Z0-37,Z0+37))   # 더 물리면 12 mm 손가락이 더 눌림 (디자인 2027-01-02 04:12)
    if rib:   # 고리 뒤 경첩 쪽 틈을 메우는 살: 뒷면은 막이와 12 가 되게 y-18.8 (세탁기가 11.0 을 찾음) (디자인 손가락 계산 2027-01-02 03:5x: 5.6 mm 가 끼던 곳), 경첩판과 0.5
        P=os.path.dirname(os.path.abspath(__file__))+"/parts/"; hd=L(P+"hinge_door.step").intersect(box(575,595,-32,-10,Z0-100,Z0+100))
        for m in pm(lambda: box(583.6,586.9,-24.,-18.8,Z0+58.5,Z0+82.9).cut(box(583.,588.,-25.,-20.,Z0+77.,Z0+86.))):
            for k in range(25): a=k*math.pi/12; q=.52*(k<24); m=m.cut(hd.translate(V(q*math.cos(a),q*math.sin(a),0)))
            m=m.cut(box(584.8,585.7,-23.4,-17.,Z0+59.8,Z0+81.6),box(584.8,585.7,-23.4,-17.,Z0-81.6,Z0-59.8)); r=r.fuse(m)   # 1.2 살 둘, 양 끝을 이음 (생산기술 30절)
    if rib:
        for m in pm(lambda: box(583.,584.8,-25.,-20.,Z0+73.8,Z0+77.5)): r=r.cut(m)   # 경첩판 비스듬한 끝 앞에 남던 0.28 조각 (생산기술 33절)
    return one(r)   # 가운데 끝 3 mm 물림 (손가락: 닫힌 틈 12, 인증 297절)
def barrels():
    def f():
        a,b=Z0+BAR[0],Z0+BAR[1]; s=zc(28.4,a,b)
        s=s.fillet(2.5,[e for e in s.Edges() if e.geomType()=="CIRCLE" and e.Center().z>b-.1])
        s=s.cut(zc(18.3,a-1,Z0+96.2)).cut(zc(19.,Z0+AR[0]-.8,Z0+AR[1]+1.)).cut(zc(12.2,a,b+1))   # 고정 눈 구간만 안 반지름 9.5 (인증 297절)
        s=s.cut(yc(480.5,-60,-23.8,372.5,Z0))      # 문 테가 들어오는 자리 (지금 원통과 같음)
        s=s.cut(box(560,590.5,-28.,-16.,a-1,Z0+96.2)).cut(pxz(earp(.4),-28.4,-19.9))   # 경첩판 혀와 양쪽 용접 비드가 지나는 홈
        for i,b in enumerate(beads(6.4,a-1,.5)):
            for k in(0.,.4): s=s.cut(b.translate(V(-k,-k if i<2 else k,0)))   # 용접 줄 (원통을 축 방향으로 밀어 끼우는 길까지)
        pts=[(X0,Y0)]+[(X0+30*math.cos(math.radians(t)),Y0-30*math.sin(math.radians(t))) for t in range(165,382,9)]
        s=s.cut(pz(pts,Z0+AR[0]-.8,Z0+AR[1]+2.3))        # 고정 팔이 지나는 창 (열림 0~110도)
        return s.cut(setscr(4.3,5,16,Z0+89.5))
    a=f(); a=one(a); return a.mirror("XY",V(0,0,Z0)),a
def plugs(): 
    a=zc(12.,Z0+96.4,Z0+BAR[1]).cut(zc(2.5,Z0+97.4,999))   # M3 막힌 구멍: 밑 1 mm, 온전한 나사산 4 mm. 위아래 같은 부품
    return a.mirror("XY",V(0,0,Z0)),a
def doorsweep(z,a1=108.5,da=.75):
    """문 쪽 부품이 0~107도 (+1.5) 에서 지나는 단면 (shapely, 높이 z)"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union; from shapely import affinity
    P=os.path.dirname(os.path.abspath(__file__))+"/parts/"; o=[]
    for n in("door_trim","door_ring","hinge_door"):
        for f in L(S24+"door_ring_0320.step" if n=="door_ring" else P+n+".step").intersect(box(540,640,-45,10,z,z+.02)).Faces():
            if f.normalAt().z>.9: o.append(Polygon([(p.x,p.y) for e in [f.outerWire()] for p in [e.positionAt(k/300) for k in range(300)]]).buffer(0))
    u=unary_union(o); return unary_union([affinity.rotate(u,k*da,origin=(X0,Y0)) for k in range(int(a1/da)+1)])
def fillgap():
    """막이 가운데 (±29.5) 안쪽 홈: 문이 지나는 자리 + 0.7 만 남기고 메움 (4 mm 봉이 걸리던 곳)"""
    from shapely.geometry import Polygon,Point; from shapely.ops import unary_union
    s=unary_union([doorsweep(Z0+z) for z in(-27.,-14.,.3,14.,27.)]).buffer(.7)
    q=Polygon([(586.5,0),(586.5,-7),(591.5,-18.5),(597.5,-18.5),(600,0)]).difference(s).difference(Point(X0,Y0).buffer(5.9)).buffer(-.3).buffer(.3)
    q=max(q.geoms,key=lambda k:k.area) if q.geom_type=="MultiPolygon" else q; q=q.simplify(.03); print("막이 메움 넓이",round(q.area,1))
    return pz(list(q.exterior.coords)[:-1],Z0-29.5,Z0+29.5)
def shut12():
    """문을 닫았을 때 문 고리·경첩판에서 12.1 안쪽 (가운데 ±29.6): 막이를 여기서 비움 (인증 297절 1)"""
    from shapely.geometry import Polygon,box as bx; from shapely.ops import unary_union
    P=os.path.dirname(os.path.abspath(__file__))+"/parts/"; o=[]
    for n in("door_ring","hinge_door"):
        s=L(S24+"door_ring_0320.step" if n=="door_ring" else P+n+".step")
        for z in(-28.,-10.,.3,12.,28.):
            for f in s.intersect(box(540,597.,-45,-10,Z0+z,Z0+z+.02)).Faces():
                if f.normalAt().z>.9: o.append(Polygon([(p.x,p.y) for p in [f.outerWire().positionAt(k/400) for k in range(400)]]).buffer(0))
    q=unary_union(o).buffer(12.1).intersection(bx(570,-45,600,10)).simplify(.02)
    return pz(list(q.exterior.coords)[:-1],Z0-29.6,Z0+29.6)
def trimend():
    """문 테 가운데 끝: 막이의 앞 살 밑을 메운 자리 (x594.6 까지) 를 108.5도에서 0.7 비킴 (생산기술 24절 1)"""
    return box(586.,595.35,-16.6,-5.,Z0-30.6,Z0+30.6).rotate(V(X0,Y0,0),V(X0,Y0,1),-108.5)
def trimcore():
    """문 테 가운데 통살을 뒤에서 판 홈 (폭 3 이하, 겉살 2.5 이상, 가로 살 둘; 생산기술 26절)"""
    o=[]
    for a,b in((600.,602.7),(605.2,608.)):
        for u,w in((-28.,-10.3),(-8.7,8.7),(10.3,28.)): o.append(box(a,b,-40,-15,Z0+u,Z0+w).intersect(zc(2*RC,Z0-30,Z0+30)))
    return cq.Compound.makeCompound(o)
RC=11.3
def underfill(g):
    """앞 살 밑의 빈 곳을 앞뒤로 빠지게 메우고 (x594.5 -> 594.6, 경사 0.5도), 뜬 둘레 살 조각을 지움"""
    k=pz([(588.,-4.),(588.,-11.),(593.2,-14.),(594.45,-15.75),(594.6,-4.)],Z0-29.5,Z0+29.5).cut(shut12())
    g=g.fuse(k).clean()
    for m in pm(lambda: box(599.,602.66,.02,5.3,Z0+75.2,Z0+82.4)): g=g.cut(m)
    return g
def rwall():
    """원통 뒤 창 (높이 60~84) 을 가리는 높은 벽: 위아래 57~84 에만 (24인치와 한 부품, 생산기술 25절).
    바깥 면 빼기 0.5도, 끝 안쪽 R1.0·바깥쪽 R0.6 (인증 301절), 양 끝 옆면 1도와 R1.0"""
    w=pz([(614.1,-27.5),(615.8,-27.5),(616.,-4.),(613.9,-4.)],Z0+57,Z0+84)
    k=math.tan(math.radians(1)); w=w.intersect(cq.Workplane("YZ",origin=(610,0,Z0)).polyline([(-4,57),(-4,84),(-27.5,84-23.5*k),(-27.5,57+23.5*k)]).close().extrude(10).val())
    w=max(w.Solids(),key=lambda q:q.Volume())
    w=w.fillet(1.,[e for e in w.Edges() if abs(e.Center().y+27.5)<.01 and e.Length()<3])      # 양 끝
    for x,q in((614.1,1.),(615.8,.6)): w=w.fillet(q,[e for e in w.Edges() if abs(e.Center().x-x)<.01 and abs(e.Center().y+27.5)<.01 and e.Length()>15])
    return w.fuse(w.mirror("XY",V(0,0,Z0)))
def guard(g):
    """24인치 막이를 바탕으로: 높은 벽을 ±84 까지, 팔 자리·나사 자리 옮김"""
    g=g.fuse(box(585.5,597,-6.4,0,Z0-33,Z0+33))
    for s in(-1,1): g=g.fuse(yc(11.,-6.4,0,595.5,Z0+s*76)).fuse(box(581.5,592,-6.4,4.7,Z0+s*88-7,Z0+s*88+7))
    t=box(594,615.5,Y0,-6.,Z0-84,Z0+84); g=g.fuse(t).cut(zc(30.8,Z0-110,Z0+110)).clean()
    for x,z in SCR[:2]: g=g.cut(yc(9.6,-30,1,x,z))
    # 가운데 (±29.5): 옛 고정 팔이 막던 핀 뒤의 빈 자리를 같은 꼴로 막음 (문을 열었을 때 손가락)
    mid=L(S24+"hinge_fixed.step").translate(V(72.5,0,0)).intersect(box(580,610,-19.,.02,Z0-29.5,Z0+29.5)).cut(zc(12.8,0,999)); g=g.fuse(mid)
    g=g.fuse(fillgap()).fuse(rwall())   # 안쪽 홈 메움, 원통 뒤 창을 가리는 높은 벽 (디자인)
    g=g.cut(shut12())
    for x,z in SCR[2:]: g=g.cut(yc(9.8,-30,-3.2,x,z)).cut(yc(8.05,-5,6,x,z))
    for m in pm(lambda: pz([(580,.5),(580,-25),(597.5,-25),(597.5,-10),(597,-6.8),(603,.5)],Z0+AR[0]-.5,Z0+AR[1]+.5)): g=g.cut(m)
    b=box(584.9,614.5,0,5.1,Z0-96.1,Z0+96.1).fuse(box(582.9,590,0,5.1,Z0-96.1,Z0-82.9),box(582.9,590,0,5.1,Z0+82.9,Z0+96.1)).intersect(yc(484.2,-1,6,372.5,Z0))
    for m in pm(lambda: box(578,583.9,4.,5.,Z0+81.6,Z0+85.4)): g=g.cut(m)   # 뒤 보강판의 걸이 끝
    g=underfill(g.cut(b).cut(wall(372.5)))
    for m in pm(lambda: box(602.5,603.1,-.1,.55,Z0+74.9,Z0+77.)): g=g.fuse(m.cut(b).cut(wall(372.5)))   # 0.24 틈 메움 (생산기술 26절)
    for x,z in SCR[:2]: g=g.cut(yc(10.,-30,1,x,z))   # 나사 구멍을 반지름 5.0 으로 곧게
    return one(g)
def wall(cx): return yc(620,0,5.9,343.,Z0).cut(cavity(cx,-9,-.12))    # 오목 벽과 R 바깥 (막이·덮개를 여기서 따냄)
def tap(t):
    """뒤 보강판: 옛 바깥 나사·자리잡이 구멍을 메우고 새 자리에"""
    th=[(5.8,10.)]
    b=t.BoundingBox(); 
    for s in(-1,1):
        for x,dz,D in((595.5,76,6.),(589.5,82,6.)):
            for a,e in((5.82,10.),(15.8,16.6)):
                k=yc(D+2,a,e,x,Z0+s*dz); r=yc(D+6,a,e,x,Z0+s*dz).cut(yc(D+2,a-1,e+1,x,Z0+s*dz)).intersect(t)   # 둘레 살의 두께만큼만
                if r.Volume()>1: q=r.BoundingBox(); t=t.fuse(yc(D+2,q.ymin,q.ymax,x,Z0+s*dz))
    t=t.fuse(box(566.5,625,5.8,7.,Z0-114,Z0-60),box(566.5,625,5.8,7.,Z0+60,Z0+114)).cut(box(560,584.5,5,7.05,454,474))   # 앞 벽 넓힘 (생산기술 11절)
    t=t.fuse(t.intersect(box(560,668.9,5.9,6.3,Z0-116,Z0+116)).translate(V(0,-.1,0)))   # 앞 벽을 한 평면 y5.8 로 (생산기술 20절)
    for x,z in SCR[2:]: t=t.cut(yc(4.2,0,12,x,z)).cut(yc(5.5,13,20,x,z))
    for x,z in LOC: t=t.cut(yc(5.,0,10,x,z))
    for x,z in SCR[:2]: t=t.cut(yc(4.2,5,7.1,x,z))
    t=t.cut(yc(2.5,5,13.6,*TAP3))
    return one(t)
R2=277.1   # 앞판 오목의 바깥 가장자리: 문 가운데 (343) 에서 y0 면 반지름 278 (디자인 손끼임 25 mm, 2027-01-02)
def lobe(y0,g,ge=None):
    """넓힌 오목의 몸: 반지름 278, 높이 ±160 (y0 에서), 벽 10도, 바닥 R2.5, 위아래 끝 모서리는 바닥에서 R3 (디자인 2027-01-02 02:4x: 24·27 공통).
    g = 바깥으로 키움, ge = 위아래 끝만 따로"""
    a=math.radians(10); ge=g if ge is None else ge; yf=5.+g; k=math.tan(a)
    R=R2+(5.-y0)*k+g/math.cos(a); h=160.-y0*k+ge/math.cos(a); rc=3.+max(g,-1.)+(yf-y0)*k
    w=cq.Workplane("XZ",origin=(343.,y0,Z0)).circle(R).extrude(-.01).intersect(cq.Workplane("XZ",origin=(343.,y0,Z0)).rect(900,2*h).extrude(-.01)).edges("|Y").fillet(rc).faces("<Y").wires().val()
    f=cq.Face.makeFromWires(w); s=cq.Solid.extrudeLinear(f,V(0,yf-y0,0),10)
    return s.fillet(2.5+g,[e for e in s.Edges() if abs(e.BoundingBox().ymin-yf)<.01 and abs(e.BoundingBox().ymax-yf)<.01]) if 2.5+g>.2 else s
def cavity(cx,y0,g,ge=None): return lobe(y0,g,ge)   # 옛 오목 (dish, 반지름 242.7) 은 이 안에 들어 있고, 구멍 옆에서 ±170 까지 솟던 뿔은 없앰
def dish(cx,y0,g,R=242.7):
    """오목 자리의 회전 몸 (벽 10도, 바닥 모서리 안 R2.5). g = 바깥쪽으로 키움 (판 두께 0.8 몫)"""
    a=math.radians(10); r=2.5+g; yf=5.+g; c=(R+g/math.cos(a)+(0)*0,)   # 벽 선: 반지름 = R + (5-y) tan10
    w=lambda y:R+(5.-y)*math.tan(a)+g/math.cos(a)
    # 바닥 (y=yf) 과 벽 사이 R r 을 점으로
    cy=yf-r; cr=w(cy)-r/math.cos(a); th=[math.radians(q) for q in range(90,9,-10)]
    pts=[(0,y0),(w(y0),y0)]+[(cr+r*math.cos(q),cy+r*math.sin(q)) for q in reversed(th)]+[(0,yf)]
    return cq.Workplane("XY").polyline(pts).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(cx,0,Z0))
RM=.95   # 오목의 안쪽 끝 벽: 깊이 1 에 가로 0.95 (문 구멍 둘레를 따라 약 17 mm 의 비탈, 생산기술 29절)
def inner(side,g=0.,y0=-9.):
    """오목 자리 쪽의 반 공간. side 1 오른쪽 (x546.5 부터), -1 왼쪽 (x139.5 까지). 벽이 RM 비탈. g = 벽에 수직으로 바깥으로 키움"""
    k=g*math.sqrt(1+RM*RM); X=lambda u:546.5+u if side>0 else 139.5-u; far=X(150. if side>0 else 140.)
    return pz(([(X(-k),y0)] if y0<0 else [])+[(X(-k),0.),(X(-k+RM*9.),9.),(far,9.),(far,y0)],0,1060)
def rimlip(side):
    """문 구멍 턱: 오목 안에서도 뒤로 3 mm, 비탈에서는 길이가 5 -> 3 으로 이어짐"""
    X=lambda u:546.5+u if side>0 else 139.5-u; far=X(20.)
    return yc(2*214.55,-1,20,343,Z0).cut(yc(2*213.75,-2,21,343,Z0)).intersect(pz([(X(0),0.),(X(RM*5),5.),(far,5.),(far,8.),(X(RM*5),8.),(X(0),5.)],Z0-90,Z0+90))
def recess(pan):
    """앞판의 경첩 자리 오목 바닥 (24인치에는 있고 27인치 CAD 에 빠져 있던 것). 양쪽 모두: 오른쪽은 경첩, 왼쪽은 마개와 걸쇠 받이"""
    p24=L(S24+"front_panel.step")
    for cx,dx,x0,x1 in((372.5,72.5,546.5,700),(313.5,13.5,0,139.5)):
        sd=1 if cx>343 else -1; opf=yc(2*213.75,-9,20,343,Z0)
        old=yc(2*214.56,-1,7,343,Z0).intersect(box(546.5,600,-1,7,0,999) if sd>0 else box(90,139.5,-1,7,0,999))
        cav=cavity(cx,-9,0.).intersect(inner(sd)).cut(opf)
        out=cavity(cx,0.,.8).intersect(inner(sd,.8,0.)).cut(opf)
        pan=pan.cut(old).fuse(out,rimlip(sd)).cut(cav)
    M=lambda x,z:(686-x,1060-z)      # 문 방향을 바꾸면 모두 문 가운데 (343,530) 둘레로 180도 돌아감 -> 구멍을 양쪽에 같게
    for f in(lambda x,z:(x,z),M):
        for x,z in SCR: pan=pan.cut(yc(5.5,4,7,*f(x,z)))
        pan=pan.cut(yc(3.6,4,7,*f(*TAP3)))
        pan=pan.cut(yc(4.2,4,7,*f(*LOC[0]))); u,w=f(*LOC[1]); pan=pan.cut(box(u-2.1,u+2.1,4,7,w-4,w+4))
        for z in(443.,617.): u,w=f(581.5,z); pan=pan.cut(box(u-2.75,u+2.75,4,7,w-5.5,w+5.5))      # 마개 덮개 클립과 상자 걸이 홈
        for z in(485.,575.): u,w=f(600.5,z); pan=pan.cut(box(u-2.75,u+2.75,4,7,w-3.,w+3.))   # 클립 자리 네모 5.5 x 6.0 (경첩 쪽에서는 M5 가 지나감)
        u,w=f(575.,464.); pan=pan.cut(yc(16.3,4,7,u,w)); u,w=f(582.5,530.); pan=pan.cut(box(u-4.1,u+4.1,4,7,522.,538.))
    pan=pan.cut(box(103.9,119.9,4,7,587.5,604.5)).cut(box(98.5,109.5,4,7,523.,537.))
    return one(pan)
def cover(c):
    """왼쪽 마개 덮개: 경첩과 같은 거울 자리 (24인치에서 +13.5, 앞 +14.4) 로, 새 바깥 나사 머리 자리"""
    c=c.translate(V(-.9,0,0)); src=c; c=c.cut(yc(16.4,1.2,20,111.9,596.))
    for z in(442.,618.): c=c.cut(yc(10.6,1.6,6,95.5,z))
    for a,b in((446.2,448.4),(611.6,613.8)): c=c.cut(box(102.3,106.7,4.05,5.05,a,b))   # 오른쪽에 달면 지나는 보강판 걸이
    # 옆면을 앞판 벽처럼 10도로 기울이고 틈 0.5 (디자인 02:4x). 넓어진 오목 자리를 채우는 둘레 (윗면 2.2, 바깥 벽 1.5)
    T=cavity(313.5,-9,-.5,-.6); c=c.cut(yc(620,-1,4.4,343.,Z0).cut(T)); op=lambda D:yc(D,-9,20,343,Z0)
    lim=box(0,138.6,.1,4.85,0,999).cut(op(432.)); old=lambda D,x:yc(D,-20,20,313.5,Z0).intersect(box(0,x,-20,20,Z0-163,Z0+163))
    e=T.intersect(lim).cut(old(2*240.,135.))
    e=e.cut(yc(2*(R2-2.9),2.3,9,343.,Z0).intersect(box(0,137.1,2.3,9,Z0-156.5,Z0+156.5)).cut(op(435.)).cut(old(2*241.,134.9)))
    c=c.fuse(e).cut(box(100,160,-20,20,0,999).cut(inner(-1,-.5,-20.)))      # 문 구멍 쪽 옆면도 비탈 (틈 0.5)
    w=T.intersect(lim).intersect(inner(-1,-.5)).cut(inner(-1,-2.)).cut(box(0,160,-20,.5,0,999)).cut(box(0,123.,-9,9,0,999)); c=c.fuse(w)   # 비탈 벽 1.5
    for a,b in((446.2,448.4),(611.6,613.8)): c=c.cut(box(102.3,106.7,4.05,5.05,a,b))
    return runoff(one(c.cut(wall(313.5))),src)
def seats():
    """덮개 뒤 폼 띠 둘 (2027-01-02 08:3x, 인증 318절·디자인): 걸쇠 구멍, 문 홀 구멍 둘레"""
    return (box(94,114,2.5,5.2,516.5,543.5).cut(box(97.3,109.7,2,6,519.7,540.3)),box(97,125,2.5,5.2,582,610).cut(yc(20.6,1,7,111.,596.)))
def foam(): return cq.Compound.makeCompound([s.intersect(box(0,200,2.5,5.,0,999)) for s in seats()])
DRAIN=(87.,505.25)   # 걸쇠 집 물 구멍: 꼭지 안 Ø4.5 의 아래 끝이 바닥 (z503.0) 과 같음, 앞판 Ø7
CCL=[(85.5,485.),(85.5,575.),(104.5,443.),(104.5,617.)]   # 덮개 붙드는 자리 (앞판 구멍 Ø5.5 둘, 홈 5.4 x 11 둘)
def cclips():
    """덮개 클립 넷 (생산기술 08:54 꼴): STS301 강한 급 0.2, 폭 5.0, 날개·등·날개 한 장 접음, 등의 창 1.2 x 3.8 을 덮개 살 끝이 지나가 열로 눌린 머리가 잡음. 빠지는 비탈 60도, 끝은 안으로 맒. 앞판과 절연 (이빨 없음)"""
    o=[]
    for x,z in CCL:
        wing=[(.6,12.),(.6,12.2),(.9,12.2),(3.45,6.27),(2.62,5.79),(2.52,5.96),(3.17,6.34),(.78,12.)]
        P_=lambda q:cq.Workplane("XY",origin=(x,0,z-2.5)).polyline(q).close().extrude(5.).val()
        o.append(box(x-.7,x+.7,12.,12.2,z-2.5,z+2.5).fuse(P_(wing),P_([(-a,b) for a,b in wing])).cut(box(x-.6,x+.6,11.,13.,z-1.9,z+1.9)).clean())
    return cq.Compound.makeCompound([s for q in o for s in q.Solids()])
def runoff(c,src):
    """못 되살림 (위의 wall 자르기가 y4.9 뒤를 모두 지워 못이 빠져 있었음), 폼 자리, 숨은 물끊기 홈, 살에 물 길"""
    c=c.cut(*seats()).fuse(*[s.translate(V(0,-.3,0)).intersect(box(0,200,2.1,2.5,0,999)) for s in seats()])   # 폼이 앉는 면 y2.5 (틈 2.5, 생산기술)
    ch=box(92,98,3.2,5.2,360,503).fuse(box(92,98,3.2,5.2,557,700),box(97,110,3.2,5.2,503,509.5),box(97,110,3.2,5.2,550.5,557))
    for x,z,D in((95.5,442,15),(95.5,618,15)): ch=ch.cut(yc(D,0,9,x,z))
    c=c.cut(ch.cut(box(101.9,107.2,0,9,436,450)).cut(box(101.9,107.2,0,9,610,624)))
    c=c.fuse(box(97.3,109.7,2.,4.88,519.7,540.3).cut(box(99.5,107.5,0,9,522,538))).cut(box(98.5,108.5,2.6,6,521.,539.))   # 구멍 뒤쪽 1.0 넓은 턱: 윗면을 타고 오는 물을 끊음 (홈으로 파면 금형에서 안 빠져 턱으로 바꿈), 둘레 벽 1.2
    # 붙들기: 옛 못 (걸림 0.25) 과 갈고리는 지우고 살 1.2 x 3.4 넷 + 강철 클립 (슬라이드 없이 곧게 빠짐)
    for x,z in CCL:
        c=c.cut(box(x-3.3,x+3.3,2.3,9,z-(6.1 if x>100 else 3.2),z+(6.1 if x>100 else 3.2))).fuse(box(x-3.5,x+3.5,1.3,2.3,z-3,z+3))
        c=c.fuse(box(x-.6,x+.6,2.,11.95,z-2.6,z+2.6),box(x-.5,x+.5,11.9,12.5,z-1.8,z+1.8),box(x-1.15,x+1.15,12.25,13.05,z-2.3,z+2.3),box(x-2.4,x+2.4,2.,4.8,z-.5,z+.5),cq.Workplane("XY",origin=(x,0,z-2.6)).polyline([(-1.,2.25),(1.,2.25),(.6,2.7),(-.6,2.7)]).close().extrude(5.2).val())   # 살 1.2 x 5.2, 끝 1.0 x 3.6 은 클립을 끼운 뒤 공급사가 열로 눌러 머리 2.3 x 4.6 (금형에서는 곧은 끝, 눌릴 몫 2.6 길게). 뿌리 비탈 0.4
        c=c.cut(box(124.5,129.,3.4,5.2,z-4,z+4) if x<100 else box(132.,139.5,2.8,5.2,z-4,z+4))   # 공구 홈 폭 8 깊이 1.5: 문이 가리는 안쪽 (문 구멍 쪽) 가장자리 뒤 (서비스)
    c=c.cut(foam().translate(V(0,.01,0)))
    return one(c)
def clip(t):
    """왼쪽 혀 조각: M5 너트 둘을 새 바깥 나사 자리로 (90.5,454·606) -> (95.5,442·618)"""
    for s in(-1,1):
        z=Z0+s*76; nut=t.intersect(yc(15,5.,12,90.5,z)).cut(box(0,200,5.,7.1,0,999)) if False else t.intersect(yc(15,5.,12,90.5,z))
        t=t.cut(yc(15,7.12,12,90.5,z)).fuse(yc(7,5.9,7.1,90.5,z)).fuse(box(60,103.5,5.9,7.1,min(Z0+s*70,Z0+s*114),max(Z0+s*70,Z0+s*114)).cut(yc(5,0,20,95.5,Z0+s*88)),box(100,115.5,5.9,7.1,min(Z0+s*77,Z0+s*114),max(Z0+s*77,Z0+s*114))).fuse(nut.translate(V(5,0,s*12)))
        t=t.cut(yc(4.2,0,20,95.5,Z0+s*88))
    for z in(443.,617.): t=t.cut(box(100.8,108.2,5,8,z-6.2,z+6.2))   # 마개 덮개의 갈고리
    return one(t)
