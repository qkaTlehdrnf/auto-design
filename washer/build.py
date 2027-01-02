import sys,json,math,os
H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0)
import cadquery as cq, occvol
from spec import *
P={}   # name -> shape, group(F 고정/M 매달린 묶음/R 회전/D 문), rho, mat, color, kind
RHO=dict(steel=7.85e-6,sts=7.75e-6,al=2.70e-6,ppgf=1.14e-6,pp=0.95e-6,abs=1.05e-6,conc=2.4e-6,epdm=1.25e-6,glass=2.5e-6,cu=4.2e-6,pcb=1.9e-6)
def add(n,s,g,mat,color,proc='',kind='part',mass=None):
    if isinstance(s,cq.Workplane): s=s.val() if s.size()==1 else cq.Compound.makeCompound(s.vals())
    assert n not in P,n
    assert s.isValid(),('invalid',n)
    P[n]=dict(s=s,g=g,mat=mat,color=color,proc=proc,kind=kind,m=mass if mass is not None else s.Volume()*RHO[mat])
V=cq.Vector
_c0,_f0=cq.Shape.cut,cq.Shape.fuse
def _cut(self,*t,tol=None):
    if isinstance(self,cq.Compound) and len(self.Solids())==1: self=self.Solids()[0]
    for k in (None,1e-4,1e-3):
        try:
            r=_c0(self,*t,tol=k)
            if r.isValid() and r.Volume()>0: return r
        except Exception: pass
    raise RuntimeError('cut 실패')
cq.Shape.cut=_cut; cq.Compound.cut=_cut
def box(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(r,p0,p1):
    a=V(*p1)-V(*p0); return cq.Solid.makeCylinder(r,a.Length,V(*p0),a.normalized())
def yc(r,y0,y1,x=CX,z=CZ): return cyl(r,(x,y0,z),(x,y1,z))
def yt(ro,ri,y0,y1,x=CX,z=CZ): return yc(ro,y0,y1,x,z).cut(yc(ri,y0-1,y1+1,x,z))
def U(*s):
    a=s[0]
    for o in s[1:]:
        v0=a.Volume()
        for k in (None,1e-4,1e-3):
            try:
                r=a.fuse(o,tol=k)
                if r.isValid() and r.Volume()>=v0-1: break
            except Exception: r=None
        assert r is not None and r.Volume()>=v0-1,'fuse 실패'
        a=r
    try:
        c=a.clean()
        if c.isValid() and abs(c.Volume()-a.Volume())<1e-3*a.Volume(): a=c
    except Exception: pass
    return a
def rev(pts,x=CX,z=CZ):
    """(r,y) 다각형을 드럼 축(Y) 둘레로 회전"""
    w=cq.Workplane('XY').polyline([(r,y) for r,y in pts]).close().revolve(360,(0,0,0),(0,1,0)).val()
    return w.translate(V(x,0,z))
def pol(r,a,x=CX,z=CZ): a=math.radians(a); return (x+r*math.cos(a),z+r*math.sin(a))  # a: 오른쪽 0, 위 90
def prism_xz(pts,y0,y1): return cq.Workplane('XZ',origin=(0,y0,0)).polyline(pts).close().extrude(-(y1-y0)).val()
def sweep(pts,r,ri=None):
    path=cq.Workplane('XY').newObject([cq.Wire.assembleEdges([cq.Edge.makeSpline([V(*p) for p in pts])])])
    t=V(*pts[1])-V(*pts[0]); pl=cq.Plane(origin=pts[0],normal=t.toTuple())
    w=cq.Workplane(pl).circle(r)
    if ri: w=w.circle(ri)
    return w.sweep(path,isFrenet=False).val()
WHITE='#F4F4F2';INK='#22262B';GLASS='#0C0D0F';STEEL='#B9BDC1';GREY='#8D9298';CONC='#A9A59D';TUBC='#D9DEE3';RUB='#3A3D40'
SCR=[]   # 나사: 이름, 규격, p(머리 밑), 축, d, L, 잡는 부품, 물리는 부품
def screw(n,spec,p,ax,d,L,clamp,into,g,hd=None,hh=None):
    a=V(*ax).normalized(); p=V(*p); hd=hd or d*1.9; hh=hh or d*0.6
    s=U(cq.Solid.makeCylinder(d/2,L,p,a),cq.Solid.makeCylinder(hd/2,hh,p-a*hh,a))
    SCR.append(dict(name=n,spec=spec,p=p.toTuple(),ax=a.toTuple(),d=d,L=L,clamp=clamp,into=into,g=g,s=s))
# ================= R 회전체
t=T_DR
add('drum_shell',rev([(R_DR,Y_DF),(R_DR+t,Y_DF),(R_DR+t,Y_DE),(R_DR,Y_DE)]),'R','sts',STEEL,'STS430J1L 0.6, 말아 겹친 이음(seam), 구멍 Ø3.5 피치 14 (구멍은 메시 부분 모델에서 셈, CAD 통 모양은 민면)')
add('drum_front',rev([(R_DO,Y_DF+6),(R_DO+t,Y_DF-8),(R_DO+8,Y_DF-8),(R_DO+18,Y_DF-.8),(R_DR,Y_DF-.8),(R_DR,Y_DF),(R_DO+17.5,Y_DF),(R_DO+7.5,Y_DF-7.2),(R_DO+1.4,Y_DF-7.2),(R_DO+.8,Y_DF+6)]),'R','sts',STEEL,'STS430 0.8 프레스, 앞 입 말음')
add('drum_back',rev([(0,Y_DB-22),(80,Y_DB-22),(190,Y_DB),(R_DR,Y_DB),(R_DR,Y_DB+.8),(189.84,Y_DB+.8),(79.84,Y_DB-21.2),(0,Y_DB-21.2)]),'R','sts',STEEL,'STS430 0.8 프레스, 가운데 22 원뿔 오목 (스파이더 팔을 깊게)')
for i in range(3):
    a=90+120*i
    l=cq.Workplane('XZ',origin=(CX,Y_DF+12,CZ)).polyline([(R_DR-.1,-42),(R_DR-38,-14),(R_DR-44,0),(R_DR-38,14),(R_DR-.1,42)]).close().extrude(-(Y_DB-Y_DF-24)).val()
    l=l.intersect(yc(R_DR-.05,0,600)).cut(cq.Workplane('XZ',origin=(CX,Y_DF+15,CZ)).polyline([(R_DR+2,-38),(R_DR-35,-12),(R_DR-41,0),(R_DR-35,12),(R_DR+2,38)]).close().extrude(-(Y_DB-Y_DF-30)).val())
    add(f'lifter_{i+1}',l.rotate(V(CX,0,CZ),V(CX,1,CZ),-a),'R','pp',INK,'PP 사출, 드럼 밖에서 걸어 끼움 + 나사 1')
# 스파이더: 허브 + 팔 3 (ㄷ 단면) + 끝 발
def arm():
    # 옆 벽 2 + 뒤 웹. 반지름 x, 폭 z, 깊이 y. 앞면은 오목을 따라감
    # 1차 안 (팔 뿌리 깊이 13 mm, 1.1 kg) 은 269 MPa·드럼 앞 10 mm 처짐으로 불합격 -> 뒤 판을 원뿔로 바꿔 깊이 35 mm
    ys=[(22,Y_DB-20.6),(79,Y_DB-20.6),(189,Y_DB+1.6),(192,Y_DB+.82),(R_DR-1.6,Y_DB+.82),(R_DR-1.6,Y_DE-1),(62,Y_DB+17),(56,Y_DB+9),(22,Y_DB+9)]
    full=cq.Workplane('XY',origin=(0,0,-30)).polyline(ys).close().extrude(60).val()
    inner=[(50,Y_DB-13),(77,Y_DB-13),(187,Y_DB+9),(228,Y_DB+8.4),(228,Y_DE+9),(50,Y_DE+9)]
    a_=full.cut(cq.Workplane('XY',origin=(0,0,-22)).polyline(inner).close().extrude(44).val())
    return a_.cut(box(222,232,Y_DB+9,Y_DE,-22,-19)).cut(box(222,232,Y_DB+9,Y_DE,19,22))
SPA=[30,150,270]
arms=[arm().rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)) for a in SPA]
hub=rev([(0,Y_DB-20.6),(52,Y_DB-20.6),(52,Y_DB+9),(28,Y_DB+10),(0,Y_DB+10)])
shaft=U(yc(17,Y_DB-18,Y_DB+10),yc(21,Y_DB+10,473.9),yc(15,473.9,552.6),yc(9.97,552.6,566.5)).cut(yc(4.2,545,570))
sp=U(hub,*arms).intersect(yc(R_DR-1.6,0,600)).cut(yc(17,Y_DB-18,Y_DB+12)).cut(rev([(0,Y_DB-30),(0,Y_DB-21.1),(79.84,Y_DB-21.1),(189.84,Y_DB+.84),(250,Y_DB+.84),(250,Y_DB-30)]))
for a in SPA:    # 끝 발의 반지름 나사 구멍 2개씩 (M6)
    for dz in (-16,16):
        p=V(R_DR-22,Y_DB+12,dz); c=cq.Solid.makeCylinder(2.75,30,p,V(1,0,0)).rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)); sp=sp.cut(c)
        q=cq.Vector(R_DR+t,Y_DB+12,dz); rr=math.radians(a)
        pt=(CX+q.x*math.cos(rr)-dz*math.sin(rr),Y_DB+12,CZ+q.x*math.sin(rr)+dz*math.cos(rr))
        screw(f'scr_spider_{a}_{"a" if dz<0 else "b"}','M6x20 STS A2-70, 알루미늄 탭 1.5d 이상 + 절연 와셔',pt,(-math.cos(rr),0,-math.sin(rr)),6,19,['drum_shell'],'spider','R',hd=13,hh=3)
add('spider',sp,'R','al',GREY,'ADC12 다이캐스트 + 전착 도장 (염소계 세제 부식: 팔 안쪽 물 빠짐)')
add('shaft',shaft,'R','steel','#C9CCCF','SCM440 QT, 스파이더에 넣어 주조(널링), 실 자리에 STS 부시')
pul=U(yt(PUL_R,PUL_R-9,Y_BELT-9,Y_BELT+9),yt(27,10,553.05,Y_BELT+6),yt(19.5,15.05,550.02,553.1),*[box(18,PUL_R-5,Y_BELT-4,Y_BELT+3,-11,11).rotate(V(0,0,0),V(0,1,0),-k*60).translate(V(CX,0,CZ)) for k in range(6)])
add('pulley',pul,'R','al',GREY,'ADC12, 폴리 V J형 6산')
screw('scr_pulley','M8x25 10.9 + 접시 와셔, 나사 고정제',(CX,Y_BELT+6,CZ),(0,-1,0),8,22,['pulley'],'shaft','R',hd=24,hh=6)
for a in SPA:   # 뒤 판 - 팔 접시 나사 (드럼 안쪽 면과 같은 면)
    rr=math.radians(a); x,z=CX+204*math.cos(rr),CZ+204*math.sin(rr)
    screw(f'scr_back_{a}','M5x16 접시 (머리 Ø9.2) STS A2-70, 알루미늄 탭, 뒤 판은 보조개',(x,Y_DB+2.2,z),(0,1,0),5,13.9,['drum_back'],'spider','R',hd=5.2,hh=.05)
    con=lambda r0,y0,r1,y1:rev([(0,y0),(r0,y0),(r1,y1),(0,y1)],x,z)
    SCR[-1]['s']=U(yc(2.5,Y_DB+2,Y_DB+16.1,x,z),con(4.6,Y_DB+.1,2.45,Y_DB+2.25))
    P['drum_back']['s']=U(P['drum_back']['s'].cut(yc(4.9,Y_DB-1,Y_DB+2,x,z)),con(5.25,Y_DB+.0,2.9,Y_DB+2.95).intersect(yc(9,Y_DB,Y_DB+2.9,x,z))).cut(con(5.9,Y_DB-1.15,2.6,Y_DB+2.15)).cut(yc(2.75,Y_DB,Y_DB+4,x,z))
    P['spider']['s']=U(P['spider']['s'],yc(6.5,Y_DB+7,Y_DB+15,x,z)).cut(con(5.5,Y_DB+.7,3.1,Y_DB+3.1))
    P['spider']['s']=P['spider']['s'].cut(yc(2.1,Y_DB,Y_DB+20,x,z))
# ================= M 매달린 묶음
# 수조 앞
RC,RP=R_TB-.8,R_TB+.9   # 안반지름: 닫힌 끝, 이음 면 (빼기 각 0.5도)
FL=271.0                  # 이음 테 옆 끝 (외장 틈)
def outl(o,y0,y1):        # 이음 면 윤곽 (둥근 통 + 히터통) 을 o 만큼 밖으로
    b=cq.Workplane('XZ',origin=(0,y0,0)).center((SX0+SX1)/2,(SZ+3-o+CZ-190)/2).rect(SX1-SX0-6+2*o,CZ-190-SZ-3+o).extrude(-(y1-y0)).edges('|Y and <Z').fillet(3+o if o>0 else 3).val()
    return yc(RP+o,y0,y1).fuse(b)
def taper(x0,x1,z0,z1,ybig,ysmall):   # 이음 면 쪽이 넓은 빼기 각 0.5도 상자
    d=abs(ysmall-ybig); k=d*math.tan(math.radians(.5))
    w=cq.Workplane('XZ',origin=(0,ybig,0)).center((x0+x1)/2,(z0+z1)/2).rect(x1-x0,z1-z0).workplane(offset=-(ysmall-ybig)).rect(x1-x0-2*k,z1-z0-2*k).loft(combine=True); return w.val()
def rcor(w,R=3.0):   # 안쪽 아래 모서리 둥글림 (이음 고무 홈과의 벽이 모서리에서 0.16 mm 로 얇아지던 것)
    e=[q for q in w.Edges() if q.BoundingBox().ymax-q.BoundingBox().ymin>20 and q.BoundingBox().zmax<SZ+12]; assert len(e)==2,len(e)
    return w.fillet(R,e)
SX0,SX1,SZ=205.0,395.0,148.0      # 히터 자리 (아래로 내민 통)
tf=rev([(R_TO,Y_TF-14),(R_TO+4,Y_TF-14),(R_TO+4,Y_TF),(RC+3,Y_TF),(RP+3,Y_TS-6),(R_TB+16,Y_TS-6),(R_TB+16,Y_TS),(RP,Y_TS),(RC,Y_TF+3),(R_TO,Y_TF+3)])
ZT=CZ-190
MID=rev([(0,0),(RC+1.5,0),(RC+1.5,Y_TF),(RP+1.5,Y_TS),(RC+1.5,Y_TR),(RC+1.5,600),(0,600)])   # 벽 두께 가운데 (덧붙이는 살은 여기까지 파고듦)
sump_o=taper(SX0,SX1,SZ,ZT,Y_TS,Y_TF+2); sump_i=rcor(taper(SX0+3,SX1-3,SZ+3,ZT-3,Y_TS+.01,Y_TF+5)).fuse(box(SX0+5,SX1-5,Y_TS-1,Y_TS+1,SZ+4,ZT-3))
tf=U(tf,sump_o.cut(MID),outl(8.1,Y_TS-6,Y_TS).cut(outl(.02,Y_TS-7,Y_TS+1))).cut(sump_i.cut(yc(R_TB-1,0,600)))
tf=tf.cut(box(250,350,Y_TF-1,Y_TF+6,158,180))    # 히터 꽂는 구멍
tf=U(tf,cyl(16.3,(160,180,652),(152,180,671)).cut(MID)).cut(cyl(14,(168,180,633),(151,180,673.4)))
tf=U(tf,cyl(19,(350,150,SZ-22),(350,150,SZ+3))).cut(cyl(16,(350,150,SZ-23),(350,150,SZ+6)))  # 배수구
# 수조 뒤
HB=50.5   # 베어링통 둘레 수지 4.5 mm
wall=[(RP,Y_TS),(R_TB+16,Y_TS),(R_TB+16,Y_TS+8),(RP+3,Y_TS+8),(RC+3,Y_TR+4),(HB,Y_TR+1),(HB,553.5),(38,553.5),(38,463.5),(HB,463.5),(58,Y_TR-2.5),(RC,Y_TR)]
tr=rev(wall)
ribs=[]
for k in range(12):
    a=15+30*k
    q=cq.Workplane('XY',origin=(0,0,-2.4)).polyline([(48,Y_TR-1),(R_TB+2,Y_TR+2.2),(R_TB+2,Y_TR+20),(150,Y_TR+50),(48,Y_TR+68)]).close().extrude(4.8).val()
    ribs.append(q.rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)))
ribs+=[yt(152,148.5,Y_TR+.7,Y_TR+44),yt(RC+3.2,RC+.1,Y_TR+2,Y_TR+20),yt(208,205,Y_TR+1.3,Y_TR+26)]
sump_r=taper(SX0,SX1,SZ,ZT,Y_TS,452).cut(MID)
tr=U(tr,*ribs,sump_r,outl(8.1,Y_TS,Y_TS+8).cut(outl(.02,Y_TS-1,Y_TS+9))).cut(rcor(taper(SX0+3,SX1-3,SZ+3,ZT-3,Y_TS-.01,449)).fuse(box(SX0+5,SX1-5,Y_TS-1,Y_TS+1,SZ+4,ZT-3)).cut(yc(R_TB-1,0,600)))
# 이음 고무: 뒤 홈 3.4 x 4.2, 안쪽 입술 1.8, 앞 혀 2.8 x 1.8, 둥근 줄 지름 3.0 (눌림 20 %, 홈 채움 87 %), 풀 때마다 새 줄
tr=tr.cut(outl(5.2,Y_TS-.01,Y_TS+4.2).cut(outl(1.8,Y_TS-1,Y_TS+5)))
SEAL=outl(4.85,Y_TS+1.8,Y_TS+4.2).cut(outl(2.15,Y_TS+1,Y_TS+5))
# 이음 나사: 머리는 뒤 (서비스: 앞·위를 안 떼고 뒤에서만 풀림), 앞 수조 보스에 물림
BA=[28,50,72,94,116,138,152,208,228,312,332]; ZL=142.0; tubscr=[]
for a in BA: tubscr.append((f'scr_tub_{a}',*pol(R_TB+10.4,a),a==208))
for sx in (SX0-9.5,SX1+9.5): tubscr.append((f'scr_tub_s{int(sx)}',sx,190.0,False))
for sx in (255,345): tubscr.append((f'scr_tub_b{sx}',sx,ZL-.8,False))
pads=[]; holes=[]
for nm,x,z,air in tubscr:
    pads.append(yc(6.6,Y_TS-19,Y_TS-1,x,z).cut(MID).cut(box(SX0+1.5,SX1-1.5,0,600,SZ+1.5,300))); holes.append(yc(2.1,Y_TS-17,Y_TS+1,x,z))
    tr=U(tr,yc(6.6,Y_TS,Y_TS+8,x,z).cut(outl(6,Y_TS-1,Y_TS+9))).cut(yc(2.8,Y_TS-1,Y_TS+9,x,z))
    yh=Y_TS+8+(3 if air else 0); screw(nm,'PT5x25 (뒤에서, PP-GF30 보스)',(x,yh,z),(0,-1,0),5,25,['tub_rear'],'tub_front','M',hd=10,hh=3)
for p_,h_ in zip(pads,holes): tf=U(tf,p_).cut(h_)
# 베어링통 (알루미늄, 둘레 홈 셋 + 홈을 끊는 살 6 = 빠짐·돌림 막이)
bh=yc(46,BF['y0'],551).cut(yc(36,BF['y0']-1,BF['y0']+19.2)).cut(yc(36,BR['y0'],553)).cut(yc(30,480,540))
for y in (490,509,528):
    g=yt(47,43,y,y+5)
    for k in range(6): g=g.cut(box(40,50,y-1,y+6,-4,4).rotate(V(0,0,0),V(0,1,0),-60*k).translate(V(CX,0,CZ)))
    bh=bh.cut(g)
tr=U(tr,yt(47,37,BF['y0'],551)).cut(bh).cut(yc(37.999,BF['y0']-.01,551.01)).cut(yt(HB-4,42,463,BF['y0']-4))
add('bearing_housing',bh,'M','al',GREY,'ADC12 인서트, 100 °C 로 데워 수조 사출에 넣음. 홈 셋 (깊이 3, 폭 5) + 돌림 막이 살 6. 베어링 자리 둘은 성형 뒤 한 번 물려 가공: 죔 0.05~0.08, 동축 0.03')
add('bearing_front',yt(36,15,BF['y0'],BF['y0']+19),'M','steel','#DADDE0','표준품 6306-2RS C3',mass=.35)
add('bearing_rear',yt(36,15,BR['y0'],BR['y0']+19),'M','steel','#DADDE0','표준품 6306-2RS C3',mass=.35)
add('bearing_spacer',yt(19.5,15.05,BF['y0']+19,BR['y0']),'R','steel',GREY,'안쪽 고리 사이 통: 풀리 나사로 축 어깨부터 풀리까지 한 줄로 조임')
add('shaft_seal',yt(37.95,21.2,*Y_SEAL),'M','epdm',RUB,'NBR 3입술 42x76x9.5 급 (앞 베어링 Ø72 가 지나게 바깥을 키움), 수조 자리는 성형 뒤 가공 (죔 0.2~0.3)')
add('tub_gasket',SEAL,'M','epdm',RUB,'수조 이음 고무 줄 Ø3.0 한 바퀴 (낱개 교체, 접착 없음)')
for sg in (-1,1):       # 나사를 못 두는 옆 구간을 밖에서 무는 클립
    for dz in (-50,50):
        c=box(CX+267.4,CX+FL+.85,Y_TS-6.85,Y_TS+8.85,CZ+dz-14,CZ+dz+14).cut(box(CX+260,CX+FL+.05,Y_TS-6.05,Y_TS+8.05,CZ+dz-20,CZ+dz+20))
        add(f'tub_clip_{"R" if sg>0 else "L"}{"b" if dz<0 else "t"}',c if sg>0 else c.mirror('YZ',V(CX,0,0)),'M','steel',STEEL,'스프링강 0.8 클립, 옆에서 밀어 끼움')
# 걸이 귀·댐퍼 귀·모터 귀
def lug(a,y,r0=R_TB+1,r1=R_TB+22,w=7,rh=4.1):
    x0,z0=pol(r0,a);x1,z1=pol(r1,a); l=box(0,r1-r0+6,y-w,y+w,-9,9).rotate(V(0,0,0),V(0,1,0),-a).translate(V(x0,0,z0))
    return l.cut(cyl(rh,(x1,y-w-1,z1),(x1,y+w+1,z1)))
Y_SP_=Y_SP-3; A_SP=40; A_DM=(232,308)
SPT=[pol(R_TB+22,A_SP),pol(R_TB+22,180-A_SP)]
tf=U(tf,lug(A_SP,Y_SP),lug(180-A_SP,Y_SP)) 
DMT=[]; sump_i=sump_i.fuse(yc(R_TB-1,Y_TF+5,Y_TS))
for a in A_DM:
    tf=U(tf,lug(a,Y_DM[0],r1=R_TB+20).cut(sump_i)); tr=U(tr,lug(a,Y_DM[1],r1=R_TB+20).cut(box(SX0+1,SX1-1,Y_TS-1,449,SZ+3,CZ-200)))
MX,MZ=MOT
mb=[]
for dx,dz in ((-68,26),(40,66),(-75,-25)):
    px,pz=MX+dx,MZ+dz
    mb.append((px,pz))
    dd=V(px-CX,0,pz-CZ); q=dd.normalized()*(R_TB+1.5); 
    tr=U(tr,cyl(9 if dx>-75 else 2,(CX+q.x,455,CZ+q.z),(CX+q.x,478,CZ+q.z)),yc(10.5,455,478,px,pz),box(-9 if dx>-75 else -2,9 if dx>-75 else 18,455,478,0,(dd-q).Length).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(px-(CX+q.x),pz-(CZ+q.z)))).translate(V(CX+q.x,0,CZ+q.z)))
    
tr=tr.cut(rev([(0,Y_TS-1),(RP-.03,Y_TS-1),(RC+.07,Y_TR-12),(0,Y_TR-12)]))
for i,(px,pz) in enumerate(mb):
    tr=tr.cut(yc(5.55,450,480,px,pz)); add(f'motor_sleeve_{i+1}',yt(5.5,3.2,454.95,478,px,pz),'M','steel',STEEL,'강 통 (수지가 눌려 풀리지 않게), 수조에 압입')
# 윗 추 자리, 운송 볼트 자리
TBX=[pol(228,a) for a in (120,60,210)]   # 갈비(15+30k도) 사이: 갈비를 구멍이 끊으면 응력이 몰림 (1차 해석 34.7 MPa)
for a in (120,60,210): tr=U(tr,box(206,R_TB+2,Y_TR+1.8,Y_TR+9,-2,2).rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)))
for x,z in TBX[:3]: tr=U(tr,yc(11,Y_TR-.5,Y_TR+26,x,z)).cut(yc(4.93,Y_TR+10.3,Y_TR+27,x+.07,z+.05))
TBX=TBX[:3]
# 윗 추 (콘크리트) 보스 4
CW=(168.0,452.0,112.0,268.0)
tr=tr.cut(yc(63,437,537,MX,MZ))
for px,pz in mb: tr=tr.cut(yc(14,440,454.9,px,pz))
side=box(0,CX-FL,Y_TS-20,Y_TS+8.5,250,640).fuse(box(CX+FL,600,Y_TS-20,Y_TS+8.5,250,640)); tf=tf.cut(side); tr=tr.cut(side)
tf=U(tf,outl(4.9,Y_TS-.5,Y_TS+1.8).cut(outl(2.1,Y_TS-1,Y_TS+2)))
add('tub_front',tf,'M','ppgf',TUBC,'PP-GF30 사출')
add('tub_rear',tr,'M','ppgf',TUBC,'PP-GF30 사출 + 알루미늄 베어링통 인서트')
# 앞 추 (아래 반달 2개) 콘크리트
_=0
def ringsec(a0,a1,r0,r1,y0,y1):
    n=24; pts=[pol(r1,a0+(a1-a0)*i/n) for i in range(n+1)]+[pol(r0,a1-(a1-a0)*i/n) for i in range(n+1)]
    return prism_xz(pts,y0,y1)
CWF=[('L',98,262),('R',-82,82)]
_c=lambda y,dz,r:cq.Wire.makeCircle(r,V(CX,y,CZ+dz),V(0,1,0))
CWR=cq.Solid.makeLoft([_c(Y_TF-45,26,185.5),_c(64,3.5,185.5)],True)
for nm,a0,a1 in CWF:
    c=ringsec(a0,a1,186,263,Y_TF-52,Y_TF-.5).cut(yc(188.7,0,Y_TF)).cut(yc(217,0,Y_TF-44.5)).cut(rev([(0,Y_TF-60),(208,Y_TF-60),(208,Y_TF-40.5),(192.5,Y_TF-32),(191,Y_TF-22),(0,Y_TF-22)]))   # 안쪽 188: 문 고무 접힘이 비켜도 3 mm 넘게 남게; 앞 모서리는 뒤 조임 테로 손이 들어가게 비스듬히; 문 구멍 골 뒤는 7 더 비움; 그 무게는 바깥 258 -> 263 으로 채움
    c=c.cut(CWR)   # 위쪽: 수조가 물로 34 mm 내려앉을 때 고무 접힘 길
    c=c.cut(box(0,600,0,Y_TF-43.5,100,CZ-130))   # 가득 찼을 때 앞 아래가 앞판 쪽으로 기울어 6 mm 깎음
    c=c.cut(box(240,360,0,90,140,200)).cut(box(30,126,0,58,384,524))
    c=c.cut(box(486,600,0,35.6,CZ-122,CZ+122))   # 경첩 보강 상자 (뒤 끝 y16.6) 가 비킬 자리
    for a in ((115,180,240) if nm=='L' else (-60,0,65)):
        x,z=pol(220,a); c=c.cut(yc(4.2,0,Y_TF,x,z)).cut(yc(9,0,Y_TF-22,x,z)).cut(yc(7.6,Y_TF-7.3,Y_TF,x,z))
        P['tub_front']['s']=U(P['tub_front']['s'],yc(7,Y_TF-7,Y_TF+9,x,z)).cut(yc(2.6,Y_TF-8,Y_TF+8,x,z))
        screw(f'scr_cwf_{nm}{a}','PT6x30 + 와셔',(x,Y_TF-22,z),(0,1,0),6,30,[f'cw_front_{nm}'],'tub_front','M',hd=15,hh=4)
    add(f'cw_front_{nm}',c,'M','conc',CONC,'콘크리트 2.4')
ct=box(CW[0],CW[1],CW[2],CW[3],CZ+200,CZ+370).cut(yc(R_TB+9,0,600)).cut(yc(R_TB+18,259,300))
pts_b=[(226,135),(412,135),(226,246),(412,246)]
add('cw_top',ct,'M','conc',CONC,'콘크리트 2.4, 위 추')
# 벨로즈, 히터, 모터, 벨트
# 문 고무 (유리 테두리 접촉 꼴은 닫힌 상태): 앞은 앞판 입술 (반지름 184.2~185, 앞으로 꺾임) 을 물고, 혀는 유리 원뿔에 닿고, 뒤는 수조 목을 물음
LIPR,CHR=184.2,200.0
def gasket(tip):   # tip: 유리에 닿는 혀 끝의 반지름 몫 (0 = 닫힌 꼴, 음수 = 눌리기 전)
    g=[(188,14.6),(188,13.7),(187,13.5),(187,11),(188,10.8),(188,7.2),(178,7.2),(167,16.6),(146.73+tip,31),(145.83+tip,34),(167.9,22.9),(169.45,22.9),(170.2,22.4),(182.4,25.1),(182.4,30.4),(170.2,39.0),(170.2,48.2),(179.2,57),(179.2,61),(170,65.5),(170,77),(171.95,77),(171.95,67.95),(176.05,67.95),(176.05,79.5),(179.5,79.5),(179.5,76),(178,75.8),(178,73.2),(179.5,73),(179.5,65),(181.7,62),(181.7,56),(172.4,47.5),(172.4,40.8),(184,32.2),(184,24),(173,21.3),(180,16.7),(182.5,15.6),(184.15,15.9),(184.15,8.95),(185.05,8.95),(185.05,14.6)]
    if tip:   # 눌리기 전 꼴에만: 홈 바깥 다리의 둥근 줄 (높이 0.5, 폭 1.0) 둘씩, 조임 테 양옆. 끼우면 납작해짐
        rib=lambda r,y:[(r,y-.5),(r-.35,y-.35),(r-.5,y),(r-.35,y+.35),(r,y+.5)]
        k=g.index((176.05,79.5)); g[k:k]=rib(176.05,72)+rib(176.05,76); g=g[:-1]+rib(185.05,10.5)+rib(185.05,13.5)+g[-1:]
    return rev(g)
add('door_gasket',gasket(0),'B','epdm','#6E7378','EPDM 경도 50 (A), 닫힌 꼴로 그림 (혀 끝은 눌리기 전 안쪽으로 5.2 더). 앞판 입술과 수조 목을 물고 조임 테 둘. 아래 접힘에 남는 물은 닦아야 함')
cq.exporters.export(cq.Workplane(obj=gasket(-5.2)),H0+'/cad/door_gasket_free.step')
add('gasket_clamp_front',U(yt(189.55,187.05,11.05,13.45),cq.Workplane('YZ',origin=(285,12.2,CZ-191.4)).circle(3).extrude(30).val(),*[yc(1,6.7,10.5,x,CZ-191.8) for x in (286,314)]),'F','sts',INK,'앞 조임 테: 검은 피막 스테인리스 선 Ø2.5 + 검은 당김 스프링 (가장 아래), 문을 열고 앞에서 벗김. 스프링 끝 고리는 앞을 봄 (갈고리로 걸게)')
add('gasket_clamp_tub',U(yt(180.55,178.05,73.25,75.75),cq.Workplane('YZ',origin=(285,74.5,CZ-182.6)).circle(2.9).extrude(30).val(),*[yc(1,67,73,x,CZ-184) for x in (286,314)]),'M','sts',STEEL,'수조 쪽 조임 테: 스테인리스 선 Ø2.5 + 당김 스프링 (아래, 앞추가 없는 자리). 스프링 고리는 앞을 보게 끼움 (드라이버를 걸어 빼는 쪽)')
hz=167.0
add('heater',U(cyl(4,(262,Y_TF+2,hz),(262,435,hz)),cyl(4,(338,Y_TF+2,hz),(338,435,hz)),box(258,342,431,439,hz-4,hz+4),box(252,348,Y_TF-3.5,Y_TF+2.9,159.5,178.5)),'M','sts','#9AA0A6','시즈 히터: 230 V 2,000 W / 120 V 1,000 W (권선만 다름), 온도 퓨즈 2, NTC 일체',mass=.45)
P['tub_front']['s']=P['tub_front']['s'].cut(yc(6,Y_TF-1,Y_TF+8,376,169))
add('water_ntc',U(yc(3,Y_TF-12,Y_TF+32,376,169),yc(6,Y_TF-8,Y_TF-1.6,376,169)),'M','sts',STEEL,'물 온도 센서 NTC (히터와 따로, 히터 마개 끝에서 28): 히터 안 센서와 서로 견줌',mass=.012)
add('ntc_grommet',U(yt(8.5,3.02,Y_TF-1.5,Y_TF+1.95,376,169),yt(5.95,3.02,Y_TF+1.9,Y_TF+5.1,376,169),yt(7.5,3.02,Y_TF+5.05,Y_TF+8,376,169)),'M','epdm',RUB,'센서 고무 마개, 안에서 부풀어 걸림')
add('heater_seal',box(250.05,349.95,Y_TF+.05,Y_TF+2.9,157.55,179.95).cut(box(251.98,348.02,Y_TF-1,Y_TF+4,159.48,178.52)).cut(P['tub_front']['s']),'M','epdm',RUB,'히터 마개 고무 (가운데 나사를 조이면 부풂)')
mot=U(yc(60,438,536,MX,MZ),yc(8,536,545,MX,MZ)); ears=[]
for px,pz in mb:
    dd=V(px-MX,0,pz-MZ); ears.append(box(-10,10,442,454.7,40,dd.Length+9).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(dd.x,dd.z))).translate(V(MX,0,MZ)))
mot=U(mot,*ears)
for px,pz in mb: mot=mot.cut(yc(2.5,430,460,px,pz)); screw(f'scr_motor_{int(px)}','M6x35 8.8, 뒤에서 넣어 모터 귀 탭에 (벨트만 빼면 풀림)',(px,478,pz),(0,-1,0),6,35,['tub_rear'],'motor','M',hd=13,hh=4)
add('motor',mot,'M','steel','#5E646B','BLDC(PMSM), 정격 700 W 연속·최대 15,000 rpm, 1,400 rpm 탈수에서 선간 꼭지 역기전력 420 V 이하 (토크 상수 0.23 N·m/A 이하), 권선 온도 NTC. 베어링은 안 닿는 실이나 강 덮개 (허용 19,000 rpm 이상; 탈수 1,400 에서 모터 약 14,700 rpm), 접촉 고무 실 금지 (한도 12,000~13,000)',mass=4.2)
add('motor_pulley',yt(MP_R,7.5 if False else 8,Y_BELT-12,Y_BELT+12,MX,MZ) if False else yc(MP_R,545,Y_BELT+10,MX,MZ),'M','steel',GREY,'소결강, 모터 축에 압입')
d=math.hypot(MX-CX,MZ-CZ); ux,uz=(MX-CX)/d,(MZ-CZ)/d
def beltloop(o):
    r1,r2=PUL_R+o,MP_R+o; th=math.acos((r1-r2)/d); pts=[]
    base=math.atan2(uz,ux)
    for i in range(61): a=base+th+(2*math.pi-2*th)*i/60; pts.append((CX+r1*math.cos(a),CZ+r1*math.sin(a)))
    for i in range(21): a=base-th+2*th*i/20; pts.append((MX+r2*math.cos(a),MZ+r2*math.sin(a)))
    return pts
add('belt',prism_xz(beltloop(4.0),Y_BELT-7,Y_BELT+7).cut(prism_xz(beltloop(.25),Y_BELT-8,Y_BELT+8)),'M','epdm',RUB,'탄성 폴리 V 6PJE (늘여 끼움, 장력 부품 없음)')
L=sum(math.dist(a,b) for a,b in zip(beltloop(0),beltloop(0)[1:]+beltloop(0)[:1]))
# ================= F 고정: 외장
tk=0.8
def shell_u(): pass
sl=U(box(0,tk,1.5,598.5,21.25,846),box(0,14,1.5,1.5+tk,21.25,770),box(0,14,597.7,598.5,21.25,846),box(0,14,1.5,598.5,845.2,846),box(0,14,1.5,598.5,21.25,22.05))
NS=(80,300,520)     # 아래 접은 면에 용접 너트 (나사는 밑에서, 겉에 안 보임)
for y in NS: sl=U(sl,box(1.5,13,y-5.5,y+5.5,22,25.3)).cut(cyl(1.65,(7.5,y,20),(7.5,y,30)))
for z in (120,320,560,750):   # 뒤 접은 면: 버링 (접지 자리 320 은 M4 용접 너트)
    sl=U(sl,box(2,12.5,594.4,597.8,z-5.5,z+5.5) if z==320 else cyl(3.1,(7,596.45,z),(7,597.8,z))).cut(yc(1.65 if z==320 else 1.9,590,600,7,z))
for z in (250,700): sl=sl.cut(box(2,13,1,3,z-11,z+4))    # 앞판 갈고리 구멍: 앞판은 10 (9~11) 내려서 뺌
for x,y in ((7.5,587),(7.5,30)): sl=sl.cut(cyl(2.3,(x,y,840),(x,y,850)))
YB=dict(L=(290,400,540),R=(90,330,540))

# 옆판 세로 눌림 (강성) 3줄
for y in (150,300,450): sl=U(sl,box(0,0.8,y-1,y+1,80,780).translate(V(.8,0,0)),) 
srr=sl.mirror('YZ',V(CX,0,0))
for y in YB['L']: sl=sl.cut(cyl(2.8,(9,y,840),(9,y,850)))
for y in YB['R']: srr=srr.cut(cyl(2.8,(591,y,840),(591,y,850)))
srr=srr.cut(box(584,599.2,1,3,CZ-170,CZ+170))   # 경첩 오목 벽과 보강 상자 길
# 경첩 높이 이음 (5차, 생산기술 r4 판정): 옆판 앞 턱을 뒤로 물려 다시 잇고 (y2.9) 뒤에 덧판 2.0 점용접, 보강 상자의 빗살 열둘이 홈을 지나 10 올라가 덧판 뒤를 묾
TTH=list(range(322,543,20))   # 빗살 열둘 (간격 20, 높이 9): 건조기 여섯으로는 처짐 9 mm, 옆판 400 MPa 라 늘리고 덧판 2.0 으로 (fea/hinge_panel.py)
jf=U(box(584.5,599.3,2.8,3.6,CZ-170,CZ+170),box(586,599.3,1.5,3.6,CZ-170.4,CZ-169.6),box(586,599.3,1.5,3.6,CZ+169.6,CZ+170.4),box(584.5,598.9,3.55,5.6,300,572))
for t in TTH: jf=jf.cut(box(584,598,2,7,t-11,t))
srr=U(srr,jf)
sl=U(sl.cut(box(.8,15,18.8,41.2,840,847)),box(.1,14,19.2,40.8,838.75,839.55),box(2,13,24.5,35.5,835.2,838.8)).cut(cyl(1.65,(7.5,30,830),(7.5,30,842)))   # 윗 접은 면을 도막 자리만 6.4 낮춤: 도막이 곧게 위로 빠짐 (서비스 r4)
add('side_panel_L',sl,'F','steel',WHITE,'SPCC/PCM 0.8 분체, 눌림 3줄'); add('side_panel_R',srr,'F','steel',WHITE,'SPCC/PCM 0.8 분체, 눌림 3줄')
base=U(box(1,599,3,598.5,20,21.2),box(16,584,3,4.2,20,46),box(16,584,597.3,598.5,20,46),box(16,17.2,3,598.5,20,46),box(582.8,584,3,598.5,20,46))
for x in (7.5,592.5):
    for y in NS: base=base.cut(cyl(2.3,(x,y,10),(x,y,30)))
for fx in (45,555):
    for fy in (45,555): base=base.cut(cyl(5.2,(fx,fy,10),(fx,fy,30)))
for fx in (45,555):   # 발 자리 보강 (고유 진동: 얇은 바닥판 위 발은 11 Hz): 모서리 2.0 판 + 세운 리브 2
    for fy in (45,555):
        x0,x1=(17.1,92) if fx<300 else (508,582.9); y0,y1=(4.1,94) if fy<300 else (506,597.4)
        xs=(17.1,88) if fx<300 else (512,582.9); ys=(4.1,88) if fy<300 else (512,597.4); yr=fy+(18 if fy<300 else -18); xr=fx+(18 if fx<300 else -18)
        g=U(box(x0,x1,y0,y1,21.2,23.2),box(xs[0],xs[1],yr-1,yr+1,23.1,45),box(xr-1,xr+1,ys[0],ys[1],23.1,45))
        base=U(base,g.cut(cyl(5.2,(fx,fy,10),(fx,fy,50))))
DB=[]   # 댐퍼 아래 점
for a,y in [(A_DM[0],Y_DM[0]),(A_DM[0],Y_DM[1]),(A_DM[1],Y_DM[0]),(A_DM[1],Y_DM[1])]:
    x1,z1=pol(R_TB+20,a); x0=x1-52 if a<270 else x1+52; z0=52.0; DB.append(((x0,y,z0),(x1,y,z1)))
    sx=-1 if a<270 else 1
    base=U(base,box(x0-14,x0+14,y-18,y-16,21,62),box(x0-14,x0+14,y+16,y+18,21,62)).cut(cyl(4.1,(x0,y-20,z0),(x0,y+20,z0)))
BN=[(78,4.1,41),(415,4.1,41)]      # 앞판 아래 나사 너트 2 (앞 벽 안쪽)
for x,y,z in BN: base=U(base,box(x-5,x+5,4.1,7.4,z-5,z+5)).cut(yc(1.65,0,10,x,z))
for x in (150,450): base=U(base,box(x-5.5,x+5.5,594.1,597.4,29.5,40.5)).cut(yc(1.65,590,600,x,35))
PF=[(470,118),(546,118),(470,36)]
for x in (470,553): base=U(base,box(x-13,x+13,134,135.2,21,58)).cut(yc(8,130,140,x,46))
base=U(base,box(462,478,33,34.2,21,38),box(464.5,475.5,34.1,38.6,25.5,36.5)).cut(yc(2.1,30,45,470,31)).cut(yc(6,0,6,470,31))
GS=[(112,36),(330,36),(440,36),(572,36)]
base=base.cut(box(17.25,61.6,4.25,15.5,10,25))
for x,z in GS: base=U(base,box(x-5,x+5,4.1,7.4,z-5,z+5)).cut(yc(1.65,0,10,x,z))
for x in (150,450): base=base.cut(box(x-5,x+5,2,5,22.3,26.3))   # 아래 덮개 걸쇠 자리 (물림 1.0)
for x in (180,300,420): base=U(base,box(x-10,x+10,110,490,21.1,27.2)).cut(box(x-8.8,x+8.8,111.2,488.8,19,26))   # 눌림 셋 (높이 6): 바닥판 떨림을 탈수에서 떼어 놓음
add('base_pan',base,'F','steel',GREY,'SPHC 1.2 바닥판 + 댐퍼 받침 (용접), 물 샘 감지 자리')
for i,(fx,fy) in enumerate([(45,45),(555,45),(45,555),(555,555)]): add(f'foot_{i+1}',U(cyl(20,(fx,fy,0),(fx,fy,10)),cyl(5,(fx,fy,10),(fx,fy,38)),cyl(9,(fx,fy,23.3),(fx,fy,29)),cyl(9,(fx,fy,13),(fx,fy,19.8))),'F','steel',RUB,'M10 조절 발 + 고무, 잠금 너트')
rp=box(14.3,585.7,597.0,597.8,48,800)
rp=box(1,599,598.6,599.4,24,824)
add('rear_panel',rp,'F','steel',GREY,'SGCC 0.8, 풀리 점검 겸용 (나사 12, 그 가운데 접지 2)')
# 위 가로대 앞·뒤 + 스프링 걸이 옆대
def ear(x0,x1,xv0,xv1,y0,y1,zl,xn,yn): return U(box(x0,x1,y0,y1,844,845.15),box(xv0,xv1,y0,y1,zl,845.15),box(xn-5.5,xn+5.5,yn-5.5,yn+5.5,840.8,844.1)).cut(cyl(1.65,(xn,yn,838),(xn,yn,850)))
rf=U(box(163,585,16,17.2,792,838),box(584,596,16,17.2,816,836.5),box(163,586.5,16,44,838.4,839.6),box(163,585,16,17.2,836,839.6),*[box(165.5,176.5,y-5.5,y+5.5,834.9,838.5) for y in (23.5,37.5)],ear(585.3,598.5,585.3,586.5,20,40,838.5,592.5,30))
for x in (180,589.4): rf=rf.cut(yc(2.3,10,20,x,826))
rf=rf.cut(*[cyl(1.65,(171,y,830),(171,y,845)) for y in (23.5,37.5)])
add('rail_front',rf,'F','steel',GREY,'SGCC 1.2 ㄱ, 왼쪽 끝은 x163 에서 끝남')
add('rail_strap',U(box(14.2,179,16,44,839.65,840.85),box(1.5,14.3,20,40,839.65,840.85)).cut(cyl(2.3,(7.5,30,838),(7.5,30,842))),'F','steel',GREY,'앞 가로대의 왼쪽 도막 1.2: M4 셋 (T20) 을 풀면 떨어지고 세제함 통이 위로 나옴')
rr=U(box(15,585,575,576.2,780,838),box(13.5,586.5,548,598.5,836.8,838),box(16,584,597.3,598.5,800,838),ear(1.5,14.7,13.5,14.7,578,596,836.9,7.5,587),ear(585.3,598.5,585.3,586.5,578,596,836.9,592.5,587))
for x in (200,420): rr=U(rr,box(x-5.5,x+5.5,594.1,597.4,805.5,816.5),box(x-5.5,x+5.5,594.1,597.4,825.5,836.5)).cut(yc(1.65,590,600,x,811)).cut(yc(1.65,590,600,x,831))
rr=rr.cut(box(42.5,147.5,590,605,797,834))
add('rail_rear',rr,'F','steel',GREY,'SGCC 1.2 ㄱ')
SPB=[]
for s,(lx,lz) in (('L',SPT[1]),('R',SPT[0])):
    sg=-1 if s=='L' else 1; x0=CX+sg*(298.2-.0); xh=CX+sg*272
    bar=U(box(min(x0,x0-sg*1.6),max(x0,x0-sg*1.6),230 if s=='L' else 45,574,796,845.15),box(min(x0,x0-sg*30),max(x0,x0-sg*30),230 if s=='L' else 45,574,796,798),box(min(x0,x0-sg*16),max(x0,x0-sg*16),230 if s=='L' else 45,574,843.55,845.15),*[box(min(x0-sg*1.5,x0-sg*13),max(x0-sg*1.5,x0-sg*13),y-6,y+6,839.6,843.6) for y in YB[s]],box(min(xh-9,xh+9),max(xh-9,xh+9),Y_SP-7,Y_SP+7,798,812)).cut(cyl(3,(xh-20,Y_SP,806),(xh+20,Y_SP,806)))
    for y in YB[s]: bar=bar.cut(cyl(2.1,(9 if s=='L' else 591,y,835),(9 if s=='L' else 591,y,850)))
    add(f'spring_rail_{s}',bar,'F','steel',GREY,'SGCC 1.6 옆대, 옆판 윗 접은 면에 M5 셋 (힘 길: 스프링 - 옆대 - 옆판 - 발), 스프링 걸이')
    SPB.append(((xh,Y_SP,796.0),(lx,Y_SP,lz)))
    a_,b_=V(xh,Y_SP,793.8),V(lx,Y_SP,lz+15)
    add(f'spring_{s}',cyl(14,a_.toTuple(),b_.toTuple()),'S','steel','#7E848A','SWP-B 선 Ø3.6, 평균 지름 24 인장 스프링 8 N/mm (CAD 는 바깥 부피)',mass=.35)
for i,(a_,b_) in enumerate(DB):
    a_,b_=V(*a_),V(*b_); u=(b_-a_).normalized(); Lg=(b_-a_).Length
    s=U(cyl(13,(a_+u*9).toTuple(),(a_+u*(Lg*.6)).toTuple()),cyl(7,(a_+u*(Lg*.55)).toTuple(),(b_-u*13).toTuple()),cyl(11,(a_.x,a_.y-14,a_.z),(a_.x,a_.y+14,a_.z)))
    pl=cq.Plane(origin=b_.toTuple(),xDir=u.toTuple(),normal=(0,1,0))
    for q0 in (7.6,-11.6): s=U(s,cq.Workplane(pl).workplane(offset=q0).center(-6,0).rect(26,15).extrude(4).val())
    s=U(s,cq.Workplane(pl).workplane(offset=-11.6).center(-16.5,0).rect(5,15).extrude(23.2).val()).cut(cyl(4.05,(a_.x,a_.y-20,a_.z),(a_.x,a_.y+20,a_.z))).cut(cyl(4.05,(b_.x,b_.y-20,b_.z),(b_.x,b_.y+20,b_.z)))
    add(f'damper_pin_{i+1}a',cyl(4,(a_.x,a_.y-21,a_.z),(a_.x,a_.y+21,a_.z)),'S','abs',GREY,'POM 핀 Ø8, 걸림 혀'); add(f'damper_pin_{i+1}b',cyl(4,(b_.x,b_.y-14,b_.z),(b_.x,b_.y+14,b_.z)),'S','abs',GREY,'POM 핀 Ø8, 걸림 혀')
    add(f'damper_{i+1}',s,'S','abs',RUB,f'마찰 댐퍼 {F_DMP:.0f} N (폼 + 그리스), 핀 Ø8, 안에 고무 멈춤 (수조가 30 mm 내려가면 닿아 34 mm 에서 섬)',mass=.25)
ZK=162.0   # 아래 가름 줄 (디자인 판정)
fp=U(box(.5,599.5,0,tk,ZK+.6,776.9),*[box(x-12,x+5,2.15,2.95,34,ZK+4.5) for x,_,_ in BN],*[box(x-12,x+5,.5,2.95,ZK+3,ZK+4.5) for x,_,_ in BN],*[box(x-12,x-6,2.9,4.25,46.05,47.3) for x,_,_ in BN]).cut(yc(CHR+1.8,-5,5))
for x in (3,588):
    for z in (250,700): fp=U(fp,box(x,x+9,.5,3.2,z,z+1),box(x,x+9,2.4,3.2,z,z+12))
for x,_,z in BN: fp=fp.cut(yc(2.3,0,5,x,z))
fp=U(fp,rev([(CHR+2.9,0),(CHR+3.7,0),(CHR+.8,16.6),(CHR,16.6)]),yt(CHR+.5,LIPR,15.8,16.6),yt(LIPR+.8,LIPR,9,16.6))   # 문 구멍: 뒤로 15.8 들어간 골 (바깥 벽은 앞으로 10도 기울여 물이 빠짐) + 앞으로 꺾인 입술 (고무가 물고 조임 테가 골에 앉음). 9 뒤로 옮긴 까닭은 문 안쪽 테와의 손끼임
fp=U(fp,box(16,584,.7,3.4,776.1,776.9))   # 위 끝 4 접음
add('front_panel',fp,'F','steel',WHITE,'DX53 급 0.8 분체, 문 구멍은 골 (깊이 15.8, 벽 10도, 모서리 R2.5) 과 앞으로 꺾인 입술')
kk=box(1,599,-1.2,1.3,19,ZK-.6)   # 아래 끝 z19: 24인치 건조기 앞판과 같음 (디자인 7절)
for x,_,z in BN: kk=kk.cut(yc(5,-.2,3,x,z))
for x,z in GS: kk=kk.cut(yc(5,-.2,3,x,z))
for x in (150,450): kk=U(kk,box(x-15,x+15,1.2,2.4,ZK-8,ZK+6).cut(box(x-20,x+20,.4,1.35,ZK-.6,ZK+7)),box(x-6,x+6,1.2,2.9,20,30),box(x-4,x+4,2.8,4.4,23.5,25.5),box(x-4,x+4,4.35,5.7,23.5,27.3)).cut(box(x-5,x+5,-1.3,-.2,18.9,20.5))
add('kick_plate',kk,'F','abs',WHITE,'ABS 아래 덮개 한 장: 위 혀 둘 + 아래 면 홈에 동전이나 일자 드라이버로 여는 걸쇠 둘. 거름망 마개가 끝까지 안 잠기면 마개 손잡이에 걸려 안 닫힘')
tp=U(box(0,600,0,599.4,848.8,850).cut(box(594,601,-1,4.7,846,849.1)),box(0,1.2,0,599.4,846.6,850),box(598.8,600,4.7,599.4,846.6,850),box(1,599,598.6,599.4,825,849),*[box(x,x+30,45,46.2,836,849) for x in (210,370,520)],*[box(x,x+30,30,46.2,836,837.2) for x in (210,370,520)]).cut(box(55,132,590,605,798,832)); add('top_panel',tp,'F','steel',WHITE,'PCM 0.8~1.2, 앞 혀 3 을 가로대 밑에 밀어 넣고 뒤 나사 2')
# 조작부·세제 서랍 (건조기 D2 앞면과 같은 줄: z773~849, 서랍 x1.8~147, 띠 x149~600)
def D2(n,dz=0): q=cq.importers.importStep(f'{H0}/d2/{n}.step').val(); q=q.Solids()[0] if len(q.Solids())==1 else q; return q.translate(V(0,0,dz))
P['side_panel_R']['s']=P['side_panel_R']['s'].cut(box(590,601,0,4.7,776.8,850))
add('band_control',D2('band_control'),'F','glass',GLASS,'건조기 D2 띠 그대로 (강화 유리 3)')
for n_,mt,co in (('knob','abs','#B9B2A8'),('knob_seat','abs',INK),('button_power','abs',INK),('button_opt_1','abs',INK),('button_opt_2','abs',INK),('button_opt_3','abs',INK),('button_start','abs','#B9B2A8'),('key_mat','epdm',RUB)): add(n_,D2(n_),'F',mt,co,'건조기 D2 부품 그대로')
add('ui_pcb',D2('controller_pcb'),'F','pcb','#1B5E3A','조작 기판 (건조기와 공통)')
add('ui_carrier',U(box(150,594,0.2,3.6,778,845).cut(box(222,584.5,-1,4,781,839)),*[box(x-4,x+4,3.4,4.45,a,b) for x in (262,420,556) for a,b in ((778.5,788),(830,842))],yc(5,3.5,15.9,180,826),yc(4.3,3.5,15.9,589.4,826)).cut(yc(1.65,4,20,180,826)).cut(yc(1.65,4,20,589.4,826)),'F','abs',INK,'ABS 받침')
add('drawer_front',D2('band_drawer'),'W','glass',GLASS,'세제 서랍 앞 (건조기 물통 서랍 앞 그대로, 손잡이 홈)')
# 앞 손 넣는 칸은 27인치와 같은 꼴 (깊이 29, 위 턱 뒤로 손끝이 걸림). 바닥은 앞 22 를 9 올려 넘침 길을 냄
dr=box(10,139,0.2,198,784,828).cut(box(0,150,-1,22,780,793)).cut(box(12,76,31,194,786.5,830)).cut(box(78.5,137,31,104,786.5,830)).cut(box(78.5,137,106.5,194,786.5,830))
dr=U(dr,box(10,139,.2,31,826,832)).cut(box(27,137,-1,29,803,825)).cut(box(27,137,4.5,29,820,833)).cut(box(12,137,24.5,29,786.5,801)).cut(box(12,137,3,25,795.5,801))
add('drawer',dr,'W','pp','#4A5057','세제·유연제 (약 180 mL)·예비 세제 서랍, 앞에 손 넣는 칸 깊이 29')
def prism_yz(pts,x0,x1): return cq.Workplane('YZ',origin=(x0,0,0)).polyline(pts).close().extrude(x1-x0).val()
# 바닥은 앞 781 -> 뒤 773 으로 기울고 (2.4도), 앞에 783 턱: 평소에는 뒤로만, 뒤가 막히면 앞 턱을 넘어 받이로
dh=U(prism_yz([(4,834),(4,774.2),(11.9,774.2),(11.9,778),(207.5,770.4),(207.5,834)],6,143),box(40,143,203,244,757.5,834))
dh=dh.cut(prism_yz([(3,840),(3,760),(11.9,760),(11.9,781),(9.5,781),(9.5,783),(14,783),(14.01,781),(205,773),(205,840)],8.5,140.5)).cut(box(42.5,140.5,205,241.5,760,840)).cut(box(42.5,140.5,201,206,773,840))
dh=U(dh,box(8,17.5,11.9,14,780,783.8),cyl(15.8,(92,222.5,738),(92,222.5,758.5))).cut(cyl(14,(92,222.5,735),(92,222.5,761)))
dh=U(dh,box(10.5,30,205.5,245,798.1,800.6),box(10.5,13,205.5,245,800.5,812),cyl(5,(146.5,33,822),(146.5,33,839.6)),box(142,147,28,38,822,834)).cut(cyl(2.3,(22.5,238,790),(22.5,238,805))).cut(cyl(1.65,(146.5,33,823),(146.5,33,841)))
tro=U(box(14.6,141,2.6,13.8,728,773.8),box(17.6,61,4.4,14.9,712,729)).cut(box(16.1,139.5,4.1,12.3,729.5,775)).cut(box(19.1,59.5,5.9,13.4,705,729)).cut(box(19.1,59.5,5.9,12.3,728,731))
add('overflow_trough',tro,'F','pp','#DDE3E8','넘침 받이: 세제함 앞 턱 (z783) 을 넘은 물만 받음, 출구 단면 303 mm2')
add('hose_overflow',box(17.6,61,4.4,14.9,16,711.9).cut(box(19.1,59.5,5.9,13.4,10,720)),'F','pp','#DDE3E8','넘침 납작 관 안 40.4 x 7.5, 바닥판을 지나 제품 앞 아래 바닥으로 (끝 z16)')
add('dispenser_box',dh,'F','pp','#DDE3E8','세제함 통 + 물 나누는 윗판 자리')
add('dispenser_lid',box(6,143,4,262,834.3,838) .cut(box(0,40,0,46,830,840)) if False else U(box(20,143,46,207,834.3,845.8),box(40,143,206,244,834.3,836.1),cyl(5,(90,206,841.3),(90,245.5,841.3))).cut(box(21.8,141.2,47.8,205.2,836.1,844.3)).cut(cyl(4,(90,200,841.3),(90,250,841.3))).cut(*[cyl(1.5,(x,y,830),(x,y,837)) for x in (30,48,66,90,110,128) for y in (60,100,140,180)]),'F','pp','#DDE3E8','물 노즐 윗판')
add('inlet_valves',U(*[yc(5,545,574.9,x,816) for x in (48,142)],box(44,62,530,546,806,826),box(128,146,530,546,806,826),box(60,130,500,546,800,832),cyl(12,(75,546,815),(75,612,815)),cyl(12,(112,546,815),(112,612,815))),'F','pp','#E2C044','3구 급수 밸브 (온수는 선택), 하나에 공칭 7.5 L/분 이하 (유량 조절 고무), 역류 방지')
P['rear_panel']['s']=P['rear_panel']['s'].cut(box(55,132,590,605,798,832))
P['rail_rear']['s']=P['rail_rear']['s'].cut(box(55,132,570,580,797,834)).cut(yc(2.3,570,580,48,816)).cut(yc(2.3,570,580,142,816))
P['inlet_valves']['s']=P['inlet_valves']['s'].cut(yc(1.65,560,580,48,816)).cut(yc(1.65,560,580,142,816))
add('hose_inlet',sweep([(95,499.5,815),(95,420,812),(84,330,822),(90,268,841.0),(90,246.5,841.3)],6,4),'F','epdm',RUB,'급수 안쪽 호스')
add('hose_disp',sweep([(92,222.5,737.0),(92.3,222.3,724),(106,212,707),(132,187,700),(145.5,180,686),(150.2,180,675.0)],17.5,15),'B','epdm',RUB,'세제함 -> 수조 주름 호스, 안지름 30. 편 길이 205 (평소 접혀 있고, 통을 105 들어도 수조 쪽이 안 당겨짐)')
x_,z_=152,668
pb=box(440,566,400,545,752,790).cut(box(442,564,402,543,754,796))
pb=U(pb,*[cyl(4,(x,y,753.9),(x,y,757.95)) for x in (454,552) for y in (416,528)])   # 기판 받침 넷
for y in (425,518): pb=U(pb,cyl(5,(578,y,782),(578,y,795.9)),box(565,578,y-3,y+3,782,790)).cut(cyl(1.65,(578,y,783),(578,y,800)))
pb=U(pb,yc(5,544,574.9,520,785)).cut(yc(1.65,562,580,520,785))
P['rail_rear']['s']=P['rail_rear']['s'].cut(yc(2.3,570,580,520,785))
add('pcb_lid',box(436.5,569.5,397,548.2,790.2,792).fuse(box(436.5,569.5,397,548.2,784,792).cut(box(438.3,567.7,398.8,546.7,783,790.3))).cut(box(564,580,418,432,780,790.1)).cut(box(564,580,511,525,780,790.1)).cut(yc(6,540,560,520,785)),'F','abs',GREY,'난연 ABS V-0 뚜껑, 둘레 턱 6 겹침: 위에서 물을 부어도 안으로 안 들어감')
add('pcb_box',pb,'F','abs',GREY,'난연 ABS V-0 (접점 받침 GWFI 850/GWIT 775 성적서 조건), 뚜껑'); add('pcb_main',box(446,560,408,536,758,786),'F','pcb','#1B5E3A','주 기판: 인버터 + PFC (120/230 V 겸용), 방열판',mass=.7)
for x,y in PF: pass
add('pump',U(*[box(x-7,x+7,118,130,40,59) for x in (470,553)],*[yc(4,129,143,x,46) for x in (470,553)],box(463,477,29.5,32.9,24,59),cyl(8,(558,60,83),(574,60,83)),cyl(8,(574,52,83),(574,84.5,83)),box(446,560,24,130,58,108) ,yc(27,14.5,26,500,83),cyl(13,(446,85,90),(425.2,85,90))).cut(yc(2.8,25,33,470,31),yc(23.2,10,75,500,83)),'F','pp','#3B5B8C','배수 펌프 BLDC 30 W + 손 닿는 필터',mass=.8)
cap=U(yc(22.6,14.4,48,500,83),yc(28,8.5,14.4,500,83),box(496,504,2.6,8.6,61,105)).cut(yc(19.5,30,50,500,83)).cut(yt(23,20.9,18,20.8,500,83))
add('filter_cap',cap,'F','pp','#2F6FB0','거름망 마개: 누르고 돌려 시작, 피치 6 으로 한 바퀴 반 (9 mm) 돌려야 빠짐. 고무 고리는 0.4 바퀴 (2.4 mm) 에 자리를 벗어나 물이 먼저 조금 나옴')
add('filter_cap_seal',yt(23.1,21.0,18.1,20.7,500,83),'F','epdm',RUB,'마개 고무 고리')
# 앞판 다리 (x66~83, 403~420) 사이로 나오게 둘로 나눔. 나사를 풀고 10.5 내린 뒤 앞으로 뺌
def guard(x0,x1,S): 
    q=U(box(x0,x1,1.4,2.9,30.5,59),box(x0,x1,1.4,17,57.2,59),box(x0,x1,15.2,17,57.2,171),box(x0,x1,4.4,17,169.2,171))
    return q.cut(*[yc(2.3,0,4,x,z) for x,z in S],*[yc(4.2,0,1.7,x,z) for x,z in S])
gl=guard(85,401.5,GS[:2])
gr=guard(421.5,581.5,GS[2:]).cut(yc(29,0,18,500,83)).cut(box(471,529,0,18,83,91.8)).cut(yc(29,0,18,500,91.8)).cut(box(447,457,0,18,40,59.1))
add('guard_plate_L',gl,'F','pp',GREY,'안쪽 막이 판 왼쪽 (난연 PP 1.8): 아래 덮개를 떼어도 히터·댐퍼에 손이 안 닿음. 나사 둘, 기사만 뗌')
add('guard_plate_R',gr,'F','pp',GREY,'안쪽 막이 판 오른쪽: 거름망 마개와 작은 호스 창만 있음. 나사 둘, 펌프를 뗄 때 이것만 뗌')
hc=box(249.5,350.5,64,Y_TF-.05,157,181).cut(box(251.5,348.5,65.8,90,159,179)).cut(box(290,310,60,76,150,160))
add('heater_cover',hc,'M','pp',GREY,'난연 PP 히터 단자 덮개, 전선은 아래로 나가며 물 떨어짐 고리')
add('pump_cover',box(448,486,130.1,150,66,96).cut(box(449.5,484.5,129,148.5,67.5,94.5)),'F','abs',GREY,'난연 ABS 펌프 단자 덮개, 전선은 위로 나가며 물 떨어짐 고리')
add('hose_sump',sweep([(350,150,125.5),(350,148,112),(362,138,98),(395,118,90),(424.5,110,90)],14,12) if False else sweep([(350,150,125.8),(351,149,113),(368,128,98),(400,90,91),(420.5,85,90)],12.5,10.5),'B','epdm',RUB,'배수 주름 호스')
add('hose_drain',sweep([(574,85,83),(575,150,84),(584,300,90),(585,470,130),(585,545,260),(585,562,560),(581,570,720),(571,590,757),(570.5,615,757)],9,7),'F','epdm',RUB,'배수 호스 (안쪽 높이 760 까지 올림: 사이펀 막이)') 
P['rear_panel']['s']=P['rear_panel']['s'].cut(cyl(14,(570.5,590,757),(570.5,610,757)))
P['rail_rear']['s']=P['rail_rear']['s']
add('door_lock',U(box(68,98,2,34,410,470),box(62,99.8,1.6,38,470,471.5),box(62,99.8,36.5,38,464,471.5),box(62,63.5,1.6,38,464,471.5),box(98.3,99.8,1.6,38,464,471.5)).cut(yc(1.65,0,20,80,418)).cut(yc(1.65,0,20,80,462)).cut(rev([(0,-1),(CHR+4.6,-1),(CHR+1.4,17.1),(0,17.1)])),'F','abs',INK,'문 잠금 (자석 2중 코일, 정전 때 잠긴 채, 잠금 접점이 모터 전원을 직접 끊음, 위 지붕), 꺼졌을 때 안에서 50 N 으로 열림 목표')
add('pressure_sensor',U(box(152,182,540,560,770,790),box(160,174,559.9,574.9,781.5,788)),'F','abs',INK,'수위·거품 압력 센서 (뒤 가로대에 끼움)')
ax,ay=67.0,314.0
add('air_trap',U(box(54,80,300,328,190,272),box(50,70,288.05,291,262,322).cut(yc(266.6,280,300)),box(54,70,288.05,302,262,272),cyl(8,(80-1,314,200),(92,314,200)),cyl(5,(67,314,271),(67,314,284))).cut(box(56,78,302,326,192,270)).cut(cyl(6,(77,314,200),(93,314,200))).cut(cyl(3,(67,314,269),(67,314,286))).cut(yc(2.8,280,300,*[q for q in pol(R_TB+10.4,208)])),'M','pp','#DDE3E8','수위 공기실: 안 단면 528 mm2, 안폭 22 이상, 관 출구는 가장 높은 물보다 위')
P['tub_rear']['s']=U(P['tub_rear']['s'],cyl(8,(190,314,172),(207,314,172)).cut(box(207.5,300,290,340,150,200))).cut(cyl(6,(185,314,172),(215,314,172)))
add('hose_trap',sweep([(93,314,200),(120,314,196),(155,314,178),(189,314,172)],8,6),'B','epdm',RUB,'수조 - 공기실 호스')
add('hose_level',sweep([(67,314,285.2),(65,314,292),(44,306,308),(18,292,375),(13,340,470),(17,425,585),(60,510,690),(150,545,752),(167,550,766.5)],3.5,1.8),'B','epdm',RUB,'수위 압력 호스, 꺾임 없이 고정 클립 3')
add('accel',box(R_TB+2.65,R_TB+10.4,120,150,-10,10).rotate(V(0,0,0),V(0,1,0),-128).translate(V(CX,0,CZ)).cut(P['tub_front']['s']),'M','pcb','#1B5E3A','3축 가속도 센서 ±8 g, 수지 채움, 수조 앞 둘레 위쪽')
add('drain_aid',sweep([(452,40,56),(452,36,50),(452,26,46),(452,8,46)],4,2.5),'F','epdm',RUB,'남은 물 빼는 작은 호스, 마개')
for i,(x,z) in enumerate(TBX): add(f'transport_bolt_{i+1}',U(cyl(4.6,(x+.07,Y_TR+12,z+.05),(x,604,z)),cyl(10,(x,603.4,z),(x,612,z)),cyl(9,(x,Y_TR+33,z),(x,598,z))),'T','steel','#C8452F','운송 볼트 (쓰기 전 뺌)'); P['rear_panel']['s']=P['rear_panel']['s'].cut(yc(10.5,590,610,x,z))
# ================= D 문: 건조기 D2 고리·유리·숨은 경첩 (중심만 530 -> 440)
# 4차: 24인치 건조기 문 묶음 0102d (강판 테, 핀 Ø10 경첩) 을 그대로 쓰고, 유리 그릇·누름 테·걸쇠만 세탁기 것 (d4/ = 0102d 사본)
DZ=CZ-530.0
def D4(n): return cq.importers.importStep(H0+'/d4/'+n+'.step').val().translate(V(0,0,DZ))
BP=[(404.8,711.4),(245.8,732.4),(118.6,634.8),(118.6,425.2),(245.8,327.6),(404.8,348.6)]; BP=[(x,z+DZ) for x,z in BP]; HK=[(88.6,CZ-9),(88.6,CZ+9)]
TRM=[(506.9, 540.91), (462.78, 602.78), (359.58, 662.36), (240.42, 662.36), (137.22, 602.78), (77.64, 499.58), (506.9, 339.09), (462.78, 277.22), (359.58, 217.64), (240.42, 217.64), (137.22, 277.22), (77.64, 380.42)]
for n_,o_,m_,c_,t_ in (('door_ring','door_ring','abs',INK,'건조기 문 고리 (PC/ABS 먹색)'),('door_frame','door_band','steel','#1A1C1E','문 속 강판 테 1.6 (340 급, 검은 전착), 경첩판에 레이저 용접'),('door_trim','door_trim','abs','#B9B2A8','건조기 금속풍 고리 그대로 (Ø479)'),('door_lens','door_lens','glass',GLASS,'건조기 문 앞 유리 (검은 강화 3.2). 세탁기는 검은 인쇄 안쪽 반지름을 185 -> 172 로 (곧게 자른 유리 변이 안 비치게)'),('glass_foam','glass_foam','epdm',RUB,'유리 받침 띠'),('glass_pads','glass_pads','epdm',RUB,'유리 둘레 띠 여섯'),('glass_tape','glass_tape','epdm',RUB,'유리 앞 완충 띠'),('hinge_glass_pad','hinge_glass_pad','epdm',RUB,'경첩판과 유리 사이 고무 띠 0.9'),
  ('hinge_door','hinge_door','steel','#1A1C1E','경첩 문 쪽 판 3.0 (420 급), 끝을 말아 눈'),('hinge_pin','hinge_pin','sts','#B9BDC1','핀 Ø10 STS304'),('hinge_bush_1','hinge_bush_1','steel','#B08D57','기름 밴 청동 부시'),('hinge_bush_2','hinge_bush_2','steel','#B08D57','기름 밴 청동 부시'),('hinge_contact_1','hinge_contact_1','sts',STEEL,'접지 접점 고리 STS301 0.15'),('hinge_contact_2','hinge_contact_2','sts',STEEL,'접지 접점 고리 STS301 0.15'),
  ('hinge_barrel_1','hinge_barrel_1','abs',WHITE,'경첩 덮개 통'),('hinge_barrel_2','hinge_barrel_2','abs',WHITE,'경첩 덮개 통'),('pin_plug_1','pin_plug_1','abs',WHITE,'핀 마개'),('pin_plug_2','pin_plug_2','abs',WHITE,'핀 마개'),
  ('ring_sleeve_1','ring_sleeve_447_377','steel',STEEL,'강 통 5.3/8 x3.4'),('ring_sleeve_2','ring_sleeve_462_394','steel',STEEL,'강 통 5.3/8 x3.4'),('ring_sleeve_3','ring_sleeve_462_666','steel',STEEL,'강 통 5.3/8 x3.4'),('ring_sleeve_4','ring_sleeve_447_683','steel',STEEL,'강 통 5.3/8 x3.4')): add(n_,D4(o_),'D',m_,c_,t_)
for n_,m_,c_,t_ in (('hinge_fixed','steel','#B9BDC1','경첩 본체 쪽 (형강 550 MPa 급)'),('hinge_tap_1','steel',STEEL,'앞판 뒤 보강 상자 3.0, M5 탭 넷. M3 나사로 앞판에 따로 묶여 경첩 나사를 다 풀어도 안 떨어짐'),('finger_guard','abs',WHITE,'손끼임 막이 (PA66, 24·27인치 한 부품)'),('guard_sleeve_1','steel',STEEL,'막이 속 강 통'),('guard_sleeve_2','steel',STEEL,'막이 속 강 통')): add(n_,D4(n_),'F',m_,c_,t_)
P['hinge_tap_1']['s']=U(P['hinge_tap_1']['s'].cut(box(583,600,5.2,8,300,600)),box(582,597,1.5,2.7,320,558),*[box(581.8,583,1.6,16.6,a,b) for a,b in ((320,343),(537,558))],*[box(560,583,15.4,16.6,a,b) for a,b in ((320,343),(537,558))],*[box(581.9,597,5.7,8.1,t,t+9) for t in TTH]); P['hinge_tap_1']['proc']='앞판 뒤 보강 상자 (건조기 상자에서 옆 날만 세탁기 것): 앞 입술과 뒤 빗살 열둘이 옆판 턱을 앞뒤로 묾. 590 급, 앞뒤 틈 0.1 (최대 0.2). M5 탭 넷, M3 로 앞판에 따로 묶임'
_hs=box(478,540,-9,0,0,900)   # 경첩 쪽은 유리 날개를 곧게 자름 (x478): 손끼임
bowl=rev([(0,62),(116,62),(141,50),(153,10),(157,-3.6),(200,-3.6),(200,-7.6),(152.5,-7.6),(148,8),(137,46),(114,57),(0,57)]).cut(_hs).cut(*[box(476.2,478.2,-7.7,-3.5,min(CZ+k*87.5,CZ+k*94.7),max(CZ+k*87.5,CZ+k*94.7)).cut(yc(15,-8,-3,463,CZ+k*87.5)) for k in (1,-1)])   # 곧은 변과 둥근 날개의 이음 R15
_be=[e for e in bowl.Edges() if e.geomType()=='LINE' and abs(e.BoundingBox().xmin-478)<.01 and abs(e.BoundingBox().xmax-478)<.01 and e.Length()>100]
bowl=bowl.fillet(1.0,_be); print('유리 곧은 변 R1',len(_be))
add('door_bowl',bowl,'D','glass','#AFC6D2','강화 유리 그릇 5 mm, 날개 4.0 (경첩 쪽 x478 에서 곧게), 모서리 불다듬')
add('bowl_pad',yt(199.9,196.3,-7.98,-7.62).cut(_hs).cut(box(460,540,-9,0,CZ-115,CZ+115)),'D','epdm',RUB,'유리 날개와 문 고리 사이 고무 0.4')
inn=U(yt(207,200.6,-7.98,-6.78),yt(201.8,200.6,-7.98,-2.3),yt(201.8,191,-3.5,-2.3),*[yc(6,-7.98,-6.78,x,z) for x,z in BP]).cut(yc(200.6,-9,-3.5)).cut(box(450,540,-10,0,CZ-150,CZ+150)).cut(box(60,97,-10,-4,CZ-20,CZ+20))
inn=U(inn,yt(201.8,191,-2.31,-1.9).intersect(U(box(446,450,-3,-1,CZ+100,CZ+150),box(446,450,-3,-1,CZ-150,CZ-100))))   # 끝 4 를 말아 접음 (헴): 날 끝이 손에 안 닿음
add('door_inner',inn,'D','steel',INK,'유리 누름 테: 강판 1.2 (340 급, 검은 전착) C 꼴, 나사 여섯이 문 고리를 지나 강판 테에 물림. 테와 나사 머리 무광 검정, 끝 모서리 R1 이상')
for x,z in BP: P['door_inner']['s']=P['door_inner']['s']
# 앞판: 경첩 오목은 건조기 앞판 꼴을 그대로 옮김 (둥근 오목 반지름 278, 깊이 5), 문 구멍 골은 x492.5 에서 곧게 (보강 상자 x494 를 비킴)
_T=box(440,588,-2,20,CZ-163,CZ+163); co=rev([(0,0),(CHR+3.7,0),(CHR+.8,16.6),(0,16.6)]).intersect(box(90,493.3,0,16.6,200,700)); ci=rev([(0,-1),(CHR+3.07,-1),(CHR-.17,17.6),(0,17.6)]).intersect(box(90,492.5,-1,17.6,200,700))
hull=rev([(0,-1),(CHR+3.87,-1),(CHR+.63,17.6),(0,17.6)]).intersect(box(90,493.3,-1,17.6,200,700))
_g=[(CZ+160,CZ+163,CZ+160,CZ+160.9),(CZ-163,CZ-160,CZ-160.9,CZ-160)]   # 건조기 앞판 오목 위아래의 좁은 골 찌꺼기 (깊이 5) 를 평평하게 메움
dp=U(D4('front_panel').intersect(box(440,588,-.5,6.2,CZ-163,CZ+163)).cut(*[box(472,485,-.5,6.2,a,b) for a,b,_,_ in _g]),*[box(472,485,0,.8,a,b) for a,b,_,_ in _g],*[box(474,485,0,5.8,c,d) for _,_,c,d in _g],box(504.5,515,5,5.8,CZ-10,CZ+10),box(493.6,511.5,5,5.8,CZ-76,CZ-56)).cut(hull)
wl=co.cut(ci).cut(box(474.5,500,-1,5,CZ-155,CZ+155)); fl=co.cut(box(0,600,-1,15.8,0,900)).cut(yc(LIPR,0,20)); lp=yt(LIPR+.8,LIPR,9,16.6)
fpx=P['front_panel']['s'].cut(_T)
for q in (dp,*[q.intersect(_T) for q in (wl,fl,lp)]): fpx=U(fpx,q)
P['front_panel']['s']=fpx.cut(box(84,95.5,-2,3,CZ-10,CZ+10))
for n_,xa,za in (('front_rib_bottom',62.5,180),('front_rib_top',146,736)):   # 앞판 위아래 끝이 자유로워 떨림이 탈수 23 Hz 와 가까웠음
    add(n_,U(box(xa,584,10,10.8,za,za+30),box(xa,584,1.0,10.8,za,za+.8),box(xa,584,1.0,10.8,za+29.2,za+30),box(xa,584,1.0,1.8,za-11,za+.8),box(xa,584,1.0,1.8,za+29.2,za+39)),'F','steel',GREY,'앞판 안쪽 모자꼴 보강대 0.8, 구조 접착 (겉에 자국 없음)')
HG=[(518.0,CZ-88,-3.1,14),(518.0,CZ+88,-3.1,14),(528.0,CZ-45,0,14),(528.0,CZ+45,0,14)]
# 걸쇠: 24인치 건조기 0102d 걸쇠 그대로 (원뿔 자리에 앉는 2.8 판 + 곧은 혀), 세탁기는 잠금 핀 구멍만 더함
hk=D4('latch_hook').cut(box(80,100,9.5,13.5,CZ-2,CZ+2))
add('door_hook',hk,'D','steel',STEEL,'문 걸쇠: 건조기 0102d 걸쇠 (스테인리스 정밀 주조) + 잠금 핀 구멍 4 x 4. 나사 둘이 문 고리를 지나 강판 테에 물림')
P['door_lock']['s']=P['door_lock']['s'].cut(box(84,95.5,0,20,CZ-8,CZ+8))
HD=[(447.27,CZ-152.5),(462.4,CZ-136.27),(462.4,CZ+136.27),(447.27,CZ+152.5)]
# 외장 나사
for s,x in (('L',7.5),('R',592.5)):
    for y in NS: screw(f'scr_base_{s}{y}','M4x8 T20 + 용접 너트 (밑에서)',(x,y,20),(0,0,1),4,8,['base_pan'],f'side_panel_{s}','F',hd=8,hh=2.4)
    for y in YB[s]: xx=9 if s=='L' else 591; screw(f'scr_bar_{s}{y}','M5x10 낮은 머리 + 용접 너트 (윗판 아래)',(xx,y,846),(0,0,-1),5,7,[f'side_panel_{s}'],f'spring_rail_{s}','F',hd=8.5,hh=2.4)
    for y,ra in (((30,'rail_front'),) if s=='R' else ())+((587,'rail_rear'),): screw(f'scr_rail_{s}{y}','M4x8 낮은 머리 + 용접 너트',(x,y,846),(0,0,-1),4,6,[f'side_panel_{s}'],ra,'F',hd=8,hh=2.2)
for x in (7,593):
    for z in (120,320,560,750): screw(f'scr_rear_{x}_{z}','M4x8 이빨 와셔 + 용접 너트 (접지)' if z==320 else 'ST4.2x9.5 버링',(x,599.4,z),(0,-1,0),4.0 if z==320 else 4.2,6 if z==320 else 9.5,['rear_panel'],'side_panel_'+('L' if x<300 else 'R'),'F',hd=8,hh=2)
for x in (150,450): screw(f'scr_rear_b{x}','M4x8 + 용접 너트',(x,599.4,35),(0,-1,0),4,6,['rear_panel'],'base_pan','F',hd=8,hh=2)
for x in (200,420): screw(f'scr_rear_t{x}','M4x8 + 용접 너트',(x,599.4,811),(0,-1,0),4,6,['rear_panel'],'rail_rear','F',hd=8,hh=2); screw(f'scr_top_{x}','M4x8 + 용접 너트',(x,599.4,831),(0,-1,0),4,6,['top_panel'],'rail_rear','F',hd=8,hh=2)
for x,_,z in BN: screw(f'scr_front_{x}','M4x8 이빨 와셔 + 용접 너트 (접지, 아래 덮개 뒤)',(x,2.15,z),(0,1,0),4,6,['front_panel'],'base_pan','F',hd=8,hh=2)
for x,z,y_,l_ in HG: screw(f'scr_hinge_{int(z)}',f'M5x{l_} T25',(x,y_,z),(0,1,0),5,l_,([f'guard_sleeve_{1 if z<CZ else 2}'] if y_<0 else [])+['hinge_fixed','front_panel'],'hinge_tap_1','F',hd=9,hh=2.4)
screw('scr_hbox','M3x8 T10 낮은 머리: 보강 상자를 앞판에 따로 묶음',(509,5,CZ+45),(0,1,0),3,8,['front_panel'],'hinge_tap_1','F',hd=5.5,hh=1.9)
for i,(x,z) in enumerate(HD): screw(f'scr_hdoor_{i+1}','M5x8 T25 검은 머리 (3 mm 판 탭, 물림 3.0 예외, 3.5 N·m + 고정제)',(x,-20,z),(0,-1,0),5,8,[f'ring_sleeve_{i+1}','door_ring','door_frame'],'hinge_door','D',hd=9,hh=3)
for z in (418,462): screw(f'scr_lock_{z}','PT4x12 접시, 흰 머리',(80,0,z),(0,1,0),4,12,['front_panel'],'door_lock','F',hd=7,hh=1.6)
screw('scr_pump_1','M5x12 + 고무 와셔 + 용접 너트 (앞에서, 아래 덮개와 막이 판 뒤)',(470,29.5,31),(0,1,0),5,12,['pump'],'base_pan','F',hd=10,hh=2.4)
for i,x in enumerate((470,553)): add(f'pump_grommet_{i+1}',U(yt(11,4.05,130.1,133.95,x,46),yt(7.95,4.05,133.9,135.3,x,46),yt(11,4.05,135.25,139,x,46)),'F','epdm',RUB,'펌프 뒤 고무 꽂이: 앞으로 당기면 빠짐')
for y in (425,518): screw(f'scr_pcb_{y}','PT4x12',(578,y,798),(0,0,-1),4,12,['spring_rail_R'],'pcb_box','F',hd=8,hh=2)
screw('scr_pcb_r','PT4x12',(520,576.2,785),(0,-1,0),4,12,['rail_rear'],'pcb_box','F',hd=8,hh=2)
for x in (48,142): screw(f'scr_valve_{x}','PT4x12',(x,576.2,816),(0,-1,0),4,12,['rail_rear'],'inlet_valves','F',hd=8,hh=2)
for x in (180,589.4): screw(f'scr_ui_{x}','PT4x12',(x,17.2,826),(0,-1,0),4,12,['rail_front'],'ui_carrier','F',hd=8,hh=2)
for i,(x,z) in enumerate(GS): screw(f'scr_guard_{i+1}','M4x8 낮은 머리 + 용접 너트',(x,1.7,z),(0,1,0),4,8,['guard_plate_L' if i<2 else 'guard_plate_R'],'base_pan','F',hd=8,hh=1.5)
P['spring_rail_L']['s']=U(P['spring_rail_L']['s'],box(17,28,232.5,243.5,792.4,796.05)).cut(cyl(1.65,(22.5,238,790),(22.5,238,799)))
screw('scr_disp_r','M4x8 T20 + 용접 너트 (위에서)',(22.5,238,800.6),(0,0,-1),4,8,['dispenser_box'],'spring_rail_L','F',hd=8,hh=2.2)
for y in (23.5,37.5): screw(f'scr_strap_{y:.0f}','M4x8 T20 + 용접 너트 (위에서)',(171,y,840.85),(0,0,-1),4,6,['rail_strap'],'rail_front','F',hd=8,hh=2.2)
screw('scr_rail_L30','M4x8 T20 + 용접 너트 (위에서)',(7.5,30,840.85),(0,0,-1),4,6,['rail_strap'],'side_panel_L','F',hd=8,hh=2.2)
screw('scr_disp_f','PT4x12',(146.5,33,840.85),(0,0,-1),4,12,['rail_strap'],'dispenser_box','F',hd=8,hh=2)
for i,(x,z) in enumerate(BP): screw(f'scr_bowl_{i+1}','M4x20 T20 낮은 머리 (Ø7.6 x 2.2) 나일론 패치, 0.6 ±0.1 N·m, 강판 테 버링 탭',(x,-6.78,z),(0,-1,0),4,20,['door_inner','door_ring'],'door_frame','D',hd=7.6,hh=2.2)
for i,(x,z) in enumerate(TRM): screw(f'scr_trim_{i+1}','ST2.9x9.5 T8 납작 머리 (문 고리 뒤에서)',(x,-21.6,z),(0,-1,0),2.9,9.5,['door_ring'],'door_trim','D',hd=5.5,hh=1.5)
for i,(x,z) in enumerate(HK): screw(f'scr_hook_{i+1}','M4x20 T15 나일론 패치, 0.8 ±0.1 N·m, 강판 테 버링 탭',(x,-7.0,z),(0,-1,0),4,20,['door_hook','door_ring'],'door_frame','D',hd=7.4,hh=2.2)
# 추 나사(윗 추): 옆 어깨 보스
for i,(x,y) in enumerate(pts_b):
    zt=CZ+370; zr=CZ+math.sqrt((R_TB+1)**2-(x-CX)**2)
    part='tub_front'
    bs=cyl(8,(x,y,zr-2),(x,y,zr+15)).cut(yc(R_TB+.5,0,600))
    P['cw_top']['s']=P['cw_top']['s'].cut(cyl(8.6,(x,y,zr-5),(x,y,zr+15.3))).cut(cyl(4.2,(x,y,600),(x,y,800))).cut(cyl(10,(x,y,zr+42),(x,y,820)))
    P[part]['s']=U(P[part]['s'],bs).cut(cyl(2.6,(x,y,zr+1),(x,y,800)))
    screw(f'scr_cwt_{i}','PT6x40 + 와셔',(x,y,zr+42),(0,0,-1),6,40,['cw_top'],part,'M',hd=17,hh=4)
def finalize():
    for s in SCR:
        for c in s['clamp']:
            if c in('motor','tub_front','cw_top','cw_front_L','cw_front_R'): continue
            a=V(*s['ax']);p=V(*s['p']); q=P[c]['s'].cut(cq.Solid.makeCylinder(s['d']/2+.3,s['L'],p-a*.01,a)); qc=q.clean(); P[c]['s']=qc if qc.isValid() else q   # 면 합치기가 앞판을 깨뜨리는 때가 있음
    for k,v in P.items():
        assert v['s'].isValid(),k
        if v['kind']=='part' and v['mat'] and not v.get('fixedm'): pass
    for k in ('tub_front','tub_rear','cw_top','rear_panel','front_panel'): P[k]['m']=P[k]['s'].Volume()*RHO[P[k]['mat']]
finalize()
if __name__=='__main__':
    print('parts',len(P),'screws',len(SCR),'belt L',round(L,1),'overlap slack')
    multi=[(k,len(v['s'].Solids())) for k,v in P.items() if len(v['s'].Solids())!=1]; print('덩어리 1 아님:',multi)
    g={}
    for k,v in P.items(): g[v['g']]=g.get(v['g'],0)+v['m']
    print('질량',{k:round(v,1) for k,v in g.items()},'합',round(sum(v for k,v in g.items() if k!='T'),1))
    json.dump([{k:v for k,v in q.items() if k!='s'} for q in SCR],open(f'{H0}/cad/screws.json','w'),ensure_ascii=False,indent=1)
    for k,v in P.items(): cq.exporters.export(cq.Workplane(obj=v['s']),f'{H0}/cad/parts/{k}.step')
    json.dump({k:dict(g=v['g'],mat=v['mat'],color=v['color'],proc=v['proc'],m=round(v['m'],3)) for k,v in P.items()},open(f'{H0}/cad/parts.json','w'),ensure_ascii=False,indent=1)
