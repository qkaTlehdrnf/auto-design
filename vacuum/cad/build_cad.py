"""VS1 무선 스틱 청소기 CAD (cadquery). python3 build_cad.py [out폴더]
좌표: 사이클론 축 = Z (X=Y=0), +X = 봉 방향(앞), 손잡이·배터리 = -X, mm. 봉 축 z=25.
부품 사전 P[name]=dict(s=형상, mat=재질, grp=묶음, vis=색). 나사 표 SCREWS."""
import cadquery as cq, math, json, os, sys
V=cq.Vector
RHO=dict(ABS=1.05,PCABS=1.15,PC=1.20,PP=0.91,PAGF=1.36,SUS=7.9,AL=2.70,TPE=1.1,FELT=0.18,HEPA=0.16,CELL=2.80,FR4=2.2,MOTOR=4.3,CU=6.0,BRUSH=0.35,STEEL=7.85,PEEK=1.44,POM=1.41,AERO=0.22,MICA=2.4)
P={}; SCREWS=[]
def add(n,s,mat,grp,vis,mass=None):
    s=s.val() if isinstance(s,cq.Workplane) and s.size()==1 else (s.combine().val() if isinstance(s,cq.Workplane) else s)
    P[n]=dict(s=s,mat=mat,grp=grp,vis=vis,mass=mass)
def cyl(r,z0,z1,x=0,y=0): return cq.Workplane('XY',origin=(x,y,z0)).circle(r).extrude(z1-z0)
def ring(ro,ri,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).circle(ro).circle(ri).extrude(z1-z0)
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cylx(r,x0,x1,y=0,z=0): return cq.Workplane('YZ',origin=(x0,y,z)).circle(r).extrude(x1-x0)
def cyly(r,y0,y1,x=0,z=0): return cq.Workplane('XZ',origin=(x,y0,z)).circle(r).extrude(-(y1-y0))
def pz(pts,y0,y1): return cq.Workplane('XZ',origin=(0,y1,0)).polyline(pts).close().extrude(y1-y0)      # XZ 꼴을 y0~y1
def rev(pts): return cq.Workplane('XZ').polyline(pts).close().revolve(360,(0,0,0),(0,1,0))
SL,ZT=.0733,180.03      # 윗면 기울기 (앞이 높음), x=0 높이
def under(d=0): return cq.Workplane('XZ',origin=(0,100,0)).polyline([(-300,-200),(100,-200),(100,ZT+SL*100-d),(-300,ZT-SL*300-d)]).close().extrude(200)
# ---------- 공통 치수 ----------
RO,RI=55.0,53.0; ZW=25.0                       # 몸통 바깥/안 반지름, 봉 축 높이
NC,RC,TILT=12,39.0,25.0                          # 작은 사이클론 수, 윗 중심 반지름, 기울기
CT=92.0                                         # 콘 윗면 z
RB,HB,HCN,RTIP=8.0,15.0,36.0,3.0              # 10판: 손실 반으로 (9개 r9, 구멍 5x10, 나가는 관 r4.5 -> 12개 r8, 4x13.5, r4.8)
SW,SH,RVF=4.0,13.5,4.8                           # 접선 구멍 폭, 높이, 나가는 관 안 반지름
NX=95.0                                          # 봉 소켓 시작 x
W_IN,H_IN=16.0,42.0                              # 접선 흡입구 폭, 높이 (11판: 18 -> 16, 안으로 3: 목 옆면에 덕트가 비치지 않게)
RT=RI-3-W_IN/2                                     # 접선 반지름
PHI=math.degrees(math.asin(RT/NX))               # 덕트 꺾임 각
def duct(off=0.0):
    """앞 소켓(원) -> 접선 직사각. off = 바깥으로 키움"""
    d=V(-math.cos(math.radians(PHI)),math.sin(math.radians(PHI)),0); n=V(-d.y,d.x,0)
    L=math.sqrt(NX**2-RT**2); tp=V(NX,0,ZW)+d*L
    p0=cq.Plane(origin=(NX+0.01,0,ZW),xDir=(0,1,0),normal=(-1,0,0))
    p1=cq.Plane(origin=(V(NX,0,ZW)+d*40).toTuple(),xDir=(-d.y,d.x,0),normal=d.toTuple())
    c=cq.Workplane(p0).circle(15.0+off).wires().val()
    sk=cq.Sketch().rect(W_IN+2*off,H_IN+2*off).vertices().fillet(6.0+off)
    face=cq.Workplane(p1).placeSketch(sk).extrude(L-40+(0 if off==0 else -14))
    w1=cq.Sketch().rect(W_IN+2*off,H_IN+2*off).vertices().fillet(6.0+off)._faces.Faces()[0].outerWire().moved(p1.location)
    loft=cq.Solid.makeLoft([c,w1],False)
    return cq.Workplane(obj=loft).union(face)
def cone_tf(s,i):
    """콘 지역좌표(윗면 중심 원점, 아래로 -z) -> 전역"""
    return s.rotate((0,0,0),(0,1,0),TILT).translate((RC,0,CT)).rotate((0,0,0),(0,0,1),360/NC*i+25)
def cone_body(r,rt,ext=0,top=0):
    return rev([(0,top),(r,top),(r,0),(r-.125,-HB),(rt,-HB-HCN-ext),(0,-HB-HCN-ext)])   # 원통부 빼기 각 0.5도 (안지름 16 -> 15.75)
def cone_in(off=0.,top=0):   # 접선 구멍 5x10, 바깥쪽(+x)에서 들어옴
    return box(0,16,RB-SW-off,RB+off,-SH-.5-off,-0.5+off+top)
# ---------- 공기 부품 ----------
RB1=47.6
AS1=(0,50,100,150,170,190,210,260,310)     # 12판 (서비스): 앞의 둘을 목 옆면 밖으로 -> 목을 둔 채 드라이버가 들어감
def air():
    # 흡입 머리: z0..50, 접선 덕트, 위 데크
    h=ring(RO,RI,0,50).union(ring(RI+0.5,34.6,47.5,50))
    sock=cylx(20.0,NX-2,NX+34,0,ZW)
    h=h.union(duct(1.6)).union(sock).cut(cyl(RI,0.0,47.5))
    CO=2.0; h=h.union(ring(RO+CO,RI+.5,33,47.2).intersect(box(30,70,-32,32,0,60)))     # 12판: 공기 길 입구 둘레를 밖에서 두껍게 (목 속이라 안 보임)
    # 15판: 덕트 안쪽 옆벽과 원통이 만나는 55도 모서리를 R8 로 채움 (목 속이라 안 보임; 잘게 나눈 메시에서 76 MPa 가 나온 자리)
    sP,cP=RT/NX,math.sqrt(1-(RT/NX)**2); q_=RT-W_IN/2-1.6; r_o=RO+CO; s_=math.sqrt(r_o**2-q_**2); c0=(q_*sP+s_*cP,q_*cP-s_*sP); u1=(cP,-sP); a_=math.atan2(c0[1],c0[0]); u2=(math.sin(a_),-math.cos(a_))
    tl=8/math.tan(math.acos(u1[0]*u2[0]+u1[1]*u2[1])/2); hb=math.hypot(8,tl); bs=(u1[0]+u2[0],u1[1]+u2[1]); nb=math.hypot(*bs); cc=(c0[0]+bs[0]/nb*hb,c0[1]+bs[1]/nb*hb)
    p1=(c0[0]+u1[0]*tl,c0[1]+u1[1]*tl); p2=(c0[0]+u2[0]*tl,c0[1]+u2[1]*tl)
    fl_=cq.Workplane('XY',origin=(0,0,8)).polyline([(c0[0]-4,c0[1]+2.5),(p1[0]-.3,p1[1]+.7),p1,cc,p2,(p2[0]-6,p2[1])]).close().extrude(39.2).cut(cyl(8,0,60,*cc)).cut(cyl(RI+.5,0,60))
    nn=lambda q,d:(q[0]+d*sP,q[1]+d*cP)
    fl_=fl_.union(cq.Workplane('XY',origin=(0,0,8)).polyline([nn(c0,-.2),nn(c0,3.2),nn(p1,3.2),nn(p1,0)]).close().extrude(35).cut(cyl(RI+.5,0,60)))      # 17판 (생산기술): 둥근 공기 길 벽과 채움 사이 칼날 틈을 z43 까지 메움
    h=h.union(fl_)
    pk_=cq.Workplane('XY',origin=(0,0,7.9)).polyline([(c0[0]-4,c0[1]+2.5),(p1[0]-.3,p1[1]+.7),p1,cc,p2,(p2[0]-6,p2[1])]).close().extrude(25.1).cut(cyl(10.2,0,60,*cc)).cut(cyl(RO,0,60)).cut(duct(1.6))      # 16판 (생산기술): 밑에서 속을 파 살 2.2 로
    pk_=[q for v_ in pk_.vals() for q in v_.Solids() if q.Volume()>20]; print('채움 속',[round(q.Volume()) for q in pk_])
    for q in pk_: h=h.cut(cq.Workplane(obj=q))
    h=h.cut(duct(0)).cut(cylx(17.25,NX+2,NX+40,0,ZW)).cut(cylx(15.0,NX-3,NX+3,0,ZW))
    h=h.cut(box(NX+10.7,NX+17.35,-4.2,4.2,ZW-25,ZW-15))               # 봉 걸쇠 홈 (아래)
    # 11판: 몸통과 잇는 나사 여섯을 옆에서 안으로 (배선 띠가 가림). 몸통 안쪽 기둥은 밑에서 넣는 콘 묶음을 막아서 없앰
    for a in AS1:
        r_=lambda q:q.rotate((0,0,0),(0,0,1),a)
        tb=box(50.2,54,-7,7,47.5,59).intersect(cyl(52.8,40,70)).union(cylx(3.6,44.0,52,0,54.6)).union(box(44.0,52,-3.6,3.6,47.5,54.6)).intersect(cyl(52.8,40,70))
        tb=tb.union(box(46.5,51,-6.9,-5.7,47.5,57)).union(box(46.5,51,5.7,6.9,47.5,57))
        tb=tb.cut(box(51.77,54,-5.2,5.2,47.5,70)).cut(cyl(80,40,70).cut(cyl(51.77,40,70)).intersect(box(40,80,-5.2,5.2,40,70)))
        h=h.union(r_(tb)).cut(r_(cylx(1.2,44.8,56,0,54.6)))
        c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a))
        SCREWS.append(dict(id=f'S1_{a}',type='PT3.0x8 넓은 낮은 머리 (지름 7.0, 높이 1.2)',at=[53.7*c_,53.7*s_,54.6],dir=[-c_,-s_,0],head='chassis',thread='head',L=8,grip=1.8,note='옆에서 안으로, 배선 띠를 씌우기 전. 구멍은 맞추기 전에 따로 뚫음 (머리 2.4, 몸통 3.2)'))
    h=h.cut(ring(54.5,53.3,49.25,51))
    # 먼지컵 걸이: 앞뒤 걸쇠 홈
    h=h.union(pz([(-58.2,4.0),(-58.2,7.0),(-54,6.6),(-54,2.0),(-56.5,2.0)],-8,8).cut(cyl(RI+.5,0,20)))          # 22판: 먼지통 걸이 턱 (윗면이 안쪽으로 6도 낮아 당길수록 깊이 걸림). 걸쇠가 덮음
    h=h.union(box(54,58.5,-8,8,-8,6).cut(cyl(RI+.5,-20,20)).cut(box(50,56.6,-9,9,-4.7,-.0)).cut(cyl(55.2,-20,-.0)))   # 앞 갈고리
    for a in (0,120,240): h=h.cut(box(30,37.2,-5,5,47,51).rotate((0,0,0),(0,0,1),a+75))                       # 망 통 돌려 거는 홈
    h=h.union(box(NX+4,NX+34,-5.5,5.5,ZW+17.3,ZW+26.6).cut(cylx(17.25,NX,NX+40,0,ZW)))
    h=h.cut(box(NX+3,NX+24,-4.2,4.2,ZW+22.5,ZW+25.4)).cut(box(NX+3,NX+33,-4.2,4.2,ZW+20.5,ZW+22.8)).cut(box(NX+30,NX+35,-3.6,3.6,ZW+20.8,ZW+22.5))
    add('head',h,'PCABS','본체','#eceae4')
    add('socket_contact',box(NX+20,NX+33,-4.2,4.2,ZW+20.5,ZW+22.8).union(box(97.5,NX+21,-4.1,-2.6,ZW+20.6,ZW+22.7)).union(box(97.5,NX+21,2.6,4.1,ZW+20.6,ZW+22.7)).union(box(NX+32.9,NX+33.9,-3.6,3.6,ZW+20.8,ZW+22.5)).cut(box(NX+27,NX+35,-2.9,-1.1,ZW+20.95,ZW+22.35)).cut(box(NX+27,NX+35,1.1,2.9,ZW+20.95,ZW+22.35)),'PAGF','전장','#111111')
    # 금속망 통 + 먼지 관 (한 묶음, 밑에서 돌려 뺌)
    fr=ring(38.4,31.6,44,47.5).union(ring(34.0,31.6,38,51.6)).union(ring(37,31.6,0,2))
    for a in (0,120,240): fr=fr.union(box(33,36.6,-4,4,50.0,51.6).intersect(ring(36.6,32.5,49,52)).rotate((0,0,0),(0,0,1),a+15))
    for k in range(6): fr=fr.union(cyl(1.3,1,40,32.7*math.cos(k*math.pi/3),32.7*math.sin(k*math.pi/3)))
    fl=rev([(22,45.4),(24.5,45.4),(24.5,43.9),(23.5,43),(23.5,30),(17.5,4),(15.5,-84),(14,-84),(16,4),(22,30)])
    floor=ring(33,16.5,0,1.6)                                 # 망 안쪽 바닥 (먼지 관과 이음)
    core=fr.union(fl).union(floor)
    core=core.cut(ring(33.3,33.05,2,38))
    add('tip_seal',ring(24.5,22,45.4,46.2),'TPE','먼지통','#222222')
    add('shroud_core',core,'PP','먼지통','#54585e')
    add('shroud_mesh',ring(33.3,33.05,2,38),'SUS','먼지통','#b8bcc2',mass=ring(33.3,33.05,2,38).val().Volume()*7.9e-3*.55)
    # 콘 묶음
    # 11판 (생산기술): 구멍을 축 따라 위로 튼 홈으로, 윗판 가운데를 엶 -> 기운 핀 하나로 빠짐
    pl=ring(RI-0.4,38.0,CT-1.6,CT)
    cp=pl; W=lambda n:cq.Workplane(obj=P[n]['s'])
    slot=lambda o,x1,zt_: box(0,x1,RB-SW+o,RB-o,-SH-.5,zt_)
    for i in range(NC): cp=cp.union(cone_tf(cone_body(RB+1.1,RTIP+1.0,top=8),i),clean=False).union(cone_tf(box(0,8.5,RB-SW-1.1,RB+1.1,-SH-1.6,10),i),clean=False)
    cp=cp.union(cyl(24.5,46.2,47.6),clean=False).union(rev([(18.3,47.5),(24.5,47.5),(24.5,60.9)]),clean=False).intersect(cyl(RI-0.4,43.5,CT),clean=False)
    for i in range(NC): cp=cp.cut(cone_tf(cone_body(RB,RTIP,ext=3,top=14),i).union(cone_tf(slot(0,16,14),i),clean=False),clean=False)   # clean 은 여기서 8 GB 를 먹음
    PN=None
    for a in AS1:
        q=box(51.5,56,-5.4,5.4,40,130).rotate((0,0,0),(0,0,1),a); PN=q if PN is None else PN.union(q)
    cp=cp.cut(PN,clean=False)
    add('cone_pack',cp,'ABS','본체','#54585e')
    # 마개 12개 (같은 부품): 나가는 관 + 홈 뚜껑 + 얇은 판. 위에서 축 방향으로 끼움
    T0,T1,T2=CT+.35,CT+1.1,CT+1.45                                          # 아래 TPE / 판 / 위 TPE
    out=lambda o:cone_tf(cone_body(9.6+o,9.6+o,top=12),0).union(cone_tf(box(0,14.2+o,RB-SW-1.6-o,RB+1.6+o,-12,14),0)).intersect(cyl(RI-1.3+o,CT-9,CT+9))
    cav=cone_tf(cone_body(RB,RTIP,ext=3,top=14),0)
    lid=cone_tf(slot(.1,15.9,14).intersect(box(0,20,0,20,-.5,20)).cut(cyl(RB,-40,40)),0).intersect(cone_tf(box(-5,8.4,-20,20,-20,20),0).union(cyl(60,CT-1.5,CT+9))).intersect(cyl(RI-1.3,CT-12,T0+.01))
    flg=out(0).intersect(cyl(60,T0,T1)); spig=cone_tf(cyl(RB-.1,-12,12),0).intersect(cyl(60,CT,T0+.01)); tube=cone_tf(cyl(RVF+.8,-SH-2,9),0).intersect(cyl(60,CT-25,T1))
    plug=flg.union(spig).union(lid).union(tube).cut(cone_tf(cyl(RVF,-SH-4,12),0))
    sb=out(0).intersect(cyl(60,CT,T0)).intersect(cone_tf(cyl(RB+.9,-12,14).union(box(0,16,RB-SW-.9,RB+.9,-12,14)),0)).cut(cav).cut(cone_tf(slot(0,16,14),0)); stp=cone_tf(cyl(RVF+1.8,-9,12).cut(cyl(RVF+1.0,-12,14)),0).intersect(cyl(60,T1,T2))
    rot=lambda q,i:q.rotate((0,0,0),(0,0,1),360/NC*i)
    lo=up=None; vp=cyl(RI-0.4,CT,CT+2.4).cut(cyl(29,CT-1,T2))
    for i in range(NC):
        add(f'vf_plug_{i}',rot(plug,i),'ABS','본체','#54585e'); q=rot(sb,i); lo=q if lo is None else lo.add(q); q=rot(stp,i); up=q if up is None else up.add(q)
        vp=vp.cut(rot(out(.2).intersect(cyl(60,CT-1,T2)),i)).cut(rot(cone_tf(cyl(RVF,-SH-4,14),0),i))
    gv=ring(33.4,32.4,CT+1.9,CT+2.4)      # 21판: 판 윗면 홈과 작은 구멍 열둘로 윗줄 고리를 이어 한 번에 사출
    for i in range(NC): gv=gv.union(rot(cyl(.45,T2-.02,CT+2.0,32.8,0),i+25/30))
    vp=vp.cut(gv)
    for q_ in up.vals():
        for q in q_.Solids(): gv=gv.union(cq.Workplane(obj=q))
    up=gv
    for n_,sl in (('plug_seal_plug',lo),('plug_seal_plate',up)): add(n_,cq.Workplane(obj=cq.Compound.makeCompound([q for v_ in sl.vals() for q in v_.Solids()])),'TPE','본체','#222222')   # 12판: 마개·판에 함께 사출
    for a in (0,120,240):
        x,y=47.5*math.cos(math.radians(a+40)),47.5*math.sin(math.radians(a+40)); vp=vp.cut(cyl(1.7,CT-1,CT+4,x,y))
    vp=vp.cut(PN); add('vf_plate',vp,'ABS','본체','#54585e')
    # 몸통 z50..176
    c=ring(RO,RI,50,174)
    for a in AS1:
        R_=lambda q:q.rotate((0,0,0),(0,0,1),a)
        c=c.union(R_(ring(RI+.3,51.97,50,59.5).intersect(box(40,60,-5,5,40,70)))).cut(R_(cylx(1.6,50,56,0,54.6).union(cylx(3.75,53.7,57,0,54.6))))
    add('head_seal',ring(54.4,53.4,49.25,50.0),'TPE','본체','#222222')
    c=c.union(ring(50.0,48.5,CT+3.4,103.0))      # 18판 (생산기술): 콘 묶음 위 턱을 바닥에서 내려오는 얇은 통 (고무를 눌러 막음) + 세로 갈비로. 바깥 빈 칸은 아래로 빠짐
    for k in range(18): c=c.union(box(49.5,51.5,-.5,.5,CT+3.4,103.0).rotate((0,0,0),(0,0,1),20*k+10))
    for a in (40,160,280):
        x,y=47.5*math.cos(math.radians(a)),47.5*math.sin(math.radians(a))
        b=cyl(3.9,CT+2.4,CT+11.4,x,y).cut(cyl(1.2,CT+2,CT+10.4,x,y)).intersect(cyl(RI+.5,0,300)); c=c.union(b).cut(cyl(1.2,CT+2,CT+10.4,x,y))
        SCREWS.append(dict(id=f'S2_{a}',type='PT3.0x12',at=[x,y,CT-1.6],dir=[0,0,1],head='cone_pack',thread='chassis',L=12,grip=4.2,note='콘 묶음+관 판을 밑에서'))
    cs=ring(RI-.4,48.6,CT+2.4,CT+3.4)      # 19판: 눌린 꼴로 그림. 만들 때 두께 1.3 (눌림 0.3 +-0.15), 나사 기둥 구멍 반지름 3.7 (기둥 3.9 에 끼워 막음)
    for a in (40,160,280): cs=cs.cut(cyl(3.9,CT,CT+6,47.5*math.cos(math.radians(a)),47.5*math.sin(math.radians(a))))
    cs=cs.cut(PN); add('cone_seal',cs,'TPE','본체','#222222')
    c=c.union(ring(RI+.5,43.5,102.6,104.0)).cut(ring(RI+.25,RI-1,69,89))      # 벽 2 -> 1.75 (가볍게)
    for k in range(-3,4):                                                      # 몸통과 한 몸인 격자: 필터 방 바닥을 몸통이 만들게 (법률 2-2, US8117712B2)
        c=c.union(box(-44,44,k*13-.6,k*13+.6,102.6,104.0).intersect(cyl(44,100,106))).union(box(k*13-.6,k*13+.6,-44,44,102.6,104.0).intersect(cyl(44,100,106)))
    # 필터 서랍 자리 z 104..118 ; +Y 쪽으로 열림
    c=c.union(ring(RI+.5,43.5,118.0,120.5))                                   # 필터 윗받침 = 모터 선반 바깥
    shelf=cyl(44,118.0,120.5).cut(cyl(20,110,130)); 
    shelf=shelf.cut(ring(33.0,21.5,119.9,121))
    c=c.union(shelf).union(ring(34.6,33.2,120.4,152.4))                         # 모터 앞 고무 자리
    # 18판 (생산기술): 필터 방 옆벽을 x 47.6 으로 곧게, 뒤는 반원 -> 옆 슬라이드로 빠짐. 새 벽 1.8, 그 바깥은 위로 트인 빈 칸
    U_=lambda q,z0,z1:cyl(q,z0,z1).intersect(box(-80,80,-80,0,z0,z1)).union(box(-q,q,-.01,70,z0,z1))
    c=c.union(cyl(RI+.5,104.0,118.0).cut(U_(47.6,103,119))).cut(cyl(RI,104.0,125).cut(U_(49.4,103,126)).intersect(box(-60,60,-60,16.5,100,130)))
    c=c.cut(box(-48.4,48.4,26.1,70,104.0,118.0))      # 19판: 뾰족한 끝을 자르고 문으로 덮음
    c=c.union(ring(RI+.5,49.5,102.1,103.0).intersect(box(-60,60,16.5,70,100,110)))      # 21판: 입구 바닥 살 1.4 유지
    c=c.cut(rev([(49.5,118.0),(50.5,118.5),(60,118.5),(60,103.5),(50.5,103.5),(49.5,104.0)]).intersect(box(-48.4,48.4,26.1,70,100,120)))      # 20판: 문 자리만 위아래 0.5 씩, 안쪽은 비탈. 21판: 한 번에 깎음 (0.05 턱과 문 옆 불필요한 홈을 없앰)
    c=c.cut(box(-47.6,47.6,20,70,104.0,118.0))                                # 서랍 구멍 (윗턱 밑~선반)
    for t in (-1,1): c=c.union(cq.Workplane('XY',origin=(0,0,109.5)).polyline([(t*47.7,-9),(t*47.1,-7),(t*47.1,7),(t*47.7,9.5)]).close().extrude(3))      # 서랍 안내 턱 (한쪽 틈 0.1)
    for a in range(0,360,12):                                                  # 배기 살창
        if 140<a<220: continue          # 뒤 통 옆벽에 가리는 자리는 막음 (11판)
        c=c.cut(box(50,60,-2.6,2.6,126,164).rotate((0,0,0),(0,0,1),a))
    # 뒤 결합 면: 두 기둥 줄
    for y in (-16,16):
        for z in (100,158):
            b=cylx(4.2,-64,-52,y,z).cut(cyl(RI,40,200)); c=c.union(b).cut(cylx(1.2,-65,-53.3,y,z))
    for y in (-20,20): c=c.union(cylx(4.2,-62,-45,y,64).cut(cyl(RI,40,200))).cut(cylx(1.2,-63,-51.3,y,64))     # 손잡이 버팀 나사 자리
    # 윗뚜껑 걸이 혀 셋
    for a in (30,150,270): c=c.union(box(50,53.5,-6,6,170.5,172.5).rotate((0,0,0),(0,0,1),a).intersect(ring(RI+.5,51.8,0,300)))
    c=c.cut(box(-57,-34.5,-2.5,2.5,118.9,120.55))      # 13판: 모터 선이 배기 필터 밑으로 나가는 홈 (조립 뒤 메움)
    c=c.union(ring(RI+.5,50.3,171.0,173.5).intersect(box(45,60,-2,2,160,180)).rotate((0,0,0),(0,0,1),90))      # 윗뚜껑이 한 방향으로만
    c=c.cut(box(-57,-52.5,-4,4,118.9,122.4))       # 14판: 모터 선 단자를 한 가닥씩 뺄 수 있는 구멍 8 x 3.5, 고무로 막음
    sl_=lambda r0,r1,a0,a1,z0,z1:cq.Workplane('XY',origin=(0,0,z0)).polyline([(0,0)]+[(r1*math.cos(math.radians(a0+(a1-a0)*t/8)),r1*math.sin(math.radians(a0+(a1-a0)*t/8))) for t in range(9)]).close().extrude(z1-z0).cut(cyl(r0,z0-1,z1+1))
    mc=ring(32.9,26.6,146.85,149.0)                                            # 22판: 모터 묶음 누름 테. 귀 셋을 위에서 넣고 25도 돌림
    for a in (60,180+30,300):
        c=c.cut(sl_(33.0,36,a-7,a+7,146.7,153)).cut(sl_(33.0,36,a-7,a+32,146.7,149.2)).union(sl_(33.3,34.6,a+16.2,a+17.4,146.6,147.15)); mc=mc.union(sl_(32.5,34.5,a+18.5,a+31,147.3,149.0))
    for a in (20,140,260): mc=mc.cut(cyl(1.6,146,150,29.8*math.cos(math.radians(a)),29.8*math.sin(math.radians(a))))
    add('motor_clamp',mc,'PAGF','모터','#333333')
    for t in (-1,1): c=c.cut(cq.Workplane('XY',origin=(0,0,107.8)).polyline([(t*47.5,11.6),(t*48.15,12.4),(t*48.15,13.6),(t*47.5,14.6)]).close().extrude(18))      # 22판: 필터 서랍 딸깍 걸이 홈
    add('chassis',c,'PCABS','본체','#eceae4')
    g=box(-56,-53.05,-3.95,3.95,118.95,122.35).intersect(cyl(RO+.1,100,140)).union(box(-57,-50,-5,5,118.2,123.3).intersect(ring(RO+.55,RO,118.2,123.3))).cut(box(-60,-50,-2.3,2.3,119.1,120.3)); add('lead_grommet',g,'TPE','전장','#333333')
    # 접점은 몸통 쪽이 구멍, 봉 쪽이 핀 (인증 2절 5: 봉을 빼면 드러나는 21.6 V 핀을 없앰)
    bt=ring(58.0,55.0,47.7,57.6).cut(ring(56.8,54.9,48.6,56.4)).union(box(56,NX+3.6,-5.5,5.5,47.8,51.6)).cut(box(56,NX+7,-4.2,4.2,46,50.4))
    bt=bt.union(box(-61,-55.2,-6.5,6.5,48.6,57.9)).cut(box(-59.6,-55,-5,5,49.7,73)).cut(cyl(RO,40,80)).cut(box(NX-3,NX+10,-7,7,40,47.0))
    bt=bt.cut(box(55,57.4,-2.9,2.4,48.0,53.4)).cut(ring(56.7,54.8,49.75,53.9))
    bt=cq.Workplane(obj=max(bt.cut(W('head')).val().Solids(),key=lambda q:q.Volume()))
    add('wire_belt',bt,'PCABS','본체','#b9b2a8')
    def slack(t):     # 14판: 손잡이를 60 뒤로 뺄 여유 (약 70) 를 몸통과 손잡이 통 사이 틈에 납작하게 접음. t=1 배선, -1 모터 선
        W_=4.0 if t>0 else 4.6; y0=(.3 if t>0 else -2.3); q=box(-61.5,-55.7,-2,2,103,104.8).union(box(-56.9,-55.7,-2,4.3,103,104.8)) if t>0 else None
        z1=106.6 if t>0 else 111.4; z2=z1+W_+1.6; z3=z2+W_+1.6
        def bb(a,b,z,w):
            nonlocal q; k=box(-56.9,-55.7,min(a,b),max(a,b),z,w); q=k if q is None else q.union(k)
        if t>0: bb(.3,4.3,103,z1+W_)
        else: bb(-2.3,2.3,z1,120.3)
        bb(.3 if t>0 else 2.3,t*31,z1,z1+W_); bb(t*31,t*(31-W_),z1,z2+W_); bb(t*31,t*7,z2,z2+W_); bb(t*7,t*(7+W_),z2,z3+W_); bb(t*7,t*31,z3,z3+W_); bb(t*31,t*(31-W_),z3,138+W_/2); bb(t*31,t*25.4,138-W_/2,138+W_/2)
        return q
    global SLK; SLK=slack
    add('harness',ring(56.5,55.4,49.9,52.4).cut(box(-80,80,0,80,40,60)).union(box(55.4,57,-2.5,0,48.4,52.4)).union(box(-59.3,-55.9,-2.5,2.5,53.6,92.5)).union(box(-57,-55.4,-2.5,0,51,55)).union(box(-61.5,-59.2,-2.5,2.5,91.0,104.8)).cut(box(-58.0,-50,-30,30,62,120)).union(slack(1)),'CU','전장','#555555',mass=12)
    add('harness_front',box(57,90,-2,2,48.4,50.2),'CU','전장','#555555',mass=3); add('harness_tip',box(90,104,-2,2,48.4,50.2).union(box(102,104,-2,2,45.8,50.2)).union(box(102,NX+20,-2,2,45.8,47.6)),'CU','전장','#555555',mass=1)    # 둥근 전선, 접점 뒤 끝에서 나옴
    # 목 D2 (디자인 둘째 안 + 법률 조건): 폭이 변하지 않는 네모 다리. 폭 79 (디자인 73): 덕트 안쪽이 원통에서 y 40 까지 나와 73 으로는 못 덮음
    HY=39.5; rake=lambda d:cq.Workplane('XZ',origin=(0,100,0)).polyline([(-50,-20),(112-d,-20),(112-d,0),(129.5-d,53.5),(129.5-d,80),(-50,80)]).close().extrude(200)
    wed=None
    for t in (-1,1):       # 다리와 원통 사이 모서리 살 (높이 2, 길이 4 안; 좌우 같게)
        w_=cq.Workplane('XY',origin=(0,0,.6)).polyline([(34,t*38),(36.9,t*41.6),(42,t*39.5),(42,t*38)]).close().extrude(52.6); wed=w_ if wed is None else wed.union(w_)
    h_=W('head'); pout=box(36,98,38.25,60,-1,49.99).union(box(36,98,-60,-38.25,-1,49.99)).cut(cyl(RO,-5,60)); hd=cq.Workplane(obj=max(h_.cut(pout).val().Solids(),key=lambda q:q.Volume()))
    # 11판: 목은 앞에서 끼워 안쪽 볼 둘에 접착 (용접 안 됨, 생산기술 1절). 볼 두께 1.8, 접착 틈 0.25
    YB=HY-1.5-.25
    chk=box(38,90,-YB,-YB+1.6,3,46.8).cut(cyl(RI+.8,-5,60))
    bl=cq.Workplane('XY',origin=(0,0,3)).polyline([(38.4,-YB+1.5),(55,-YB+1.5),(39.5,-YB+7)]).close().extrude(43.8).cut(cyl(RI+.8,-5,60)); chk=chk.union(cq.Workplane('XY',origin=(0,0,3)).polyline([(38,-YB+1.5),(66,-YB+1.5),(61,-YB+2.8),(38,-YB+2.8)]).close().extrude(43.8).cut(cyl(RI+.8,-5,60))).union(bl).union(cq.Workplane('XY',origin=(0,0,4)).polyline([(66,-YB+1.2),(67.6,-YB+1.2),(54.6,-13.2),(53.4,-13.2),(53.4,-15.4)]).close().extrude(42).cut(cyl(RI+.8,-5,60)))   # 원통으로 돌아가는 버팀 살 (접착 볼 뿌리 105 MPa -> 나눔)
    def nf_(R):      # 16판: 볼 바깥 면과 원통이 만나는 133도 모서리를 R4 로 (살은 0.4 만 늘어남)
        x0_=math.sqrt(RO**2-YB**2); th=math.atan2(-YB,x0_); w1,w2=(1,0),(math.sin(th),-math.cos(th)); tl_=R/math.tan(math.acos(w2[0])/2); b_=(w1[0]+w2[0],w1[1]+w2[1]); m_=math.hypot(*b_); hh=math.hypot(R,tl_); c_=(x0_+b_[0]/m_*hh,-YB+b_[1]/m_*hh)
        return cq.Workplane('XY',origin=(0,0,3)).polyline([(x0_-.6,-YB+.8),(x0_+tl_,-YB+.8),(x0_+tl_,-YB),c_,(x0_+w2[0]*tl_,-YB+w2[1]*tl_),(x0_+w2[0]*tl_-.7,-YB+w2[1]*tl_+.66)]).close().extrude(43.8).cut(cyl(R,0,60,*c_))
    chk=chk.union(nf_(4.0))
    chk=chk.cut(cq.Workplane('XZ',origin=(0,0,0)).polyline([(42.2,-1)]+[(51.2-9*math.cos(math.radians(q)),3+9*math.sin(math.radians(q))) for q in range(0,91,15)]+[(60,12),(72,3),(72,-1)]).close().extrude(60))      # 16판: 볼 아래 끝을 R9 로 원통 쪽으로 흘림
    cr=box(57,90,YB-1.6,YB,4,46)
    for x_ in (57,88.8): cr=cr.union(box(x_,x_+1.2,10,YB-.5,4,46))
    cr=cr.cut(duct(.9)).cut(cylx(18,NX-4,NX+5,0,ZW))
    for t in (-1,1): chk=chk.cut(box(84,91,min(t*(YB-.8),t*(YB-4)),max(t*(YB-.8),t*(YB-4)),0,50))
    cr=cr.cut(box(82.8,88.8,YB-4,YB-.8,0,50))
    hk=box(100.3,103.6,-4,4,1.5,6).cut(cq.Workplane('XZ',origin=(0,10,0)).polyline([(103.7,1.4),(103.7,3.4),(101.2,1.4)]).close().extrude(20))   # 접착이 떨어져도 목이 안 빠지게
    hd=hd.union(chk).union(cr).union(hk); P['head']['s']=max(hd.val().Solids(),key=lambda q:q.Volume())
    def prof(o=0.):      # 바깥으로 0.25 부풀린 위·옆 세 면
        y,z0_,z1_,c=HY+o,.6-o,53.2+o,.25
        return cq.Workplane('YZ',origin=(20,0,0)).moveTo(-y,z0_).lineTo(y,z0_).threePointArc((y+c,(z0_+z1_)/2),(y,z1_)).threePointArc((0,z1_+c),(-y,z1_)).threePointArc((-y-c,(z0_+z1_)/2),(-y,z0_)).close().extrude(140)
    wi=None                # 모서리 살 뒤를 파서 두께를 고르게
    for t in (-1,1):
        w_=cq.Workplane('XY',origin=(0,0,2.1)).polyline([(36.2,t*37),(38.3,t*39.5),(40.5,t*38.6),(41.5,t*37.9),(41.5,t*37)]).close().extrude(49.6); wi=w_ if wi is None else wi.union(w_)
    sk=prof().edges('|X').fillet(3).intersect(rake(0)).cut(box(15,160,-HY+1.5,HY-1.5,2.1,51.7).intersect(rake(1.6))).union(wed).cut(wi)
    sk=sk.cut(nf_(7.5)).cut(cyl(55.3,-5,80)).cut(duct(2.3).intersect(box(30,100,-60,38.45,2.1,51.7))).cut(box(50,58.9,-8.4,8.4,-5,6.4)).cut(cylx(20,100,160,0,ZW)).cut(box(120,140,-5.6,5.6,42,51.7)).cut(box(100,125,-5.2,5.2,-2,10)).cut(W('head')).cut(W('wire_belt')).cut(ring(58.3,54,47.2,57.8))
    dbl=box(59.5,118,-15.5,-5.9,50.6,52.2).union(box(59.5,118,5.9,15.5,50.6,52.2))
    nk2=cq.Workplane(obj=max([q for v_ in sk.vals() for q in v_.Solids()],key=lambda q:q.Volume())).union(dbl)
    rec=box(50,140,-13,13,52.5,60); nk2=nk2.cut(rec).cut(box(55,99.5,-5.9,5.9,46,60))
    legs=lambda o:box(105-o,113+o,8.4-o,9.8+o,49.6-o,53).union(box(105-o,113+o,-9.8-o,-8.4+o,49.6-o,53))
    nk2=nk2.cut(legs(.2)); sk=nk2
    add('neck',cq.Workplane(obj=max([q for v_ in sk.vals() for q in v_.Solids()],key=lambda q:q.Volume())),'PCABS','본체','#eceae4')
    gl=box(50,87,-HY+1.5,-YB,6,43.8).edges('|Y').fillet(4).union(box(57.5,85.8,YB,HY-1.5,6,44)).cut(cyl(55.3,-5,80)).cut(duct(2.3))
    add('neck_glue',gl,'PC','본체','#d8d0b0')
    cv=box(50,140,-12.85,12.85,52.55,60).intersect(prof(0)).intersect(rake(.3)).cut(cyl(58.5,0,80))
    for t in (-1,1): cv=cv.union(box(105,113,min(t*8.7,t*9.5),max(t*8.7,t*9.5),49.7,52.6)).union(cq.Workplane('YZ',origin=(105,0,0)).polyline([(t*9.4,50.45),(t*10.2,50.15),(t*9.4,49.7)]).close().extrude(8))
    add('neck_cover',cv,'PC','본체','#0b0c0e')     # 12판: 검은 띠가 떼는 앞 조각 (앞 끝 틈에 납작한 공구로)
    cp2=cq.Workplane(obj=P['cone_pack']['s'])
    cp2=cp2.cut(ring(34,21.9,40,46.19))
    for a in (40,160,280):
        x,y=47.5*math.cos(math.radians(a)),47.5*math.sin(math.radians(a)); cp2=cp2.cut(cyl(1.7,CT-9,CT+2,x,y)).cut(cyl(3.2,CT-12,CT-1.6,x,y))
    P['cone_pack']['s']=cp2.val()
    # 필터 서랍
    f=ring(47.0,44.5,104.8,117.2)
    f=f.union(box(-46,46,-.8,.8,104.8,106.2)).union(box(-.8,.8,-46,46,104.8,106.2))
    for a in (0,90,180,270): f=f.union(box(41.0,44.3,-.8,.8,104.2,105.5).rotate((0,0,0),(0,0,1),a))      # 받침 넷 (바닥과 0.2)
    f=f.cut(ring(45.5,45.0,116.7,117.3)).cut(ring(45.5,45.0,104.7,105.3))      # 혀 고무 뿌리 홈
    door=ring(RO+.0,49.8,104.3,117.7).intersect(box(-47.3,47.3,20,70,100,120))
    door=door.union(ring(RO+.0,49.8,104.3,117.7).intersect(box(-48.04,48.04,26.4,70,100,120)))
    door=door.union(ring(RO+.0,50.8,103.8,118.2).intersect(box(-48.04,48.04,26.4,70,100,120)))
    for a in (60,120): door=door.union(box(47.5,50.5,-.6,.6,106.0,117.8).rotate((0,0,0),(0,0,1),a))      # 위 받침 둘
    f=f.union(door).union(box(-36,36,40,51,104.8,106.2).cut(cyl(44.5,100,120)))
    f=f.intersect(cyl(RO-.1,90,130)).cut(box(-13,13,48.0,60,107.5,113.0)).cut(box(-13,13,48.0,52.8,107.5,115.6)).cut(ring(45.5,45.0,104.7,105.3))      # 손끝 홈: 위턱 뒤로 손끝을 검
    for t in (-1,1): f=f.union(cq.Workplane('XY',origin=(0,0,108)).polyline([(t*46.3,11.8),(t*47.35,11.8),(t*47.9,12.7),(t*47.9,13.3),(t*47.35,14.2),(t*47.35,22.5),(t*46.3,22.5)]).close().extrude(6))      # 22판: 휘는 손가락 1.05 x 6, 걸림 0.3 (힘은 시편으로)
    add('filter_drawer',f,'ABS','필터','#1c1d20')
    add('pre_filter',cyl(44.5,106.2,116.6),'FELT','필터','#f4f0e6')
    lp_=[(45.0,116.7),(45.5,116.7),(45.5,117.2),(47.0,117.5),(47.0,118.0),(45.0,117.6)]; add('filter_seal',rev(lp_).union(ring(46.0,45.0,117.2,117.6)),'TPE','필터','#333333'); add('filter_seal_b',rev([(a_,222-b_) for a_,b_ in lp_]).union(ring(46.0,45.0,104.4,104.8)),'TPE','필터','#333333')      # 바깥을 보는 혀 (자유 높이 1.3, 눌려 0.8)
    # 배기 필터, 윗뚜껑
    hp=ring(49.5,35.8,122.3,166.2).union(ring(51.5,34.8,120.5,122.3)).union(ring(51.5,35.0,166.2,168.0)).cut(box(-2.6,2.6,49.8,60,119,169))     # 윗뚜껑 방향 혀가 지나는 홈
    hp=hp.cut(box(-36.5,-33,-3,3,119,169)); add('hepa',hp,'HEPA','필터','#fafafa')
    cap=cyl(RO,174.0,200).intersect(under()).cut(cyl(RO-1.3,170,200).intersect(under(1.2))).union(ring(RO-1,49.8,174.0,175.2)).union(ring(51.5,49.8,168.0,174.1))
    for a in (30,150,270): cap=cap.union(box(50,52.8,-5.5,5.5,168.0,170.4).intersect(ring(52.7,50.5,160,180)).rotate((0,0,0),(0,0,1),a))
    cap=cap.cut(cq.Workplane('XY',origin=(0,0,167)).polyline([(0,0)]+[(70*math.cos(math.radians(q)),70*math.sin(math.radians(q))) for q in (64,74,84,95.5)]).close().extrude(7.0).cut(cyl(49.0,160,180)).intersect(cyl(RI+.2,160,180)))
    add('top_cap',cap,'ABS','필터','#1c1d20')
air()
_b=P.pop('wire_belt')      # 11판: 배선 띠는 좌우 두 쪽 (몸통 뒤 나사 기둥 때문에 통째로는 위에서도 밑에서도 못 끼움). 옆에서 끼우고 앞은 목, 뒤는 손잡이 몸이 잡음
_w=cq.Workplane(obj=_b['s']); _X=42.0
_f=_w.intersect(box(_X+.1,140,-80,80,0,120)).union(box(59,98.5,-5.5,5.5,51.5,52.55).cut(cyl(58.5,0,80)))
for _t in (-1,1): _f=_f.union(box(93.8,97.2,min(_t*2.7,_t*4.1),max(_t*2.7,_t*4.1),45.8,51.0)).cut(box(_X-1,_X+5,min(_t*30,_t*45),max(_t*30,_t*45),47,49.0))      # 위로 뺄 때 옆 조각 혀가 지나는 자리
add('belt_front',_f,'PCABS','본체','#b9b2a8')
for _n,_y in (('wire_belt_L',0),('wire_belt_R',-80)):
    _q=_w.intersect(box(-100,_X-.1,_y,_y+80,0,120)); _t=1 if _y==0 else -1
    _q=_q.union(ring(56.5,55.3,54.2,56.1).intersect(box(_X-4,_X+3.5,min(_t*20,_t*60),max(_t*20,_t*60),50,60))).union(ring(57.0,55.3,54.2,56.1).intersect(box(_X-4,_X-.1,min(_t*20,_t*60),max(_t*20,_t*60),50,60)))
    add(_n,_q,'PCABS','본체','#b9b2a8')
# ---------- 팬·모터 ----------
FAN=dict(D2=40.0,b2=4.0,D1s=23.5,D1h=10.0,Z=9,t=0.8,beta1s=27.,beta2=40.,z0=126.0,hub_h=14.0)
def hub_curve(t):   # t 0..1 입구->출구 (r,z) ; 축 +z 로 공기가 올라감
    r0,r1=FAN['D1h']/2,FAN['D2']/2; a=t*math.pi/2; return (r0+(r1-r0)*(1-math.cos(a)), FAN['hub_h']*math.sin(a))
def shr_curve(t):
    r0,r1=FAN['D1s']/2,FAN['D2']/2; a=t*math.pi/2; return (r0+(r1-r0)*(1-math.cos(a)), (FAN['hub_h']-FAN['b2'])*math.sin(a))
def blade_theta(n=40):
    """자오선 길이 따라 날개각을 선형으로 바꿔 감김각 적분 (중간 스팬)"""
    th=0; out=[0]; 
    for i in range(n):
        t0,t1=i/n,(i+1)/n
        (ra,za),(rb,zb)=[tuple((u+v)/2 for u,v in zip(hub_curve(t),shr_curve(t))) for t in (t0,t1)]
        dm=math.hypot(rb-ra,zb-za); b=math.radians(30+(FAN['beta2']-30)*(t0+t1)/2); th+=dm/math.tan(b)/((ra+rb)/2); out.append(th)
    return out
def impeller(shaft=2.0,clear=0.0):
    n=24; hub=[hub_curve(i/n) for i in range(n+1)]
    z0=FAN['z0']; pts=[(shaft,0)]+hub+[(FAN['D2']/2,FAN['hub_h']+1.2),(shaft,FAN['hub_h']+1.2)]
    h=rev([(r,z+z0) for r,z in pts]); th=blade_theta(40)
    # 뒤쪽 속 파기: 벽 1.8, 가운데 보스 r3.6 (가볍게 해서 축 위험 속도를 올림), 바깥 r12 까지 (16.5 까지 파면 날개 끝 응력 697 MPa 로 탈락)
    zb=FAN['hub_h']+1.2; w=1.8; cv=[]
    for i in range(0,25):
        t=i/24; a=t*math.pi/2; r,z=hub_curve(t); dr,dz=(FAN['D2']/2-FAN['D1h']/2)*math.sin(a),FAN['hub_h']*math.cos(a); L=math.hypot(dr,dz); q=(r-w*dz/L,z+w*dr/L)
        if q[0]>3.6 and q[0]<12.0 and 3.0<q[1]<zb-.05: cv.append(q)
    if cv[0][0]>3.65: cv=[(3.6,cv[0][1])]+cv
    h=h.cut(rev([(r,z+z0) for r,z in [(3.6,zb+1)]+cv+[(cv[-1][0]+.01,zb+1)]]))
    wires=[]; foot=[]
    for j in range(0,41,5):
        t=j/40; (rh,zh),(rs,zs)=hub_curve(t),shr_curve(t); a=-th[j]
        # 뿌리는 허브 속으로 0.6 묻고, 끝은 덮개에서 0.25 뗌
        dx,dz=rs-rh,zs-zh; L=math.hypot(dx,dz); ux,uz=dx/L,dz/L
        q0=(rh-ux*.7,zh-uz*.7); q1=(rs-ux*.25,zs-uz*.25)
        hw=[FAN['t']/2*1.15,FAN['t']/2*.8]
        pp=[]
        for (r,z),w in ((q0,hw[0]),(q1,hw[1])):
            b=math.radians(30+(FAN['beta2']-30)*t); da=w/math.sin(b)/r     # 둘레 두께
            pp.append([(r*math.cos(a+s*da),r*math.sin(a+s*da),z+z0) for s in (-1,1)])
        c=[V(*pp[0][0]),V(*pp[0][1]),V(*pp[1][1]),V(*pp[1][0])]
        wires.append(cq.Wire.makePolygon(c,close=True))
        q2=(rh+ux*.7,zh+uz*.7); pp=[]
        for (r,z),w_ in ((q0,1.25),(q2,hw[0]*.97)):
            da=w_/math.sin(math.radians(30+(FAN['beta2']-30)*t))/r; pp.append([(r*math.cos(a+s*da),r*math.sin(a+s*da),z+z0) for s in (-1,1)])
        foot.append(cq.Wire.makePolygon([V(*pp[0][0]),V(*pp[0][1]),V(*pp[1][1]),V(*pp[1][0])],close=True))
    b0=cq.Solid.makeLoft(wires,False)
    b0=cq.Workplane(obj=b0).union(cq.Workplane(obj=cq.Solid.makeLoft(foot,False))).val()   # 뿌리 굵게 (모서리 라운드 0.6 대신)
    b0=cq.Workplane(obj=b0).cut(cq.Workplane('XY',origin=(0,0,z0-5)).circle(60).circle(FAN['D2']/2).extrude(40)).cut(cyl(60,z0+FAN['hub_h'],z0+40))
    s=h
    for i in range(FAN['Z']): s=s.union(b0.rotate((0,0,0),(0,0,1),360/FAN['Z']*i))
    return s,b0
DIF=dict(Z=17,H=14.0,g1=72.0,g2=12.0,t=0.8)     # 축방향 디퓨저: 날개각(축 기준) 입구 72 -> 출구 12도
def vane(zt,r0=20.2,r1=25.0):
    """도는 공기(+둘레)를 축방향으로 펴는 굽은 날개 하나"""
    n=14; th=0; w=[]
    for i in range(n+1):
        f=i/n; g=math.radians(DIF['g1']+(DIF['g2']-DIF['g1'])*f); z=zt+.3+DIF['H']*f
        if i: gm=math.radians(DIF['g1']+(DIF['g2']-DIF['g1'])*(f-.5/n)); th+=DIF['H']/n*math.tan(gm)/22.6
        tk=DIF['t']*(.55+.45*math.sin(math.pi*min(1,max(0,f)))) ; h=tk/2/math.cos(g)
        a=[(r0,-h),(r1,-h),(r1,h),(r0,h)]
        w.append(cq.Wire.makePolygon([V(q*math.cos(th)-p*math.sin(th),q*math.sin(th)+p*math.cos(th),z) for q,p in a],close=True))
    return cq.Workplane(obj=cq.Solid.makeLoft(w,True))
def fanmotor():
    z0=FAN['z0']; imp,_=impeller(); add('impeller',imp,'AL','모터','#c9a23a')
    n=20; sh=[shr_curve(i/n) for i in range(n+1)]
    cov=[(r,z+z0) for r,z in sh]+[(24.6,z0+FAN['hub_h']-FAN['b2']+.0),(24.6,z0+FAN['hub_h']+16.5),(25.6,z0+FAN['hub_h']+16.5),(25.6,142.6),(27.4,142.6),(27.4,141.0),(25.6,140.2),(25.6,z0+3.0),(15.5,z0-4.0),(12.9,z0-4.0)]
    add('fan_shroud',rev(cov),'PAGF','모터','#9aa0a8')
    zt=z0+FAN['hub_h']+1.7                                         # 디퓨저 원판
    d=ring(20.6,3.3,zt,zt+1.6).union(ring(6.0,3.3,zt,zt+4.4)).cut(cyl(4.5,zt+.5,zt+5))      # 22판: 앞 베어링 컵 깊이 3.9
    d=d.union(ring(20.6,18.6,zt+1.5,zt+9))
    d=d.union(ring(20.6,19.6,zt+8.5,zt+14.8)); v=vane(zt)
    for i in range(DIF['Z']): d=d.union(v.rotate((0,0,0),(0,0,1),360/DIF['Z']*i))
    d=d.intersect(ring(24.6,3.3,zt,zt+14.8)); add('diffuser',d,'PAGF','모터','#7f8791')
    st=ring(18.6,6.1,zt+9.0,zt+21.5)
    add('stator',st,'MOTOR','모터','#a35c2d',mass=46)
    rot=cyl(2.0,z0+1,zt+26.6).union(cyl(2.75,zt+4.5,zt+22.2)).union(cyl(5.5,zt+9.2,zt+21.2)); add('motor_leads',box(-35.7,-19.68,-2.3,2.3,157.2,158.4).union(box(-35.7,-34.7,-2.3,2.3,119.1,158.4)).union(box(-56.9,-34.7,-2.3,2.3,119.1,120.3)).union(SLK(-1)),'CU','전장','#555555',mass=8); add('rotor',rot,'STEEL','모터','#555555',mass=12)
    add('motor_can',ring(19.6,18.6,zt+9.0,zt+24).union(ring(19.6,4.5,zt+24,zt+25.0).cut(cyl(3.5,zt+20,zt+30,11,0)).cut(cyl(3.5,zt+20,zt+30,-11,0)).cut(cyl(3.5,zt+20,zt+30,0,11)).cut(cyl(3.5,zt+20,zt+30,0,-11))).union(ring(5.6,4.5,zt+22.0,zt+27.0)).union(ring(5.6,3.0,zt+27.0,zt+27.6)),'AL','모터','#c8ccd2')
    add('bearing_f',ring(4.5,2.0,zt+.5,zt+4.5),'STEEL','모터','#888888'); add('bearing_r',ring(4.5,2.0,zt+22.2,zt+26.2),'STEEL','모터','#888888'); add('wave_washer',ring(4.4,3.2,zt+26.2,zt+27.0),'STEEL','모터','#aaaaaa',mass=.1)
    add('motor_mount_f',ring(25.8,15.6,z0-5.4,z0-4.0).union(ring(25.85,25.65,z0-4.1,z0+1.9)),'TPE','모터','#222222')
    mr=ring(33.2,25.65,zt+1,zt+5).union(ring(33.2,31.7,123.4,zt+1.2)); pk=ring(31.6,27.2,zt+2.3,zt+6)
    for k in range(12): pk=pk.cut(box(25,34,-.7,.7,zt+2,zt+7).rotate((0,0,0),(0,0,1),30*k))
    mr=mr.cut(pk)          # 11판: 주머니로 가볍게
    add('motor_mount_r',mr,'TPE','모터','#222222')
fanmotor()
# ---------- 뒤 몸 (전장 상자 + 배터리 선반 + 손잡이), 배터리 ----------
HX,GA=-112.0,12.0        # 손잡이 윗 중심 x, 기울기
BX0,BX1=-164.0,-74.0     # 배터리 x
def rear():
    sh=box(-73,-58,-36,36,94,164).edges('|X').fillet(6)
    sh=sh.union(box(-160,-60,-31,31,92,97.0).edges('|Z').fillet(3))
    grip=cq.Workplane('XY').ellipse(20,15.5).extrude(-122).rotate((0,0,0),(0,1,0),GA).translate((HX,0,95)).intersect(box(-220,0,-50,50,-24,95))
    brace=cq.Workplane('XZ').polyline([(-60,93),(-60,72),(-90,92.5)]).close().extrude(11,both=True)
    RT_=lambda q,lo_:q.rotate((0,0,0),(0,1,0),GA).translate((HX,0,95)).intersect(box(-220,0,-50,50,lo_,95))
    # 17판 (디자인): 타원 (z 약 47) 에서 R3 네모 (z 약 63) 로 한 면으로 이어지게. 같은 각의 점끼리 섞은 단면 여섯을 로프트
    ZA,ZB=-46.0,-28.0
    def rr_(th):      # R3 네모 (x 20, y 15.5) 를 중심에서 본 거리
        c_,s_=math.cos(th),abs(math.sin(th)); r1=min(20/c_ if c_>1e-9 else 1e9,15.5/s_ if s_>1e-9 else 1e9); x_,y_=r1*c_,r1*s_
        if x_>17 and y_>12.5: b_=17*c_+12.5*s_; r1=b_+math.sqrt(b_*b_-(17**2+12.5**2-9))
        return r1
    el_=lambda th:1/math.hypot(math.cos(th)/20,math.sin(th)/15.5)
    ws_=[]
    for k_ in range(6):
        u_=k_/5; s_=u_*u_*(3-2*u_); ps_=[]
        for m_ in range(37):
            th=math.radians(-90+5*m_); r_=(1-s_)*(el_(th)-.25)+s_*(rr_(th)+.03); ps_.append(V(r_*math.cos(th),r_*math.sin(th),ZA+(ZB-ZA)*u_))
        ws_.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(ps_),cq.Edge.makeLine(ps_[-1],ps_[0])]))
    lf_=cq.Workplane(obj=cq.Solid.makeLoft(ws_,False)).rotate((0,0,0),(0,1,0),GA).translate((HX,0,95))
    sq_=RT_(box(0,20,-15.5,15.5,ZB,10).edges('|Z and >X').fillet(3),30)
    o=sh.union(grip.union(lf_)).union(sq_)      # 16판 (생산기술): z70 위는 앞 벽을 네모지게, 옆벽이 곧게 버팀 벽으로
    WG=lambda t:cq.Workplane('XY',origin=(0,0,50)).polyline([(-100,t*17.5),(-113,t*14.9),(-140,t*14.9),(-140,t*20),(-100,t*20)]).close().extrude(60)      # 손에 닿는 쪽은 2 를 12 에 걸쳐 비스듬히 없앰
    for t in (-1,1):           # 옆 버팀 두 쌍 + 몸통 아래쪽 나사 (없으면 선반이 얇은 상자 밑에서 꺾임)
        for a,b_ in ((11.6,15.5),):
            lo,hi=sorted((t*a,t*b_)); rb_=(cq.Workplane('XZ',origin=(0,hi,0)).polyline([(-44,95.6),(-44,58),(-62,58),(-110,86),(-110,95.6)]).close().extrude(hi-lo)); o=o.union(rb_)
        lo,hi=sorted((t*14.0,t*26.0)); o=o.union(box(-64.4,-44,lo,hi,58,71))
    # 15판: 안쪽 버팀 벽과 손잡이가 만나는 72도 모서리를 R10 으로 채움 (힘이 몰리던 자리)
    _g=math.radians(GA); _f=lambda zz:HX+20*math.cos(_g)+(zz-95+20*math.sin(_g))*math.tan(_g); _z=80.
    for _k in range(50): _z=86-(_f(_z)+110)*28/48
    C0_=(_f(_z),_z); print('C0',C0_)
    R_f=10.0; c0=C0_; d1=(.864,-.504); d2=(-.208,-.978); tl=R_f/math.tan(math.acos(d1[0]*d2[0]+d1[1]*d2[1])/2); hb=math.hypot(R_f,tl)
    bs=(d1[0]+d2[0],d1[1]+d2[1]); nb=math.hypot(*bs); cc=(c0[0]+bs[0]/nb*hb,c0[1]+bs[1]/nb*hb); p1=(c0[0]+d1[0]*tl,c0[1]+d1[1]*tl); p2=(c0[0]+d2[0]*tl,c0[1]+d2[1]*tl)
    for t in (-1,1):
        lo,hi=sorted((t*11.6,t*15.5)); fx_=(cq.Workplane('XZ',origin=(0,hi,0)).polyline([(c0[0]-8,c0[1]+4),(p1[0]-.5,p1[1]+4),p1,cc,p2,(p2[0]-8,p2[1])]).close().extrude(hi-lo).cut(cq.Workplane('XZ',origin=(0,hi+1,0)).center(*cc).circle(R_f).extrude(hi-lo+2)))
        fx_=fx_.intersect(box(-40,60,-40,40,-27.3,30).rotate((0,0,0),(0,1,0),GA).translate((HX,0,95)))      # 이어지는 면 아래로 나온 턱을 없앰
        o=o.union(fx_)
        # 16판 (디자인): 손가락 닿는 바깥 모서리 R3. 둥근 채움은 돌려 깎고, 버팀 벽 아래 선은 곧게 깎음
        q_=(cq.Workplane('XY').moveTo(R_f-.5,t*12.5).lineTo(R_f,t*12.5).threePointArc((R_f+3-3*math.cos(math.pi/4),t*(12.5+3*math.sin(math.pi/4))),(R_f+3,t*15.5)).lineTo(R_f+3,t*17).lineTo(R_f-.5,t*17).close())
        rv_=q_.revolve(360,(0,0,0),(0,1,0)).translate((cc[0],0,cc[1]))
        sec_=cq.Workplane('XZ',origin=(0,40,0)).polyline([cc,(cc[0]+(p1[0]-cc[0])*2,cc[1]+(p1[1]-cc[1])*2),(c0[0]*2-cc[0],c0[1]*2-cc[1]),(cc[0]+(p2[0]-cc[0])*2,cc[1]+(p2[1]-cc[1])*2)]).close().extrude(80)
        o=o.cut(rv_.intersect(sec_))
        nx_=((p1[0]-cc[0])/R_f,(p1[1]-cc[1])/R_f); pl_=cq.Plane(origin=(cc[0],0,cc[1]),xDir=(nx_[0],0,nx_[1]),normal=(d1[0],0,d1[1])); sy=1 if pl_.yDir.y>0 else -1
        ln_=(cq.Workplane(pl_).workplane(offset=tl if False else 0).moveTo(R_f-.5,sy*t*12.5).lineTo(R_f,sy*t*12.5).threePointArc((R_f+3-3*math.cos(math.pi/4),sy*t*(12.5+3*math.sin(math.pi/4))),(R_f+3,sy*t*15.5)).lineTo(R_f+3,sy*t*17).lineTo(R_f-.5,sy*t*17).close().extrude(16))
        o=o.cut(ln_)
        # 버팀 벽 바깥 면 갈비 셋 (옆으로 빠짐): 아래 모서리 테 하나, 세로 둘
        sl_=cq.Workplane('XZ',origin=(0,60,0)).polyline([(-62,58),(-86,72.0),(-84.4,74.8),(-62,61.7)]).close().extrude(120).intersect(cq.Workplane('XY',origin=(0,0,50)).polyline([(-55,t*12.4),(-80,t*12.4),(-68,t*26),(-55,t*26)]).close().extrude(50)); o=o.union(sl_)
        for xr,yr in ((-66,26),(-75,17.5)):
            lo,hi=sorted((t*14.0,t*yr)); zr=58+(-62-xr)*.5834; o=o.union(box(xr-.8,xr+.8,lo,hi,zr+.5,93))
    o=o.union(box(-61.4,-55.6,-6.5,6.5,58.1,76).cut(box(-59.6,-55,-5,5,50,73)))     # 11판: 배선 덮개 윗부분은 손잡이 몸에 (띠를 옆에서 끼우려고)
    for t in (-1,1): o=o.union(box(-61.4,-59.6,min(t*6,t*12),max(t*6,t*12),61,76))       # 16판: 배선 덮개를 옆벽에 이음
    i=box(-71.2,-59.8,-33.2,33.2,98.8,161.6)
    gi=cq.Workplane('XY').ellipse(18.3,13.8).extrude(-119.3).rotate((0,0,0),(0,1,0),GA).translate((HX,0,94)).intersect(box(-220,0,-50,50,-22,94))
    for t in (-1,1): gi=gi.cut(box(-122,-94,min(t*11.6,t*16),max(t*11.6,t*16),70,97))      # 15판: 버팀 벽이 만나는 손잡이 옆벽을 1.7 에서 3.9 로
    wi_=[]      # 18판: 속도 겉을 따라 타원에서 네모로 (높이 55~63 모서리의 통살을 없앰)
    for k_ in range(6):
        u_=k_/5; s_=(u_*u_*(3-2*u_))**1.5; ps_=[]
        for m_ in range(37):
            th=math.radians(-90+5*m_); c_,q_s=math.cos(th),abs(math.sin(th)); rq_=min(18.2/c_ if c_>1e-9 else 1e9,11.6/q_s if q_s>1e-9 else 1e9); X_,Y_=rq_*c_,rq_*q_s
            if X_>15.2 and Y_>8.6: b_=15.2*c_+8.6*q_s; rq_=b_+math.sqrt(b_*b_-(15.2**2+8.6**2-9))
            r_=(1-s_)*(1/math.hypot(c_/18.3,q_s/13.8)-.25)+s_*(rq_+.03); ps_.append(V(r_*math.cos(th),r_*math.sin(th),ZA+(ZB-ZA)*u_))
        wi_.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(ps_),cq.Edge.makeLine(ps_[-1],ps_[0])]))
    li_=cq.Workplane(obj=cq.Solid.makeLoft(wi_,False)).rotate((0,0,0),(0,1,0),GA).translate((HX,0,95))
    gi=gi.union(li_).union(RT_(box(0,18.2,-11.6,11.6,ZB-.2,-1),30))
    i=i.union(gi).union(box(-110,-64,-8,8,93.8,95.2))                       # 배선 길
    o=o.cut(i)
    # 몸통 결합 나사 넷: 전장 상자 안에서 앞으로
    o=o.cut(cyl(RO+.4,40,200))
    for y in (-20,20):
        o=o.cut(cylx(4.5,-62.0,-40,y,64)).cut(cylx(1.7,-70,-60,y,64)).cut(cylx(3.1,-80,-64.4,y,64))
        SCREWS.append(dict(id=f'S7_{y}',type='PT3.0x12',at=[-64.4,y,64.0],dir=[1,0,0],head='rear',thread='chassis',L=12,grip=2.4,note='손잡이 버팀, 뒤에서 긴 드라이버로'))
    for y in (-16,16):
        for z in (100.0,158.0):
            o=o.union(cylx(5.7,-66.5,-57,y,z).cut(cyl(RO+.4,40,200))).cut(cylx(4.5,-64.0,-50,y,z)).cut(cylx(1.7,-70,-60,y,z)).cut(cylx(3.8,-76,-66.5,y,z))
            SCREWS.append(dict(id=f'S3_{y:.0f}_{z:.0f}',type='PT3.0x12',at=[-66.5,y,z],dir=[1,0,0],head='rear',thread='chassis',L=12,grip=2.4,note='전장 상자 뒷벽 구멍으로, 배터리를 빼면 보임'))
    # 배터리 단자 창, 방아쇠 창, 화면 창
    o=o.cut(box(-75,-71,-23,23,104.5,126.5)).cut(box(-100.2,-70,-6.4,6.4,56.6,79.4)).cut(box(-103.5,-98,-6.4,6.4,59.5,66))
    o=o.cut(box(-71.2,-56,-8.3,8.3,160.5,166))      # 17판 (생산기술): 불빛 셋과 단추 구멍을 가운데까지 트인 한 줄로 (bridge 가 덮음)
    for t in (-1,1): o=o.cut(box(-70.9,-64.7,min(t*22.9,t*25.55),max(t*22.9,t*25.55),160,166))      # 22판: 윗 덮개 걸이 혀 자리
    for y in (-27,27):
        for z in (109,149): o=o.union(cylx(2.5,-60.6,-57,y,z).cut(cyl(RO+.4,40,200)))
    for t in (-1,1): o=o.cut(box(-60.3,-54,min(t*10,t*30),max(t*10,t*30),130,146))      # 14판: 커넥터 창 20 x 16 (손잡이를 60 빼고 앞에서 봄)
    # 22판: 방아쇠 길과 스위치 판 자리 (좌우 금형에서 빠지는 가로·세로 살)
    fr_=box(-119.2,-117.6,-13.4,13.4,62.2,77.8).union(box(-115.9,-114.4,-13.4,13.4,62.2,77.8)).union(box(-108.9,-107.4,-13.4,13.4,62.2,77.8)).union(box(-119.2,-107.4,-13.4,13.4,76.3,77.8)).union(box(-119.2,-107.4,-13.4,13.4,62.2,63.7)).intersect(grip)
    o=o.union(fr_.cut(box(-117.6,-100,-5.3,5.3,63.7,76.3)).cut(box(-117.65,-115.85,-7.2,7.2,63.7,76.3)))
    for t in (-1,1): o=o.union(box(-117.7,-115.8,min(t*7.3,t*13),max(t*7.3,t*13),73.5,77).intersect(grip))
    # 배터리 레일 (T 홈) 둘
    for s in (-1,1): o=o.union(box(-158,-76,min(s*22,s*25),max(s*22,s*25),96.5,99.4)).union(box(-158,-76,min(s*22,s*28),max(s*22,s*28),99.4,101.5))
    o=o.cut(box(-61.7,-54,-2.7,2.7,50,105.5))
    o=o.cut(box(-157.4,-150.9,-10.6,10.6,94.3,98)).cut(box(-147.4,-140.8,-10.6,10.6,95.3,98)).cut(pz([(-161,97.5),(-158.9,97.5),(-161,95.4)],-11,11))      # 22판: 배터리 걸이 홈 둘 (뒤 = 잠김, 앞 = 10 뒤에서 한 번 더 잡는 이가 쉬는 자리)
    for t in (-1,1):       # 11판 (디자인): 원통과 뒤 통 사이를 옆에서 가리는 벽 + 배터리 앞 틈의 얕은 턱
        o=o.union(box(-60,-40,min(t*34.8,t*36),max(t*34.8,t*36),96,164).cut(cyl(RO+.5,40,200)).cut(box(-48.35,-30,0,50,103.5,118.5))).union(box(-73.8,-72.5,min(t*33,t*34.5),max(t*33,t*34.5),104,158))
    L=o.intersect(box(-300,100,0,80,-60,220)); R=o.intersect(box(-300,100,-80,0,-60,220))
    # 반쪽 맞춤 나사: 손잡이 둘, 선반 둘
    for k,(x,z) in enumerate(((-119,60),(-131,0))):
        R=R.union(cyly(3.6,-16,-.0,x,z).intersect(grip)).cut(cyly(1.7,-20,1,x,z)).cut(cyly(3.1,-20,-6.0,x,z)); L=L.union(cyly(3.4,0,16,x,z).intersect(grip)).cut(cyly(1.2,-1,9.5,x,z))
        SCREWS.append(dict(id=f'S4_{k}',type='PT3.0x14',at=[x,-6.0,z],dir=[0,1,0],head='rear_R',thread='rear_L',L=14,grip=6.0))
    gd=box(-105.1,-93,-5.3,5.3,63.6,76.4); L=L.cut(gd); R=R.cut(gd)   # 방아쇠 길잡이 틈 0.3
    add('rear_L',L,'PAGF','손잡이','#2f343b'); add('rear_R',R,'PAGF','손잡이','#2f343b')
    wg=lambda d,w:pz([(-99.45+(z_-68)*.2126-d_,z_) for z_,d_ in ((60,d+.2),(75,d+.05),(75,d+1.6),(60,d+1.6))],-w,w)
    tr=box(-100,-83,-6,6,57,79).edges('|Y').fillet(2).union(box(-109.5,-97,-5,5,64,76)).union(wg(0,8.6)).cut(box(-110,-105.6,-3.9,3.9,64.9,70.6)).cut(cylx(2.5,-110,-104.2,0,73.3))      # 22판: 날개가 앞 벽 뒤에 걸림
    add('trigger',tr,'POM','손잡이','#b9b2a8')
    add('trig_switch',box(-117.5,-115.95,-7,7,64,76).union(box(-116,-113,-3.4,3.4,65.4,70.2)).union(box(-113.1,-108.2,-1.2,1.2,66.6,69.0)),'FR4','전장','#1f6f3d',mass=2)
    add('trig_spring',cylx(2.2,-115.95,-104.2,0,73.3).cut(cylx(1.7,-120,-100,0,73.3)),'SUS','전장','#aaaaaa',mass=.3)
    add('ctrl_pcb',box(-62.2,-60.6,-30,30,104.6,153.4),'FR4','전장','#1f6f3d',mass=24)
    pc=cq.Workplane(obj=P['ctrl_pcb']['s'])
    for y in (-16,16):
        for z in (100,158): pc=pc.cut(cylx(6.3,-64,-58,y,z)).cut(box(-64,-58,-3,3,104,105))
    P['ctrl_pcb']['s']=pc.val(); [add(n_,box(-60.6,-55.0,min(t*14.5,t*25.5),max(t*14.5,t*25.5),134.5,141.5).cut(box(-56.95,-54,min(t*24,t*26),max(t*24,t*26),130,146)),'PAGF','전장','#dddddd',mass=2) for n_,t in(('pcb_conn',1),('pcb_conn_m',-1))]      # 배선과 모터 선을 따로, 기판 앞면에서 앞으로 뽑음
    tc=box(-73.5,-69,-22.8,22.8,105,126).union(box(-71.2,-69,-26,26,104.6,130)).union(box(-69.1,-62.2,-20,20,106,124)); add('terminal',tc,'PAGF','전장','#111111',mass=9)
    bg=box(-73.7,0,-36.5,36.5,164,200).cut(cyl(55.35,173.9,210)).cut(cyl(55.05,150,174)).intersect(under()).cut(box(-72.5,0,-35.3,35.3,160,200).cut(cyl(56.55,150,210)).intersect(under(1.2)))
    for y in (-6,0,6): bg=bg.cut(box(-72.5,-70.1,y-2.1,y+2.1,160,200))
    bg=bg.cut(cyl(6.4,160,200,-62.6,0))      # 22판 (디자인): 단추 지름 12, 가운데. 둘레 틈 0.4
    for t in (-1,1):
        bg=bg.union(box(-70.6,-65.0,min(t*24,t*25.4),max(t*24,t*25.4),160.0,176).intersect(under(.6))).union(pz([(-70.6,161.3),(-65,161.3),(-65,160.0),(-70.6,160.0)],min(t*25.3,t*26.4),max(t*25.3,t*26.4)))      # 걸이 혀 둘
        bg=bg.union(box(-72.4,-69.4,min(t*9.8,t*11.0),max(t*9.8,t*11.0),170.3,176).intersect(under(.6))).union(box(-72.4,-69.4,min(t*9.2,t*9.9),max(t*9.2,t*9.9),170.3,171.4))      # 불빛 관 집게
    add('bridge',bg,'ABS','손잡이','#1c1d20')
    lp=box(-72.3,-69.5,-9.6,9.6,171.5,173.2)
    for y in (-6,0,6): lp=lp.union(box(-72.4,-70.2,y-2.0,y+2.0,173.1,200).intersect(under(.1))).union(box(-70.9,-69.5,y-1.5,y+1.5,151.5,171.6))
    add('led_pipe',lp,'PC','전장','#dfe6ee')
    zt_=ZT-SL*62.6
    add('mode_button',cyl(6.0,169.0,200,-62.6,0).intersect(under(-.5)).edges('>Z').fillet(.8).union(box(-65,-60.2,-8,8,172.5,173.8)).union(cyl(1.8,155.7,169.2,-64.2,0)),'POM','전장','#b9b2a8')
    add('mode_switch',box(-66.2,-62.2,-3,3,150.3,154.3).union(cyl(1.5,154.2,155.7,-64.2,0)),'PAGF','전장','#111111',mass=.3)      # 기판에 납땜, 위로 누름
    # 배터리: 셀 3x2, 축 X
    PV,PH=23.3,23.8; zc=(115.0,115.0+PH); yc=(-PV,0,PV); x0=-159.0      # 13판: 세로 막이 1.5, 가로 막이 2.0
    def bt(d,y,q):   # 기운 윗면 (x -74 에서 174.6, -164 에서 161.2), 윗모서리 둥글게 (직각이면 1 m 낙하에서 찢어짐)
        g=math.degrees(math.atan(13.4/90)); return box(-300,300,-y,y,-300,0).edges('|X and >Z').fillet(q).rotate((0,0,0),(0,1,0),-g).translate((-74,0,174.6-d))
    cav=box(BX0+2.2,BX1-2,-34.5,34.5,103.6,200).edges('|X and <Z').fillet(3.6).intersect(bt(1.5,34.5,3.6)).edges('<X').fillet(1.5)
    outc=box(BX0,BX1,-36.5,36.5,101.8,200).edges('|X and <Z').fillet(5).intersect(bt(0,36.5,5.0)).edges('<X').fillet(3.0); case=outc.cut(cav)
    case=case.cut(box(BX1-3,BX1+1,-23.5,23.5,103.9,126.3))
    RBS=[]
    for t in (-1,1):
        case=case.union(box(-158,-101,min(t*24.4,t*35),max(t*24.4,t*35),154.25,155.5).intersect(outc))      # 22판: 보호 기판 위 턱 (앞에서 밀어 넣음)
        for z in (115.0,138.8):
            for a_,b_ in ((11.65-2.2,11.65+2.2),(30.6,33.6)): case=case.union(box(-162.5,-159.4,min(t*a_,t*b_),max(t*a_,t*b_),z-3.5,z+3.5).intersect(outc)); RBS.append((t,a_,b_,z))      # 셀 뒤 받침
    foot=box(-160,BX1,-34,34,97.0,102).cut(box(-200,-70,-28.4,-21.6,99.0,101.6)).cut(box(-200,-70,21.6,28.4,99.0,101.6)).cut(box(-200,-70,-25.4,-21.6,96,99.1)).cut(box(-200,-70,21.6,25.4,96,99.1))
    foot=foot.cut(box(-165,-121,-12.5,12.5,96,101.8)).cut(box(-122,-112,-6.2,6.2,101.2,101.8))      # 22판: 걸쇠 자리, 판 스프링 틈
    for t in (-1,1): foot=foot.cut(cyly(1.3,min(t*12,t*16),max(t*12,t*16),-132,99.3)).cut(box(-133.05,-130.95,min(t*12,t*16),max(t*12,t*16),96,99.3))      # 핀을 밑에서 딸깍 (입구 2.1)
    case=case.union(foot)
    for s in (-1,1):case=case.cut(box(-200,-70,-28.4,-21.6,99.0,101.6)).cut(box(-200,-70,21.6,28.4,99.0,101.6))
    # 셀 받침 (벌집 벽 1.0, 셀 사이 1.6)
    hold=None
    for xh in (x0+1.5,x0+63):
        h=box(xh,xh+(6 if xh<x0+9 else 7),-34.5,34.5,103.6,152.5).cut(box(xh-1,xh+8,-20,20,150,153)).cut(box(xh-1,xh+8,25.3,40,148.7,153)).cut(box(xh-1,xh+8,-40,-25.3,148.7,153))
        for z in zc:
            for y in yc: h=h.cut(cylx(10.65,xh-1,xh+8,y,z))
            for t in (-1,1): h=h.cut(box(xh-1,xh+8,min(t*32,t*40),max(t*32,t*40),z-4.5,z+4.5))      # 0.8 보다 얇은 살은 없앰 (생산기술)
        for y in yc: h=h.cut(box(xh-1,xh+8,y-4,y+4,100,105.5)).cut(box(xh-1,xh+8,y-4,y+4,148.5,151))
        h=h.intersect(cav); hold=h if hold is None else hold.add(h)
    case_f=case.intersect(box(-300,BX1-12.0,-80,80,0,300)); case_r=case.intersect(box(BX1-12.0,0,-80,80,0,300))
    for s in (-1,1):
        b=cylx(3.4,BX1-26,BX1-12,s*30.9,154.1).union(box(BX1-26,BX1-12,min(s*30,s*35),max(s*30,s*35),152,156)).intersect(outc); case_f=case_f.union(b).cut(cylx(1.2,BX1-25,BX1-11,s*30.9,154.1))
        f=cylx(3.9,BX1-12,BX1-.2,s*30.9,154.1).union(box(BX1-12,BX1-.2,min(s*30,s*35),max(s*30,s*35),152,156)).intersect(outc); case_r=case_r.union(f).cut(cylx(1.7,BX1-13,BX1+1,s*30.9,154.1)).cut(cylx(3.0,BX1-8,BX1+1,s*30.9,154.1))
        SCREWS.append(dict(id=f'S5_{s}',type='PT3.0x14',at=[BX1-8,s*30.9,154.1],dir=[-1,0,0],head='batt_front',thread='batt_case',L=14,grip=4.0))
    for t in (-1,1):
        case_r=case_r.union(box(-87.8,-75,min(t*21.5,t*24.8),max(t*21.5,t*24.8),150.5,155.3)).cut(box(-88.5,-87.0,min(t*21,t*25.5),max(t*21,t*25.5),152.4,154.2))      # 기판 앞 끝을 잡는 턱
        case_r=case_r.union(box(-87.9,-75.5,min(t*28.6,t*33.4),max(t*28.6,t*33.4),111.5,118.5).intersect(outc)).union(box(-87.9,-75.5,min(t*9.4,t*13.9),max(t*9.4,t*13.9),135.3,142.3)).union(box(-87.9,-75.5,min(t*28.6,t*33.4),max(t*28.6,t*33.4),135.3,142.3).intersect(outc))      # 22판: 운모 지나 셀 테두리를 누름
    case_r=case_r.union(box(BX1-13.9,BX1-9,-9,9,103.6,104.4).cut(box(-300,BX1-12.0,-9,9,104.5,110)))
    # 가스 구멍: 윗면 앞쪽 (손은 밑, 사람은 뒤). 13판: 홈 다섯, 약 600 mm2 (인증). 막은 뒤쪽 끝만 세게 붙임
    vb=lambda o:box(-120+o,-88.0-o,-18.5+o,18.5-o,150,200).edges('|Z').fillet(3-o)
    case_f=case_f.cut(vb(0).cut(bt(.3,60,.01)))
    for k_ in range(5): x_=-117.4+5.9*k_; case_f=case_f.cut(box(x_,x_+4,-15.5,15.5,156,200).edges('|Z').fillet(1.5))
    add('vent_film',vb(.15).intersect(bt(.05,60,.01)).cut(bt(.3,60,.01)),'PC','배터리','#3a4048')
    # 충전 단자: 팩 뒷면 위쪽, 전용 꼴 (한쪽 모 딴 네모, 두 접점은 안쪽), 구멍 바닥은 밖으로 기울어 물이 빠짐. 같은 색 마개가 면과 같은 높이
    cw=box(-170,-161.0,-5.0,5.0,154.6,158.0).edges('|X and >Z and >Y').chamfer(1.2)
    case_f=case_f.cut(cw)
    cj=box(-161.7,-151.5,-7,7,154.1,159.0).cut(box(-163,-152.7,-5.0,5.0,154.6,158.0).edges('|X and >Z and >Y').chamfer(1.2)).intersect(bt(1.6,40,.01))
    for y_ in (-2.4,2.4): cj=cj.union(cylx(.8,-157.5,-152.0,y_,156.2))
    add('charge_jack',cj,'PAGF','배터리','#111111')
    skin=lambda d:outc.cut(outc.translate((d,0,0)))      # 뒷면 살 두께 d
    case_f=case_f.cut(skin(1.2).intersect(box(-170,-160,-10.15,10.15,150.45,158.55))).cut(box(-163.5,-160.5,7.6,9.4,154.6,157.6))
    cc_=box(-163.2,-160.2,-5.0,5.0,154.6,158.0).edges('|X and >Z and >Y').chamfer(1.2).union(skin(1.15).intersect(box(-170,-160,-10,10,150.6,158.4))).intersect(outc)
    cc_=cc_.cut(box(-170,-160,-4,4,150,151.8))                                          # 디자인: 손톱 홈 폭 8, 깊이 1.2
    cc_=cc_.cut(cq.Workplane('YZ',origin=(-170,0,0)).polyline([(.5,158),(-1.3,155.8),(-.2,155.8),(-.6,154),(1.3,156.3),(.2,156.3)]).close().extrude(20).intersect(skin(.3)))     # 높이 4 충전 그림, 깊이 0.3
    cc_=cc_.union(box(-163.2,-149,7.6,9.4,154.6,157.6)).union(box(-151,-149,7.2,9.8,154.3,157.9))      # 끈과 매듭: 당겨 빼면 마개만 바꿈
    add('charge_cap',cc_,'TPE','배터리','#3a4048')
    add('batt_case',case_f,'PCABS','배터리','#3a4048'); add('batt_front',case_r,'PCABS','배터리','#3a4048')
    # 14판: 셀 막이 네모 다섯 장 (필름으로 싼 에어로겔; 생산기술·인증). 가로 온장 하나, 세로 넷은 0.5 길게 사서 가로 장에 눌러 댐 (그림은 눌린 꼴).
    # 홈: 두께 쪽 합 0.3, 바깥 벽 홈 물림 2 이상. 받침 안에서는 셀 끝 쪽 살이 이어져 막이 끝을 막음. 앞 받침은 셀 끝까지 (앞 운모와 0.5)
    tv,th=1.5,2.0; zm=zc[0]+PH/2; xa,xb=x0+3.9,x0+66.1; zlo,zhi=105.5,147.8
    vs=lambda t,o,e=0:box(xa-e,xb+e,t*PV/2-tv/2-o,t*PV/2+tv/2+o,zlo,zhi)
    hs_=lambda o,e=0:box(xa-e,xb+e,-32.5-e,32.5+e,zm-th/2-o,zm+th/2+o)
    hold=cq.Workplane(obj=cq.Compound.makeCompound(hold.vals()))
    for q in (vs(-1,.15,.1),vs(1,.15,.1),hs_(.15,.1)): hold=hold.cut(q)
    for xh in (x0+1.5,x0+63):                                          # 홈 옆 얇은 살을 셀 구멍으로 틈 (막이가 지나는 깊이만)
        for t in (-1,1):
            for z in zc: hold=hold.cut(box(max(xh,xa-.1),min(xh+6,xb+.1),t*PV/2-2.2,t*PV/2+2.2,z-4.2,z+4.2))
        for y in yc: hold=hold.cut(box(max(xh,xa-.1),min(xh+6,xb+.1),y-4.2,y+4.2,zm-2.4,zm+2.4))
    for k_,(t,lo,hi) in enumerate(((-1,zlo,zm-th/2),(1,zlo,zm-th/2),(-1,zm+th/2,zhi),(1,zm+th/2,zhi))): add(f'cell_barrier_v{k_+1}',vs(t,0).intersect(box(-300,0,-50,50,lo,hi)),'AERO','배터리','#e8e2d0')
    add('cell_barrier_h',hs_(0),'AERO','배터리','#e8e2d0')
    # 직렬 띠 다섯: 셀 여섯의 + 를 모두 앞으로 (가스는 모두 앞 칸으로). 유리 섬유 관에 든 구리 6x0.3, 가운데 폭 3 좁은 목
    lk=[((yc[0],zc[0]),(yc[1],zc[0]),(-PV/2,103.75)),((yc[1],zc[0]),(yc[2],zc[0]),(PV/2,103.75)),((yc[2],zc[0]),(yc[2],zc[1]),None),((yc[2],zc[1]),(yc[1],zc[1]),(PV/2,148.75)),((yc[1],zc[1]),(yc[0],zc[1]),(-PV/2,148.75))]
    LS=[]
    for a_,b_,w_ in lk:
        if w_: y_,z_=w_; run_=box(x0-.3,x0+70.3,y_-3.2,y_+3.2,z_,z_+.8); span=lambda c_:(min(c_[0],y_)-3,max(c_[0],y_)+3,min(c_[1],z_),max(c_[1],z_+.8))
        else: run_=box(x0-.3,x0+70.3,33.55,34.35,zm-3.2,zm+3.2); span=lambda c_:(min(c_[0],34.35)-3,34.35,min(c_[1],zm)-3,max(c_[1],zm)+3)
        q1,q2=span(a_),span(b_); l_=run_
        f_=lambda xa_,xb_,c_:cq.Workplane('YZ',origin=(xa_,0,0)).polyline([(c_[0]-4,c_[1]-3),(c_[0]+4,c_[1]-3),(c_[0]+4,c_[1]+3),(c_[0]-4,c_[1]+3)]).close().extrude(xb_-xa_)
        def tab(xa_,xb_,c_):
            t_=f_(xa_,xb_,c_)
            if w_: zl,zh=min(c_[1],w_[1]),max(c_[1],w_[1]+.8); yl,yh=min(c_[0],w_[0])-3.2,max(c_[0],w_[0])+3.2; return t_.union(box(xa_,xb_,c_[0]-3,c_[0]+3,zl,zh)).union(box(xa_,xb_,yl,yh,*( (w_[1],w_[1]+4) if w_[1]<c_[1] else (w_[1]-3.2,w_[1]+.8))))
            return t_.union(box(xa_,xb_,c_[0],34.35,c_[1]-3,c_[1]+3)).union(box(xa_,xb_,31.3,34.35,min(c_[1],zm)-3,max(c_[1],zm)+3))
        l_=l_.union(tab(x0+70.0,x0+70.3,a_)).union(tab(x0-.3,x0,b_)); LS.append(l_); hold=hold.cut(run_.translate((0,0,0))).cut(box(-170,-80,*((w_[0]-3.3,w_[0]+3.3,w_[1]-(.6 if w_[1]<110 else .1),w_[1]+(.9 if w_[1]<110 else 3)) if w_ else (33.45,40,zm-3.3,zm+3.3))))
    for k_,l_ in enumerate(LS): add(f'series_link_{k_+1}',l_,'CU','배터리','#b87333',mass=1.3)
    # 셀 끝 운모: 앞은 셀마다 구멍 하나 (지름 12) 만 연 판, 뒤는 벽에 접착면으로
    mf=box(x0+70.5,x0+71.0,-33.8,33.8,104.4,149.4)
    for z in zc:
        for y in yc: mf=mf.cut(cylx(6.0,x0+70,x0+72,y,z))
    mf=mf.intersect(cav); add('mica_cells',mf,'MICA','배터리','#c9b98a')
    mre=box(BX0+2.2,BX0+2.5,-30,30,108,149).intersect(cav)
    for t,a_,b_,z in RBS:
        if a_<20: mre=mre.cut(box(-170,-150,min(t*(a_-.1),t*(b_+.1)),max(t*(a_-.1),t*(b_+.1)),z-3.6,z+3.6))
    add('mica_rear',mre,'MICA','배터리','#c9b98a')
    add('mica_bms',box(-157,-90,-19.5,19.5,152.2,152.5),'MICA','배터리','#c9b98a')
    pc_=box(BX1-2.0,BX1-.4,-23.4,23.4,104.0,126.2).union(box(BX1-3.2,BX1-2.0,-26,26,103.7,129))      # 팩 쪽 접점 판: 앞 창을 막아 가스가 전장 쪽으로 안 가게
    for t in (-1,1): pc_=pc_.union(box(-87.9,-77,min(t*9.4,t*13.9),max(t*9.4,t*13.9),111.5,118.5))      # 22판: 아랫줄 가운데 셀은 접점 판이 누름
    add('batt_contact',pc_,'PAGF','배터리','#111111')
    mfr=box(BX1-3.5,BX1-3.2,-26,26,104.5,148)
    for t in (-1,1):
        for z in (115.,138.8): mfr=mfr.cut(box(-90,-70,min(t*9.3,t*14.0),max(t*9.3,t*14.0),z-3.6,z+3.6))
    add('mica_front',mfr,'MICA','배터리','#c9b98a')
    hold=cq.Workplane(obj=cq.Compound.makeCompound([q for v_ in hold.vals() for q in v_.Solids() if q.Volume()>200])); PO=None
    for xh in (x0+1.5,x0+63):
        for t in (-1,1): q=box(xh,xh+6,min(t*15.3,t*18.8),max(t*15.3,t*18.8),146,152.5); q=q.cut(cylx(10.65,xh-1,xh+7,t*PV,zc[1])); PO=q if PO is None else PO.union(q)
    hold=hold.union(PO)          # 기판 받치는 다리 넷
    P['mica_bms']['s']=cq.Workplane(obj=P['mica_bms']['s']).cut(box(-170,-80,15.2,20,150,153)).cut(box(-170,-80,-20,-15.2,150,153)).val()
    hv=sorted([q for v_ in hold.vals() for q in v_.Solids() if q.Volume()>200],key=lambda q:q.BoundingBox().xmin); add('cell_holder_1',hv[0],'PCABS','배터리','#777777'); add('cell_holder_2',cq.Workplane(obj=hv[1]),'PCABS','배터리','#777777')
    k=0
    for z in zc:
        for y in yc: k+=1; add(f'cell_{k}',cylx(10.6,x0,x0+70.0,y,z),'CELL','배터리','#3f8f5f',mass=68)
    add('bms',box(-157,-88,-25.4,25.4,152.5,154.1),'FR4','배터리','#1f6f3d',mass=26)
    # 22판: 팩에 단 지레 걸쇠 한 조각. 핀 (x-132) 둘레로 뒤가 들림. 이 1 (깊이 2.3) 이 선반 홈에, 이 2 는 10 뒤에서 한 번 더
    tp=lambda x:101.55-.1167*(-132-x)
    bl=pz([(-160.4,97.3),(-160.4,tp(-160.4)),(-133,tp(-133)),(-127.5,101.5),(-127.5,99.0),(-130,97.3)],-10,10)
    bl=bl.cut(pz([(-147.4,99.35),(-130.4,101.05),(-120,101.05),(-120,103),(-147.4,103)],-6.4,6.4))
    bl=bl.union(pz([(-156.9,97.4),(-156.9,95.0),(-153.8,95.0),(-151.3,97.4)],-10,10)).union(pz([(-146.9,97.4),(-146.9,96.1),(-143.6,96.1),(-142.2,97.4)],-10,10)).cut(cyly(1.27,-20,20,-132,99.3))
    pd=pz([(-160.3,88.0),(-160.3,98.55),(-162.2,99.3),(-163.6,100.6),(-164.9,100.6),(-164.6,90.2),(-165.5,89.4),(-165.5,88.0)],-12,12).edges('|X').fillet(3)
    for t in (-1,1): pd=pd.cut(box(-170,-160,min(t*9.2,t*13),max(t*9.2,t*13),91.6,94.1))      # 덜 걸리면 이 틈으로 선반 뒷면의 주황 줄 (z95~97) 이 보임
    add('batt_latch',bl.union(pd),'POM','배터리','#b9b2a8')
    add('batt_latch_pin',cyly(1.25,-15.8,15.8,-132,99.3),'STEEL','배터리','#999999')
    sp_=pz([(-121,101.25),(-131,101.25),(-147.0,99.5),(-147.0,100.0),(-131,101.75),(-112.5,101.75),(-112.5,101.25)],-6,6); add('batt_latch_spring',sp_,'SUS','배터리','#aaaaaa')
    add('bms_clip_dummy',box(0,1,0,1,0,1),'PC','배터리','#000000'); P.pop('bms_clip_dummy')
rear()
# ---------- 먼지컵 ----------
def cup():
    w=ring(RO,RI,-90,-0.6).union(box(53.5,56.4,-7,7,-4.5,-2.5).cut(cyl(RI+.5,-20,0)))
    w=w.union(box(-58.4,-54.0,-8.3,8.3,-13.2,-8.8).edges('|Y and <X').fillet(1.2).cut(cyl(RI+.5,-50,0))).cut(cyly(1.06,-12,12,-56.9,-11)).union(cylx(1.5,-56.4,-54,0,-23).cut(cyl(RI+.5,-50,0)))
    w=w.union(box(52,60,-10,10,-90,-84).cut(cyl(RI+.5,-95,0))).cut(cyly(1.3,-9.2,9.4,57.8,-87)).cut(cyly(1.2,9.3,12,57.8,-87))      # 22판: 한쪽 막힘, 들어가는 쪽 0.1 턱 
    w=w.union(box(-57.3,-53,-9,9,-82,-79).cut(cyl(RI+.5,-95,0)))
    w=w.union(rev([(53.05,-5.0),(52.7,-5.0),(51.5,-3.8),(51.5,.9),(52.5,1.9),(52.7,1.9),(52.7,-.6),(53.05,-.6)]).intersect(cq.Workplane('XY',origin=(0,0,-10)).polyline([(0,0),(-60,-95),(-120,0),(-60,95)]).close().extrude(20)))      # 22판: 통 뒤쪽 안 턱이 머리 안으로 2 올라감 -> 뒤로 밀려도 머리 벽에 막힘. 뒤를 내리면 풀림
    add('cup',w,'PC','먼지통','#bfc3c7')
    add('cup_seal',ring(54.6,53.1,-.6,0),'TPE','먼지통','#222222')
    f=cyl(RO,-93.2,-91.0).union(ring(16.8,14,-91.1,-86)) 
    f=f.union(box(50,60,-4.6,4.6,-93.2,-91)).union(cyly(3.0,-4.6,4.6,57.8,-87).union(box(55.6,60,-4.6,4.6,-92,-87)).cut(cyl(RO+.2,-90.5,0))).cut(cyly(1.3,-12,12,57.8,-87))
    f=f.cut(box(50,57.0,-4.7,4.7,-90.6,-80).intersect(cyl(RO+.4,-95,0)))
    hk=box(-60.5,-57.5,-6,6,-93.2,-75.8).union(box(-60.5,-54,-6,6,-93.2,-91.0)).union(box(-58,-55.5,-6,6,-78.9,-75.8)) 
    f=f.union(hk).cut(ring(52,17.8,-91.5,-90.9))      # 11판: 바닥 2.2 -> 1.7
    w2=cq.Workplane(obj=P['cup']['s']).cut(box(50,70,-4.9,4.9,-90.1,-83.7).cut(cyl(RO,-95,0)))
    P['cup']['s']=w2.val()
    add('flap',f,'PC','먼지통','#bfc3c7')
    add('tube_seal',ring(16.8,14,-86,-84),'TPE','먼지통','#222222')
    add('flap_seal',ring(54.5,53.1,-91.0,-90.0),'TPE','먼지통','#222222')
    add('hinge_pin',cyly(1.25,-9.1,9.3,57.8,-87),'STEEL','먼지통','#999999')
    # 22판: 나온 높이 6 (앞 판 11.5), 머리의 흰 걸이 턱을 덮음. 아래를 누르면 (1.6) 위가 벌어짐
    lt=box(-61,-58.7,-10,10,-31,11).edges('<X').fillet(1.5)
    for q in (-1,1): lt=lt.union(box(-59.5,-54,min(q*8.5,q*10),max(q*8.5,q*10),-13.4,11).cut(cyl(55.5,-50,50)))
    lt=lt.union(pz([(-59.2,7.15),(-56.0,6.84),(-56.0,8.4),(-57.0,9.8),(-59.2,9.8)],-7.4,7.4)).cut(cyly(1.0,-9.6,9.6,-56.9,-11)).union(cylx(3.3,-58.9,-57.4,0,-23).cut(cylx(2.5,-60,-57,0,-23)))
    add('cup_latch',lt,'POM','먼지통','#b9b2a8'); add('latch_pin',cyly(1.0,-9.5,9.5,-56.9,-11),'STEEL','먼지통','#999999')
    add('latch_spring',cylx(2.2,-58.7,-55.05,0,-23).cut(cylx(1.7,-63,-50,0,-23)),'SUS','먼지통','#aaaaaa',mass=.2)
cup()
# ---------- 봉 ----------
WX0=NX+6; WL=690.0
def wand():
    t=cylx(16.0,WX0+34,WX0+WL-3.5,0,ZW).union(box(WX0+62.3,WX0+WL-40.3,-2.5,2.5,ZW+15,ZW+19.3).edges('|X and >Z').fillet(1.2)).cut(cylx(1.45,WX0,WX0+WL,0,ZW+17.3)).cut(cylx(15.0,WX0,WX0+WL+1,0,ZW)); add('wand_tube',t,'AL','봉','#b9b2a8')
    u=cylx(17.0,WX0-4,WX0+33.9,0,ZW).union(cylx(20,WX0+28.4,WX0+62,0,ZW)).cut(cylx(15.0,WX0-5,WX0+33.95,0,ZW)).cut(cylx(16.15,WX0+33.9,WX0+80,0,ZW))
    u=u.union(box(WX0+28.4,WX0+48,-5.5,5.5,ZW+17,ZW+24)).cut(cylx(16.15,WX0+33.9,WX0+80,0,ZW)).cut(cylx(15.0,WX0-5,WX0+33.95,0,ZW)).cut(box(WX0+27.4,WX0+46,-4.2,4.2,ZW+20.5,ZW+22.8))
    # 22판: 이와 단추가 뿌리 한쪽에 함께 있는 걸쇠 (앞 판은 누르면 이가 더 나오는 거꾸로 된 지레였음). 이가 들어갈 자리만큼 안쪽 바닥을 2.7 높임
    z_=lambda p:[(NX+a,ZW+b) for a,b in p]
    FLR=lambda s:s.union(pz(z_([(3,-15.6),(3,-15),(9.5,-12.3),(20,-12.3),(34,-13.0),(39.8,-15),(39.8,-15.6)]),-5.4,5.4).intersect(cylx(15.6,NX,NX+60,0,ZW)))
    def LCUT(s):
        s=s.cut(pz(z_([(10.9,-25),(10.9,-13.4),(20,-13.4),(34,-14.1),(34.5,-14.1),(34.5,-17.4),(33.9,-17.4),(33.9,-25)]),-4.2,4.2).intersect(cylx(17.5,NX,NX+34,0,ZW)))
        s=s.cut(pz(z_([(33.8,-18.7),(33.8,-14.1),(39.7,-16.25),(39.7,-17.0),(36.3,-17.0),(36.3,-18.7)]),-4.2,4.2))
        return s.cut(box(NX+36.3,NX+51,-8.3,8.3,ZW-25,ZW-17.0)).cut(box(NX+50,NX+66.5,-4.2,4.2,ZW-18.7,ZW-17.0)).cut(box(NX+61.8,NX+64.8,-4.2,4.2,ZW-17.1,ZW-16.1))
    u=LCUT(FLR(u))
    u=u.cut(box(WX0+33.5,WX0+46,-4.2,4.2,ZW+20.5,ZW+22.8)).cut(box(WX0+40,WX0+44,-1,1,ZW+17,ZW+21))
    wl=pz(z_([(11,-17.0),(12.6,-18.6),(17,-18.6),(17,-16.4),(34.2,-16.4),(37.4,-18.5),(66,-18.5),(66,-17.3),(64.5,-17.3),(64.5,-16.4),(62.1,-16.4),(62.1,-17.3),(39,-17.3),(34.6,-15.2),(11,-15.2)]),-3.9,3.9)
    wl=wl.union(box(NX+36.6,NX+50.7,-8,8,ZW-21.5,ZW-17.3).edges('|Z').fillet(3).edges('<Z').fillet(1).intersect(cylx(21.5,NX,NX+60,0,ZW))).cut(cyl(2.5,ZW-20.4,ZW-17,NX+44,0))
    add('wand_latch',wl,'POM','봉','#b9b2a8'); add('wand_latch_spring',cyl(2.3,ZW-20.4,ZW-17.0,NX+44,0).cut(cyl(1.8,0,ZW,NX+44,0)),'SUS','봉','#aaaaaa',mass=.1)
    add('wand_contact',box(WX0+33.5,WX0+46,-4.2,4.2,ZW+20.5,ZW+22.8).union(box(WX0+40,WX0+44,-1,1,ZW+18.4,ZW+20.6)).union(box(NX+29,WX0+33.6,-2.8,-1.2,ZW+21,ZW+22.3)).union(box(NX+29,WX0+33.6,1.2,2.8,ZW+21,ZW+22.3)),'PAGF','봉','#111111')
    u=u.cut(cylx(1.31,WX0,WX0+WL,0,ZW+17.3))
    add('wand_upper',u,'PAGF','봉','#2f343b')
    x=WX0+WL; l=cylx(20,x-40,x+2,0,ZW).union(cylx(17,x+2,x+37.9,0,ZW)).cut(cylx(16.15,x-41,x-3.5,0,ZW)).cut(cylx(15.0,x-4,x+40,0,ZW)); l=l.cut(cylx(1.31,WX0,x-2,0,ZW+17.3))
    T1=x+2-NX-34; T2=x+2-NX-34.4; tb=lambda T,a,b,*q:box(a+T,b+T,*q)      # 22판: 아래 접점. 봉 쪽이 구멍, 바닥 헤드 쪽이 핀 (뺐을 때 21.6 V 핀이 안 드러나게)
    l=l.union(tb(T1,NX+8,NX+34,-5.5,5.5,ZW+17,ZW+24.4).cut(cylx(16.15,x-41,x-3.5,0,ZW)).cut(cylx(15,x-4,x+40,0,ZW))).cut(tb(T1,NX+7,NX+33,-4.2,4.2,ZW+20.5,ZW+22.8)).cut(tb(T1,NX+32,NX+35,-3.6,3.6,ZW+20.8,ZW+22.5)).cut(tb(T1,NX+7,NX+23.1,-1.1,1.1,ZW+18.1,ZW+21)).cut(tb(T1,NX+24,NX+28,-1.6,1.6,ZW+22,ZW+25))
    sc_=tb(T1,NX+20,NX+33,-4.2,4.2,ZW+20.5,ZW+22.8).union(tb(T1,NX+32.9,NX+33.9,-3.6,3.6,ZW+20.8,ZW+22.5)).union(tb(T1,NX+20,NX+23,-1,1,ZW+18.2,ZW+20.6)).union(tb(T1,NX+24.1,NX+27.9,-1.5,1.5,ZW+22.7,ZW+23.4))
    for q in (-1,1): sc_=sc_.cut(tb(T1,NX+27,NX+35,min(q*1.1,q*2.9),max(q*1.1,q*2.9),ZW+20.95,ZW+22.35))
    add('wand_socket_low',sc_,'PAGF','봉','#111111')
    K_=x+36.4+NX; mx=lambda a,b,*q:box(K_-b,K_-a,*q)               # 22판: 위와 같은 걸쇠를 거꾸로 (같은 부품)
    MR=lambda s:s.rotate(V(0,0,0),V(0,0,1),180).translate(V(K_,0,0)); HX_=lambda s:s.rotate((0,0,ZW),(1,0,ZW),180)      # HX_: 봉 축 둘레 반 바퀴 (디자인: 아래 걸쇠는 윗면, 접점은 아랫면)
    l=l.cut(cylx(1.45,x-60,x+1,0,ZW+17.3))      # 전선은 아래로 돌아감
    for a_,b_,o_ in ((3,1,0),):
        ll=FLR(box(0,1,0,1,0,1)); ll=cq.Workplane(obj=max([q for v_ in ll.vals() for q in v_.Solids()],key=lambda q:q.BoundingBox().xmax)); l=l.union(cq.Workplane(obj=MR(ll.val())))
        bx=box(NX-30,NX+90,-30,30,ZW-40,ZW); l=l.cut(cq.Workplane(obj=MR(bx.cut(LCUT(bx)).val())))
    l=HX_(l); GR=cylx(18.95,x-38.6,x-35.6,0,ZW).cut(cylx(16.0,x-40,x-30,0,ZW)).intersect(box(x-50,x,-1.45,30,0,60)); GR2=cylx(1.45,x-38.6,x-11.5,0,ZW-17.3)
    l=l.cut(GR).cut(GR2).cut(cylx(1.45,x-41,x-36,0,ZW+17.3))
    sc_=HX_(sc_); P['wand_socket_low']['s']=sc_.val()
    for n_ in ('wand_latch','wand_latch_spring'): add(n_+'_low',HX_(cq.Workplane(obj=MR(P[n_]['s']))),P[n_]['mat'],'봉',P[n_]['vis'],P[n_]['mass'])
    add('wand_lower',l,'PAGF','봉','#2f343b')
    wr=cylx(18.6,x-38.4,x-35.8,0,ZW).cut(cylx(16.25,x-40,x-30,0,ZW)).intersect(box(x-50,x,-1.2,30,0,60)).union(cylx(1.15,x-37.5,x-12,0,ZW-17.35)).union(cylx(1.15,WX0+44,x-36.5,0,ZW+17.3))
    add('wand_wire',wr,'CU','봉','#222222',mass=26)
wand()
# ---------- 바닥 헤드 (제 좌표: 롤 축 Y, 바닥 z=0, 앞 +X) ----------
H0=dict(W=250.0,RR=21.0,zr=21.5,xr=0.0)
HSC=[]
def headparts():
    Q={}
    W=H0['W']; zr=H0['zr']
    prof=cq.Workplane('XZ').moveTo(-95,4).lineTo(-95,26).spline([(-60,34),(-25,48),(0,50)],includeCurrent=True).spline([(20,46),(30,26)],includeCurrent=True).lineTo(30,13).lineTo(-24,2.5).lineTo(-90,2.5).close().extrude(W/2,both=True)
    def outl(o,R): return cq.Workplane('XY',origin=(0,0,-20)).moveTo(60,-W/2+o).lineTo(60,W/2-o).lineTo(-95+R+o,W/2-o).radiusArc((-95+o,W/2-R-o),-R).lineTo(-95+o,-W/2+R+o).radiusArc((-95+R+o,-W/2+o),-R).close().extrude(100)
    hs=prof.intersect(outl(0,25)); OI=outl(2.4,22.6)
    roll=cyly(24.0,-W/2+7,W/2-7,0,zr)
    hs=hs.cut(roll).cut(box(-16,40,-W/2+7,W/2-7,-5,13.2)).cut(box(-22,0,-W/2+7,W/2-7,-5,8))
    duct=cq.Workplane('YZ',origin=(-22,0,21)).rect(70,22).workplane(offset=-50).circle(14.5).loft()
    hs=hs.cut(duct).cut(cylx(14.5,-97,-72,0,21)).cut(cq.Workplane('YZ',origin=(-14,0,21)).rect(70,22).extrude(-8.5))
    for s in (-1,1):  # 속 비움 (양쪽 날개)
        hs=hs.cut(box(-88,-28,min(s*44,s*(W/2-3)),max(s*44,s*(W/2-3)),5,24).intersect(OI))
        hs=hs.cut(box(-58,-28,min(s*44,s*(W/2-3)),max(s*44,s*(W/2-3)),23.9,31).intersect(OI))
    # 덮개 속 비우기: 지붕을 2.6 내린 모양을 파되 롤 둘레 2.3, 공기 길 둘레 2.3 은 남김 (구매 요청, 벽 약 2.2~2.6)
    inn=prof.translate((0,0,-2.6)).intersect(box(-92,40,-W/2+3,W/2-3,14,60)).cut(cyly(26.3,-W/2,W/2,0,zr)).cut(box(-27.5,40,-W/2,W/2,0,29))
    do=cq.Workplane('YZ',origin=(-20,0,21)).rect(74.6,26.6).workplane(offset=-52).circle(16.8).loft().union(cylx(16.8,-97,-70,0,21)).union(box(-27,-10,-37.3,37.3,7,34.3))
    for q in (cq.Workplane('YZ',origin=(-20,0,21)).rect(74.6,26.6).workplane(offset=-52).circle(16.8).loft(),cylx(16.8,-97,-70,0,21),box(-27,-10,-37.3,37.3,7,34.3)): inn=inn.cut(q)      # 22판: 하나씩 깎음 (do 는 합쳐지지 않아 오른쪽 벽이 없어졌었음)
    for y in (-83,0,83): inn=inn.cut(box(-100,40,y-.8,y+.8,0,60))
    hs=hs.cut(inn.intersect(OI))
    hs=hs.cut(cyly(23.0,W/2-7.5,W/2+1,0,zr))                       # +Y 끝으로 롤 빼는 구멍
    # 22판: 목 둘레를 높임 (앞 판은 x-95~-59 에서 공기 길 지붕이 열려 있었음). 고리 테를 덮개와 바닥 사이 홈에 가둠
    hp_=cylx(22.0,-95,-74,0,21).union(cq.Workplane('YZ',origin=(-74,0,21)).circle(22.0).workplane(offset=36).circle(13.0).loft()).intersect(box(-95,-38,-30,30,1.5,60))
    hs=hs.union(hp_).cut(cylx(14.5,-97,-72,0,21)).cut(duct).cut(cylx(16.4,-96,-87.5,0,21)).cut(cylx(17.9,-92.4,-89.5,0,21)).cut(roll)
    tab=lambda r0,r1,a,x0,x1:cq.Workplane('YZ',origin=(x0,0,21)).polyline([(0,0)]+[(r1*math.sin(math.radians(t)),r1*math.cos(math.radians(t))) for t in range(-a,a+1,2)]).close().extrude(x1-x0).cut(cylx(r0,x0-1,x1+1,0,21))
    hs=hs.cut(tab(17.0,19.6,52,-92.4,-89.5))                       # 좌우 40도에서 멈춤
    # 끝마개 잠금: 귀 셋 (20, 90, 160도), 넣는 자리에서 25도 돌림
    sec_=lambda r0,r1,a,w,y0,y1:cq.Workplane('XZ',origin=(0,y0,zr)).polyline([(0,0)]+[(r1*math.cos(math.radians(a+t*w/8)),r1*math.sin(math.radians(a+t*w/8))) for t in range(-8,9)]).close().extrude(-(y1-y0)).cut(cyly(r0,y0-1,y1+1,0,zr))
    for a in (20,90,160):
        hs=hs.cut(sec_(22.0,24.8,a-25,11,W/2-6.0,W/2+2)).cut(sec_(22.0,24.8,a-12.5,23.5,W/2-6.0,W/2-3.4))
    # 모터 받침 원판: 끝 벽 홈에 가둠 (조립: 위에서 덮개를 내림)
    U_=lambda R_,y0,y1:cyly(R_,y0,y1,0,zr).union(box(-R_,R_,y0,y1,10,zr))
    hs=hs.cut(U_(18.2,-W/2+2.8,-W/2+5.2)).cut(U_(13.0,-W/2+5,-W/2+8)).cut(box(-3.2,3.2,-W/2+2.8,-W/2+5.2,zr+15,zr+22.2))
    SP=box(-96,-72,-22.5,22.5,13.9,21)                             # 목 둘레만 나눔 면을 축 높이 (z21) 로
    top=box(-200,100,-200,200,14,80).cut(SP); cv=hs.intersect(top); bs=hs.intersect(box(-200,100,-200,200,-10,14).union(SP))
    for k,(x,y,zt) in enumerate(((-78,52,24.5),(-78,-52,24.5),(-42,114,31.5),(-42,-114,31.5))):
        cv=cv.union(cyl(3.8,14,60,x,y).intersect(prof)).cut(cyl(1.2,13,zt-1,x,y)); bs=bs.union(cyl(4.4,2.5,14,x,y)).cut(cyl(1.7,0,15,x,y)).cut(cyl(3.1,0,9.0,x,y))
        HSC.append(dict(id=f'S6_{k}',type='PT3.0x14',at=(x,y,9.0),dir=(0,0,1),head='fh_base',thread='fh_cover',L=14,grip=5.0))
    Q['fh_cover']=(cv,'ABS','#eceef1'); Q['fh_base']=(bs,'ABS','#1c1d20')
    core=cyly(16.0,-W/2+9,W/2-9,0,zr).cut(cyly(14.2,-W/2+8,W/2-9-3,0,zr))
    # 털 줄: 두 줄이 좌우 끝에서 가운데로 모이는 나선 (빗살·칼 없음, 법률 5절). 곧은 가위 길 하나: 털이 끊긴 폭 5, 양옆 낮은 턱
    HW=W/2-12
    def strip(r0,r1,w,ph):      # XZ 단면을 축 Y 로 비틀어 밀기 (좌우 대칭)
        o=None
        for sg in (-1,1):
            q=cq.Workplane('XZ').polyline([(r0,-w/2),(r1,-w/2),(r1,w/2),(r0,w/2)]).close().twistExtrude(-sg*HW,sg*100).rotate((0,0,0),(0,1,0),ph).translate((0,0,zr)); o=q if o is None else o.union(q)
        return o
    lane=box(15,30,-HW-1,HW+1,zr-3.7,zr+3.7); bor=cyly(14.2,-W/2,W/2,0,zr); br=None
    for ph in (40,220):
        core=core.union(strip(15.5,18.0,7.0,ph).cut(bor).cut(lane)); q=strip(15.8,21.0,4.0,ph).cut(lane); core=core.cut(q); br=q if br is None else br.union(q)
    for t in (-1,1): core=core.union(box(15.0,17.6,-HW,HW,zr+min(t*2.5,t*3.7),zr+max(t*2.5,t*3.7)).cut(bor))
    core=core.cut(cyly(8.0,W/2-12.2,W/2-8,0,zr))
    for a in (0,120,240): core=core.union(box(11.0,14.6,-W/2+86,-W/2+98,-1.5,1.5).rotate((0,0,0),(0,1,0),a).translate((0,0,zr)))      # 22판: 구동 원판과 맞무는 갈비
    Q['fh_core']=(core,'PAGF','#555b64'); Q['fh_bristle']=(br,'BRUSH','#33363b')
    mo=cyly(12.5,-W/2+14,-W/2+84,0,zr).union(cyly(2.5,-W/2+84,-W/2+91,0,zr)); dv=cyly(14.0,-W/2+84.2,-W/2+92,0,zr).cut(cyly(2.5,-W/2,W/2,0,zr))
    for a in (0,120,240): dv=dv.cut(box(10.7,15,-W/2+84,-W/2+93,-1.7,1.7).rotate((0,0,0),(0,1,0),a).translate((0,0,zr)))
    st=cyly(12.5,-W/2+5.0,-W/2+14.0,0,zr).union(cyly(18.0,-W/2+3.0,-W/2+5.0,0,zr)).union(box(-3,3,-W/2+3.0,-W/2+5.0,zr+14,zr+22)).cut(cyly(3.5,-W/2,-W/2+14,0,zr))
    for x in (-8,8):
        mo=mo.cut(cyly(1.25,-W/2+13,-W/2+23,x,zr)); st=st.cut(cyly(1.7,-W/2,-W/2+15,x,zr)).cut(cyly(3.1,-W/2,-W/2+8,x,zr))
        HSC.append(dict(id=f'S8_{x}',type='M3x14',at=(x,-W/2+8,zr),dir=(0,1,0),head='fh_motor_flange',thread='fh_motor',L=14,grip=6.0))
    Q['fh_motor']=(mo,'MOTOR','#8a8f98',118); Q['fh_drive']=(dv,'POM','#dddddd'); Q['fh_motor_flange']=(st,'PAGF','#333333')
    ec=cyly(22.8,W/2-7.2,W/2+.1,0,zr).union(cyly(4.0,W/2-12,W/2-7,0,zr)).union(cyly(24,W/2,W/2+1.5,0,zr)).cut(box(-11,11,W/2-.9,W/2+3,zr-1.2,zr+1.2)).union(pz([(-2,zr+17),(2,zr+17),(0,zr+20)],W/2+1.4,W/2+1.8))      # 22판 (디자인): 동전 홈 + 잠김 표시
    for a in (20,90,160): ec=ec.union(sec_(22.0,24.6,a,9,W/2-5.8,W/2-3.6))
    Q['fh_endcap']=(ec,'POM','#1c1d20')
    Q['fh_bearing']=(cyly(8.0,W/2-12,W/2-9,0,zr).cut(cyly(4.0,0,W/2,0,zr)),'STEEL','#999999') 
    # 목: Y축 피치 + X축 굴림
    nk=cylx(18.5,-112.5,-95.3,0,21).union(cylx(16.2,-96,-88.7,0,21)).union(cylx(17.7,-92.2,-89.7,0,21)).union(tab(16.5,19.4,12,-92.2,-89.7)).cut(cylx(14.5,-120,-80,0,21)).cut(cylx(15.2,-110.6,-108.6,0,21))      # 22판: 고리를 목과 한 부품으로, 테 (높이 1.5) 로 가둠
    Q['fh_neck_seal']=(cylx(16.2,-88.7,-87.5,0,21).cut(cylx(14.6,-90,-80,0,21)),'TPE','#222222')
    yoke=cyly(20,-26,26,-132,21).cut(cyly(16.5,-23,23,-132,21)).cut(cylx(14.5,-140,-100,0,21)).cut(box(-160,-115,-16,16,8,60))
    yoke=yoke.cut(box(-113,-100,-40,40,-10,60)).union(cylx(18.5,-116,-112.0,0,21).cut(cylx(14.5,-120,-90,0,21)))
    d=(-math.cos(math.radians(40)),0,math.sin(math.radians(40)))
    pl=cq.Plane(origin=(-132,0,21),xDir=(0,1,0),normal=d)
    def al(o,r,h,ri=0): 
        w=cq.Workplane(pl).workplane(offset=o).circle(r); w=w.circle(ri) if ri else w; return w.extrude(h)
    sp=al(23,20,18.5,15).union(al(41.4,20,36,17.25))
    sp=sp.cut(al(24.4,15.7,1.7)); sp=sp.union(cq.Workplane(pl).workplane(offset=23).rect(58,13).extrude(7).cut(al(20,15,30))).cut(al(24.4,15.7,1.7))
    for q in (-1,1):
        ear=cyly(6.5,min(q*26.1,q*29),max(q*26.1,q*29),-132,21).union(cq.Workplane(pl).center(q*27.55,0).rect(2.9,13).extrude(27))
        sp=sp.union(ear).cut(cyly(2.5,min(q*20,q*40),max(q*20,q*40),-132,21)); yoke=yoke.cut(cyly(2.5,min(q*20,q*40),max(q*20,q*40),-132,21)).union(cyly(1.8,min(q*25,q*35),max(q*25,q*35),-132,11.6)).union(cyly(2.4,min(q*34.1,q*35.2),max(q*34.1,q*35.2),-132,11.6))
        Q[f'fh_pivot_{"LR"[q>0]}']=(cyly(2.5,min(q*22.9,q*29.8),max(q*22.9,q*29.8),-132,21).union(cyly(4.0,min(q*21.7,q*22.9),max(q*21.7,q*22.9),-132,21)),'STEEL','#999999')      # 22판: 안쪽 머리 + 목 구멍에 누름
        Q[f'fh_wheel_{"LR"[q>0]}']=(cyly(11.5,min(q*30.3,q*36.6),max(q*30.3,q*36.6),-132,11.6).cut(cyly(1.9,-40,40,-132,11.6)).cut(cyly(5.2,min(q*33.9,q*40),max(q*33.9,q*40),-132,11.6)),'TPE','#222222'); Q[f'fh_wheel_cap_{"LR"[q>0]}']=(cyly(5.2,min(q*35.5,q*36.6),max(q*35.5,q*36.6),-132,11.6),'ABS','#1c1d20')      # 걸이를 가리는 마개, 바퀴에 눌러 끼움
    e=V(-132,0,21)+V(*d)*23
    R5=20/math.tan(math.radians(20)); path=cq.Workplane('XZ').moveTo(-112,21).threePointArc((-112-R5*math.sin(math.radians(20)),21+R5*(1-math.cos(math.radians(20)))),(-132+20*d[0],21+20*d[2])).lineTo(e.x,e.z)      # 22판: 고른 둥근 길 (앞 판은 안쪽이 접힘)
    yoke=yoke.cut(cq.Workplane('YZ',origin=(-112,0,21)).circle(14.4).sweep(path)).cut(cylx(15.2,-113,-108.6,0,21)).union(nk)
    Q['fh_yoke']=(yoke,'PAGF','#3a4048'); Q['fh_spigot']=(sp,'PAGF','#2f343b')
    e=V(-132,0,21)+V(*d)*23
    R5=20/math.tan(math.radians(20)); path=cq.Workplane('XZ').moveTo(-112,21).threePointArc((-112-R5*math.sin(math.radians(20)),21+R5*(1-math.cos(math.radians(20)))),(-132+20*d[0],21+20*d[2])).lineTo(e.x,e.z)      # 22판: 고른 둥근 길 (앞 판은 안쪽이 접힘)
    for s_ in (1,-1):
        ho=cq.Workplane('YZ',origin=(-112,0,21)).circle(14.3).circle(13.4).revolve(40,(-s_,R5),(s_,R5))
        if ho.val().BoundingBox().xmin<-140: break
    ho=ho.union(al(20,14.3,2.8,13.4)).union(al(22.8,15.0,1.7,13.4)).union(al(24.5,15.6,1.5,13.4)).union(al(26.0,15.0,1.9,13.4)).union(cylx(14.5,-112,-110.5,0,21).union(cylx(15.1,-110.5,-108.7,0,21)).union(cylx(14.5,-108.7,-105.9,0,21)).cut(cylx(13.4,-120,-100,0,21)))      # 22판: 토막마다 관으로
    Q['fh_hose']=(ho,'TPE','#444444',14)
    return Q
HEAD=headparts()
def head_place(s):
    """바닥 헤드를 봉 끝에 놓음: 40도 꼭지 방향 -> 봉 축(-X 방향)"""
    d=40.0; x1=WX0+WL+2
    s=s.translate((132,0,-21)).rotate((0,0,0),(0,1,0),-d)
    # 지금 꼭지 방향 = -X ; 꼭지 끝(77.4)이 봉 아래 끝 턱에 옴
    return s.translate((x1+77.4,0,ZW))
_kx=WX0+WL+36.4+NX; _t2=WX0+WL+2-NX-34.4
_rx=lambda s:s.rotate((0,0,ZW),(1,0,ZW),180)
def _spig(s):
    s=s.union(_rx(box(WX0+28.4+_t2,WX0+48+_t2,-5.5,5.5,ZW+18.5,ZW+24))).cut(_rx(box(WX0+27.4+_t2,WX0+46+_t2,-4.2,4.2,ZW+20.5,ZW+22.8))).cut(_rx(box(WX0+40+_t2,WX0+44+_t2,-1,1,ZW+18.3,ZW+21)))
    return s.cut(_rx(box(_kx-NX-17.4,_kx-NX-10.6,-4.2,4.2,ZW-18.8,ZW-15)))
for n,q in HEAD.items(): add(n,head_place(q[0]) if n!='fh_spigot' else _spig(head_place(q[0])),q[1],'바닥헤드',q[2],mass=q[3] if len(q)>3 else None)
def _hp(v,vec=False):
    a=math.radians(-40); x,y,z=v if vec else (v[0]+132,v[1],v[2]-21); X,Z=x*math.cos(a)+z*math.sin(a),-x*math.sin(a)+z*math.cos(a)
    return [X,y,Z] if vec else [X+WX0+WL+2+77.4,y,Z+ZW]
add('fh_contact',_rx(cq.Workplane(obj=P['wand_contact']['s'].translate(V(_t2,0,0)))) if 'wand_contact' in P else box(0,1,0,1,0,1),'PAGF','바닥헤드','#111111')
for q in HSC: SCREWS.append(dict(q,at=_hp(q['at']),dir=_hp(q['dir'],True)))
def mass(n):
    p=P[n]; return p['mass'] if p['mass'] is not None else p['s'].Volume()*RHO[p['mat']]*1e-3
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); os.makedirs(out+'/parts',exist_ok=True)
    A=cq.Assembly(name='VS1'); rows=[]
    for n,p in P.items():
        s=p['s']; A.add(s,name=n,color=cq.Color(p['vis'] if len(p['vis'])==7 else '#'+''.join(c*2 for c in p['vis'][1:])))
        cq.exporters.export(cq.Workplane(obj=s),f'{out}/parts/{n}.step'); cq.exporters.export(cq.Workplane(obj=s),f'{out}/parts/{n}.stl',tolerance=.05,angularTolerance=.15)
        rows.append(dict(name=n,grp=p['grp'],mat=p['mat'],vis=p['vis'],solids=len(s.Solids()),valid=s.isValid(),vol=round(s.Volume(),1),mass=round(mass(n),1),bb=[round(v,2) for v in (s.BoundingBox().xmin,s.BoundingBox().xmax,s.BoundingBox().ymin,s.BoundingBox().ymax,s.BoundingBox().zmin,s.BoundingBox().zmax)],cg=[round(v,1) for v in cq.Shape.centerOfMass(s).toTuple()]))
    A.export(out+'/VS1_assembly.step'); A.export(out+'/VS1_assembly.glb',tolerance=.1,angularTolerance=.2)
    json.dump(dict(parts=rows,screws=SCREWS),open(out+'/parts.json','w'),ensure_ascii=False,indent=1)
    g={}
    for r in rows: g[r['grp']]=g.get(r['grp'],0)+r['mass']
    hh=sum(v for k,v in g.items() if k not in('봉','바닥헤드')); print({k:round(v) for k,v in g.items()},'손본체',round(hh),'전체',round(sum(g.values())))
    print('여러 덩이:',[(r['name'],r['solids']) for r in rows if r['solids']!=1],'무효:',[r['name'] for r in rows if not r['valid']])
