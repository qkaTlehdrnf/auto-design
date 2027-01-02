"""문 강판 보강 (QA 문 걸기 해석, 인증 283절, 디자인 조건). 고리와 유리 사이의 빈 홈 (r 224~248, y-27.6~-10) 에 넣는 ㄷ 꼴 강판 테.
경첩판 (3.0) 을 ±57.8도까지 늘려 테와 겹쳐 점용접 여덟 -> 한 부품. 겉에서 안 보임. python3 door_frame.py -> door540/frame/*.step"""
import cadquery as cq,math,os,sys
V=cq.Vector; H=os.path.dirname(os.path.abspath(__file__)); CX,CZ=343.,530.
L=lambda p:cq.importers.importStep(p).val()
def rev(pts,a0,a1): return cq.Workplane("XY").polyline(pts).close().revolve(a1-a0,(0,0,0),(0,1,0)).val().rotate(V(0,0,0),V(0,1,0),-a1).translate(V(CX,0,CZ))
def pol(r,a): a=math.radians(a); return CX+r*math.cos(a),CZ+r*math.sin(a)
def yc(d,y0,y1,x,z): return cq.Solid.makeCylinder(d/2,y1-y0,V(x,y0,z),V(0,1,0))
A1=30.3   # 안쪽 턱과 좁은 바닥 (r 225~230.5) 은 ±28.5도까지: 경첩판이 밋밋한 자리를 앞뒤로 받침
T=1.6; R0,R1=225.,248.; YF,YB=-25.,-23.4; A0=48.5
BOWL=[pol(235.5,a) for a in(60,105,150,-150,-105,-60)]; LATCH=[(101.5,521.),(101.5,539.)]; GLASS=[(567.2,458.),(567.2,602.)]   # 세탁기 부탁 2027-01-02 04:12 (앞 571.5, 473·587)
# 레이저 겹침 용접 (생산기술 door_frame_0101: 점용접은 전극이 안 들어감): (반지름, 각 처음, 끝), 비드 폭 1.2
WELD=[(229.,31.,46.5),(232.,50.,57.),(241.,50.,57.)]
def frame():
    f=rev([(R0,YF),(R1,YF),(R1,-19.),(R1-T,-19.),(R1-T,YB),(R0+T,YB),(R0+T,-12.5),(R0,-12.5)],A0,360-A0)
    e=[(R0,YF),(R0+5.5,YF),(R0+5.5,YB),(R0+T,YB),(R0+T,-12.5),(R0,-12.5)]
    f=f.fuse(rev(e,A1,A0+.5),rev(e,-A0-.5,-A1))
    for x,z in BOWL+LATCH: f=f.fuse(yc(6.,-27.4,-24.9,x,z)).cut(yc(3.3,-30,-20,x,z))   # M4 버링 탭, 앞쪽으로 2.4
    return max(f.clean().Solids(),key=lambda q:q.Volume())
def lid():
    """세탁기에만 (안): ㄷ 을 뒤에서 막는 1.0 강판, 비틀림에 강한 상자꼴. 나사 기둥 자리 Ø9.5"""
    k=rev([(R0,-12.5),(R1,-19.),(R1,-18.),(R0,-11.5)],A0+1,360-A0-1)
    for x,z in BOWL+LATCH: k=k.cut(yc(9.5,-30,0,x,z))
    return max(k.Solids(),key=lambda q:q.Volume())
def corners(h):
    e=[]
    for q in h.Edges():
        b=q.BoundingBox()
        if q.geomType()=="LINE" and abs(b.ylen-3)<.02 and b.xlen<.01 and b.zlen<.01 and abs(b.ymin+28)<.02:
            m=q.Center(); n=sum(1 for k in range(24) if h.isInside(V(m.x+.4*math.cos(k*math.pi/12),-26.5,m.z+.4*math.sin(k*math.pi/12))))
            if n>=14: e.append((round(m.x,1),round(m.z,1),q))   # 들어간 모서리 (살이 반 넘게 둘러쌈)
    global RE; RE=[(x,z) for x,z,_ in e]
    for x,z in RE:   # 하나씩 (안 되면 작은 R)
        for q in h.Edges():
            b=q.BoundingBox()
            if q.geomType()=="LINE" and abs(b.ylen-3)<.02 and b.xlen<.01 and b.zlen<.01 and abs(b.xmin-x)<.1 and abs(b.zmin-z)<.1:
                for R in(3.,2.,1.):
                    try: k=h.fillet(R,[q]); assert k.isValid(); h=k; print("모서리 R",R,x,z); break
                    except Exception: pass
                break
    return h
def plate(h):
    for s in(-1,1):
        a,b=(28.,57.8) if s>0 else (-57.8,-28.)
        h=h.fuse(rev([(R0,-28.),(R1,-28.),(R1,-25.),(R0,-25.)],a,b))
    # 배럴 쪽 안쪽 모서리 R3 (CORNER 는 세로 모서리 찾기)
    h=corners(h)
    for x,z in GLASS: h=h.cut(yc(3.3,-30,-20,x,z))   # 27인치 세탁기 유리 기둥 M4
    return h

def pad(pl):
    """경첩판 앞면의 검은 EPDM 띠 1.0 (70도, 한쪽 접착): 유리를 세게 눌러도 강판에 안 닿게 (디자인 9절). 유리와 0.4"""
    k=pl.translate(V(0,-1.,0)).intersect(rev([(227.5,-29.),(240.5,-29.),(240.5,-28.),(227.5,-28.)],-57.3,57.3))
    return max(k.Solids(),key=lambda q:q.Volume()) if len(k.Solids())>1 else k
MAG=(111.9,596.)
def gap(s,g=.35,gy=.25): return [s.translate(V(a*g,b*gy,c*g)) for a in(-1,0,1) for b in(-1,1) for c in(-1,0,1)]
def ring(r,hook):
    """디자인 둘째 판 고리에: 테·판 자리 비우기, 사발 기둥을 테까지 늘려 M4 통과 구멍, 걸쇠 기둥을 x97.4 -> 101.5, 세탁기 유리 기둥 구멍"""
    for x,z in((97.4,521.),(97.4,539.)): r=r.cut(yc(8.4,-25.2,-12.,x,z))
    for k in gap(frame())+gap(plate(L(H+"/base24/hinge_door_base.step"))): r=r.cut(k)
    # 생산기술 door_frame_0101: 테·경첩판이 앞에서 들어가고 금형에서 빠지게, 그 앞쪽을 y-31 까지 곧게 비움
    r=r.cut(rev([(224.65,-31.),(249.,-31.),(249.,-24.9),(224.65,-24.9)],A0-.3,360-A0+.3))
    for s in((A1-.3,A0),(-A0,-A1+.3)): r=r.cut(rev([(224.65,-31.),(230.85,-31.),(230.85,-24.9),(224.65,-24.9)],*s))
    pl=plate(L(H+"/base24/hinge_door_base.step"))
    import hinge10 as hg
    pl=hg.eyes(pl); r=r.cut(pl)
    for dy in(-1.,-2.5,-4.): r=r.cut(pl.translate(V(0,dy,0)))
    r=hg.door_gap(r,True)
    bw=L(H+"/parts/door_bowl.step").intersect(cq.Workplane("XY").box(40,40,200,centered=(False,True,True)).translate((538,-15,530)).val())
    for dy in(.5,1.,1.5,2.,2.5,3.,3.5): r=r.cut(bw.translate(V(0,dy,0)))   # 사발이 뒤에서 곧게 들어가는 길
    for a in(26,45,75,105,135,165):   # 테 나사 기둥의 0.9 틈 메움 (테 기둥 Ø6.5 둘레 0.2 는 비움)
        for s in(1,-1):
            x,z=pol(259,s*a); b=rev([(261.6,-26.),(263.5,-26.9),(263.5,-24.6),(261.6,-24.6)],min(s*a-1.,s*a+1.),max(s*a-1.,s*a+1.))
            r=r.fuse(b.cut(yc(6.9,-27.,-24.,x,z)))
    for k in hook.Solids(): r=r.cut(k)
    for x,z in BOWL: r=r.fuse(yc(9.,YB,-10.5,x,z)).cut(yc(6.7,-30,0,x,z))   # 강 통 (바깥 6.5) 자리, 세탁기와 공통
    for x,z in LATCH: r=r.fuse(yc(7.6,YB,-16.2,x,z)).cut(yc(4.4,-30,-10,x,z)).cut(yc(10.,-12.8,5,x,z))
    for x,z in GLASS: r=r.cut(yc(7.5,-25.5,-20,x,z))
    # 문 자석 집: 늘이면서 (115,604) 로 밀려난 옛 집을 지우고 자석 (111.9,596) 에 24인치 꼴로 (생산기술 door_frame_0101 8절)
    r=r.cut(cq.Workplane("XY").box(22,7.,24,centered=(True,False,True)).translate((115.5,-8.,603.5)).val())
    r=r.fuse(yc(14.,-8.3,-2.,*MAG)).cut(yc(10.2,-7.6,0,*MAG))
    return r.clean()
def hook(h):
    for x,z in LATCH:
        o=97.4; h=h.cut(yc(13.,-19.1,-16.2,o,z)).fuse(yc(9.1,-16.2,-10.2,o,z))
        h=h.fuse(yc(11.5,-19.,-10.2,x,z)).cut(yc(9.,-12.8,5,x,z)).cut(yc(4.4,-20,0,x,z)).cut(yc(7.9,-19.5,-16.2,x,z))
    return max(h.Solids(),key=lambda q:q.Volume())
def bowl(b):
    for x,z in BOWL: b=b.cut(yc(4.4,-12,0,x,z))
    return b
