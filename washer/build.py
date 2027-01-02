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
    screw(f'scr_back_{a}','M5x16 접시 STS A2-70, 알루미늄 탭',(x,Y_DB+.8,z),(0,1,0),5,10.0,['drum_back'],'spider','R',hd=5.2,hh=.7)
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
for nm,a0,a1 in CWF:
    c=ringsec(a0,a1,186,258,Y_TF-52,Y_TF-.5)
    c=c.cut(box(0,600,0,Y_TF-43.5,100,CZ-130))   # 가득 찼을 때 앞 아래가 앞판 쪽으로 기울어 6 mm 깎음
    c=c.cut(box(240,360,0,90,140,200)).cut(box(40,126,0,58,384,524))
    for a in ((115,180,240) if nm=='L' else (-60,0,65)):
        x,z=pol(220,a); c=c.cut(yc(4.2,0,Y_TF,x,z)).cut(yc(9,0,Y_TF-22,x,z)).cut(yc(7.6,Y_TF-7.3,Y_TF,x,z))
        P['tub_front']['s']=U(P['tub_front']['s'],yc(7,Y_TF-7,Y_TF+9,x,z)).cut(yc(2.6,Y_TF-8,Y_TF+8,x,z))
        screw(f'scr_cwf_{nm}{a}','PT6x30 + 와셔',(x,Y_TF-22,z),(0,1,0),6,30,[f'cw_front_{nm}'],'tub_front','M',hd=15,hh=4)
    add(f'cw_front_{nm}',c,'M','conc',CONC,'콘크리트 2.4')
ct=box(CW[0],CW[1],CW[2],CW[3],CZ+200,CZ+370).cut(yc(R_TB+9,0,600)).cut(yc(R_TB+18,259,300))
pts_b=[(226,135),(412,135),(226,246),(412,246)]
add('cw_top',ct,'M','conc',CONC,'콘크리트 2.4, 위 추')
# 벨로즈, 히터, 모터, 벨트
add('door_gasket',rev([(R_TO-4,10),(R_TO+20,10),(R_TO+20,13),(R_TO+1,13),(R_TO+1,28),(R_TO+12,34),(R_TO+12,50),(R_TO+6,58),(R_TO+6,Y_TF-10),(R_TO+4.1,Y_TF-10),(R_TO+4.1,Y_TF-14.1),(R_TO-2,Y_TF-14.1),(R_TO-2,54),(R_TO+9,47),(R_TO+9,37),(R_TO-2,31),(R_TO-4,28)]),'B','epdm','#6E7378','EPDM 60±5, 항균제 대신 물 빠짐 구멍 3 + 접힘 얕게')
hz=167.0
add('heater',U(cyl(4,(262,Y_TF+2,hz),(262,435,hz)),cyl(4,(338,Y_TF+2,hz),(338,435,hz)),box(258,342,431,439,hz-4,hz+4),box(252,348,Y_TF-3.5,Y_TF+2.9,159.5,178.5)),'M','sts','#9AA0A6','시즈 히터: 230 V 2,000 W / 120 V 1,000 W (권선만 다름), 온도 퓨즈 2, NTC 일체',mass=.45)
mot=U(yc(60,438,536,MX,MZ),yc(8,536,545,MX,MZ)); ears=[]
for px,pz in mb:
    dd=V(px-MX,0,pz-MZ); ears.append(box(-10,10,442,454.7,40,dd.Length+9).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(dd.x,dd.z))).translate(V(MX,0,MZ)))
mot=U(mot,*ears)
for px,pz in mb: mot=mot.cut(yc(2.5,430,460,px,pz)); screw(f'scr_motor_{int(px)}','M6x35 8.8, 뒤에서 넣어 모터 귀 탭에 (벨트만 빼면 풀림)',(px,478,pz),(0,-1,0),6,35,['tub_rear'],'motor','M',hd=13,hh=4)
add('motor',mot,'M','steel','#5E646B','BLDC(PMSM), 정격 700 W 연속·최대 15,000 rpm, 1,400 rpm 탈수에서 선간 꼭지 역기전력 420 V 이하 (토크 상수 0.23 N·m/A 이하), 권선 온도 NTC',mass=4.2)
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
for z in (250,700): sl=sl.cut(box(2,13,1,3,z-20.5,z+4))    # 앞판 갈고리 구멍: 앞판은 17.5 내려서 뺌
for x,y in ((7.5,587),(7.5,30)): sl=sl.cut(cyl(2.3,(x,y,840),(x,y,850)))
YB=dict(L=(290,400,540),R=(90,330,540))

# 옆판 세로 눌림 (강성) 3줄
for y in (150,300,450): sl=U(sl,box(0,0.8,y-1,y+1,80,780).translate(V(.8,0,0)),) 
srr=sl.mirror('YZ',V(CX,0,0))
for y in YB['L']: sl=sl.cut(cyl(2.8,(9,y,840),(9,y,850)))
for y in YB['R']: srr=srr.cut(cyl(2.8,(591,y,840),(591,y,850)))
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
add('base_pan',base,'F','steel',GREY,'SPHC 1.2 바닥판 + 댐퍼 받침 (용접), 물 샘 감지 자리')
for i,(fx,fy) in enumerate([(45,45),(555,45),(45,555),(555,555)]): add(f'foot_{i+1}',U(cyl(20,(fx,fy,0),(fx,fy,10)),cyl(5,(fx,fy,10),(fx,fy,38)),cyl(9,(fx,fy,23.3),(fx,fy,29)),cyl(9,(fx,fy,13),(fx,fy,19.8))),'F','steel',RUB,'M10 조절 발 + 고무, 잠금 너트')
rp=box(14.3,585.7,597.0,597.8,48,800)
rp=box(1,599,598.6,599.4,24,824)
add('rear_panel',rp,'F','steel',GREY,'SGCC 0.8, 풀리 점검 겸용 (나사 12, 그 가운데 접지 2)')
# 위 가로대 앞·뒤 + 스프링 걸이 옆대
def ear(x0,x1,xv0,xv1,y0,y1,zl,xn,yn): return U(box(x0,x1,y0,y1,844,845.15),box(xv0,xv1,y0,y1,zl,845.15),box(xn-5.5,xn+5.5,yn-5.5,yn+5.5,840.8,844.1)).cut(cyl(1.65,(xn,yn,838),(xn,yn,850)))
rf=U(box(150,585,16,17.2,792,838),box(584,596,16,17.2,816,836.5),box(13.5,586.5,16,44,838.4,839.6),box(150,585,16,17.2,836,839.6),ear(1.5,14.7,13.5,14.7,20,40,838.5,7.5,30),ear(585.3,598.5,585.3,586.5,20,40,838.5,592.5,30))
for x in (180,589.4): rf=rf.cut(yc(2.3,10,20,x,826))
add('rail_front',rf,'F','steel',GREY,'SGCC 1.2 ㄱ')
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
fp=U(box(.5,599.5,0,tk,ZK+.6,776.9),*[box(x-12,x+5,2.15,2.95,34,ZK+4.5) for x,_,_ in BN],*[box(x-12,x+5,.5,2.95,ZK+3,ZK+4.5) for x,_,_ in BN],*[box(x-12,x-6,2.9,4.25,46.05,47.3) for x,_,_ in BN]).cut(yc(196,-5,5))
for x in (3,588):
    for z in (250,700): fp=U(fp,box(x,x+9,.5,3.2,z,z+1),box(x,x+9,2.4,3.2,z,z+17))
for x,_,z in BN: fp=fp.cut(yc(2.3,0,5,x,z))
fp=U(fp,rev([(196,0),(R_TO+22,8),(R_TO+22,13.6),(R_TO+21.2,13.6),(R_TO+21.2,8.0),(195.2,0)]) if False else yt(196,195.2,0,13))
add('front_panel',fp,'F','steel',WHITE,'SPCC 0.8 분체, 문 구멍 턱 말음')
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
add('ui_carrier',U(box(150,594,0.2,3.6,778,845).cut(box(222,584.5,-1,4,781,839)),yc(5,3.5,15.9,180,826),yc(4.3,3.5,15.9,589.4,826)).cut(yc(1.65,4,20,180,826)).cut(yc(1.65,4,20,589.4,826)),'F','abs',INK,'ABS 받침')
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
dh=U(dh,box(10,28.5,206,238,784,795.9),cyl(5,(22.5,238,783),(22.5,238,795.9)),cyl(5,(146.5,33,822),(146.5,33,838.3)),box(142,147,28,38,822,834)).cut(cyl(1.65,(22.5,238,784),(22.5,238,800))).cut(cyl(1.65,(146.5,33,823),(146.5,33,840)))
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
add('hose_disp',sweep([(92,222.5,737.0),(92.3,222.3,724),(106,212,707),(132,187,700),(145.5,180,686),(150.2,180,675.0)],17.5,15),'B','epdm',RUB,'세제함 -> 수조 주름 호스, 안지름 30. 편 길이 135 이상 (평소 접혀 있고 34 mm 처져도 안 팽팽함)')
x_,z_=152,668
pb=box(440,566,400,545,752,790).cut(box(442,564,402,543,754,796))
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
add('door_lock',U(box(68,98,2,34,410,470),box(62,104,1.6,38,470,471.5),box(62,104,36.5,38,464,471.5),box(62,63.5,1.6,38,464,471.5),box(102.5,104,1.6,38,464,471.5)).cut(yc(1.65,0,20,80,418)).cut(yc(1.65,0,20,80,462)),'F','abs',INK,'문 잠금 (자석 2중 코일, 정전 때 잠긴 채, 잠금 접점이 모터 전원을 직접 끊음, 위 지붕), 꺼졌을 때 안에서 50 N 으로 열림 목표')
add('pressure_sensor',box(152,182,540,560,770,790),'F','abs',INK,'수위·거품 압력 센서 (뒤 가로대에 끼움)')
ax,ay=67.0,314.0
add('air_trap',U(box(54,80,300,328,190,272),box(50,70,288.05,291,262,322).cut(yc(266.6,280,300)),box(54,70,288.05,302,262,272),cyl(8,(80-1,314,200),(92,314,200)),cyl(5,(67,314,271),(67,314,284))).cut(box(56,78,302,326,192,270)).cut(cyl(6,(77,314,200),(93,314,200))).cut(cyl(3,(67,314,269),(67,314,286))).cut(yc(2.8,280,300,*[q for q in pol(R_TB+10.4,208)])),'M','pp','#DDE3E8','수위 공기실: 안 단면 528 mm2, 안폭 22 이상, 관 출구는 가장 높은 물보다 위')
P['tub_rear']['s']=U(P['tub_rear']['s'],cyl(8,(190,314,172),(207,314,172)).cut(box(207.5,300,290,340,150,200))).cut(cyl(6,(185,314,172),(215,314,172)))
add('hose_trap',sweep([(93,314,200),(120,314,196),(155,314,178),(189,314,172)],8,6),'B','epdm',RUB,'수조 - 공기실 호스')
add('hose_level',sweep([(67,314,285.2),(65,314,292),(44,306,308),(18,292,375),(13,340,470),(17,425,585),(60,510,690),(150,545,752),(167,550,766.5)],3.5,1.8),'B','epdm',RUB,'수위 압력 호스, 꺾임 없이 고정 클립 3')
add('accel',box(R_TB+4.4,R_TB+10.4,120,150,-10,10).rotate(V(0,0,0),V(0,1,0),-128).translate(V(CX,0,CZ)),'M','pcb','#1B5E3A','3축 가속도 센서 ±8 g, 수지 채움, 수조 앞 둘레 위쪽')
add('drain_aid',sweep([(452,40,56),(452,36,50),(452,26,46),(452,8,46)],4,2.5),'F','epdm',RUB,'남은 물 빼는 작은 호스, 마개')
for i,(x,z) in enumerate(TBX): add(f'transport_bolt_{i+1}',U(cyl(4.6,(x+.07,Y_TR+12,z+.05),(x,604,z)),cyl(10,(x,603.4,z),(x,612,z)),cyl(9,(x,Y_TR+33,z),(x,598,z))),'T','steel','#C8452F','운송 볼트 (쓰기 전 뺌)'); P['rear_panel']['s']=P['rear_panel']['s'].cut(yc(10.5,590,610,x,z))
# ================= D 문: 건조기 D2 고리·유리·숨은 경첩 (중심만 530 -> 440)
DZ=CZ-530.0; DBS=[pol(203,a) for a in (52,80,110,145,215,250,280,308)]; HK=[(83.0,431.0),(83.0,449.0)]
ring=D2('door_ring_post')   # 걸쇠 기둥: 위가 평평하고 나사 머리 길이 빔
for x,z in HK: ring=ring.cut(yc(5.5,-14.9,0,x,z)); ring=U(ring,yc(5.05,-27.5,-14.85,x,z)).cut(yc(1.65,-27,-14,x,z))
ring=U(ring,*[yc(4.8,-24.5,-9,x,z) for x,z in DBS]).cut(*[yc(1.65,-22,0,x,z) for x,z in DBS])
add('door_ring',ring,'D','abs',INK,'건조기 문 고리 + 유리 그릇 나사 기둥 8')
add('door_trim',D2('door_trim',DZ),'D','abs','#B9B2A8','건조기 금속풍 고리 그대로 (Ø479)')
add('door_lens',D2('door_lens',DZ),'D','glass',GLASS,'건조기 문 앞 유리 그대로 (검은 강화 3.2)')
add('glass_foam',D2('glass_foam',DZ),'D','epdm',RUB,'유리 받침 띠')
add('door_bowl',rev([(0,62),(116,62),(141,50),(153,10),(158,-8),(188,-8),(188,-28.4),(182,-28.4),(182,-13),(153,-13),(148,8),(137,46),(114,57),(0,57)]),'D','glass','#AFC6D2','붕규산 유리 그릇 5 mm')
add('bowl_pad',yt(188,182,-29.35,-28.45),'D','epdm',RUB,'그릇과 앞 유리 사이 고무 0.9')
inn=rev([(163,-7.9),(208,-7.9),(208,-5),(163,-5)]).cut(box(470,520,-10,0,CZ-112,CZ+112).cut(yc(193,-12,2))).cut(box(85,94.5,-10,0,CZ-16,CZ+16)).cut(box(96,107,-10,0,497,512))
add('door_inner',inn,'D','abs',INK,'그릇 누름 테, 나사 8')
add('hinge_door',D2('hinge_door_holes'),'D','steel','#B9BDC1','건조기 숨은 경첩, 나사 자리를 안쪽으로 옮김 (디자인 hinge_post)')
for i,q in enumerate(D2('ring_sleeve_x4').Solids()): add(f'ring_sleeve_{i+1}',q,'D','steel',STEEL,'강 통 안 5.3 바깥 8 길이 5: 수지가 눌려 조임을 잃지 않게')
for n_ in ('hinge_pin','hinge_bush_1','hinge_bush_2','hinge_barrel_1_snap','hinge_barrel_2_snap'): add(n_,D2(n_,DZ),'D','abs' if 'barrel' in n_ or 'bush' in n_ else 'steel',WHITE if 'barrel' in n_ else '#B9BDC1','건조기 숨은 경첩 그대로')
for n_ in ('hinge_fixed','hinge_tap_1','finger_guard_ground'): add(n_,D2(n_,DZ),'F','abs' if 'guard' in n_ else 'steel','#B9BDC1' if 'guard' not in n_ else WHITE,'건조기 숨은 경첩 그대로')
RCS=box(504.5,542.75,5,5.8,CZ-104.25,CZ+104.25)
# 구멍은 막이 앞 테 (x543) 뒤에 숨고 위아래 틈 0.25
fpx=P['front_panel']['s'].cut(box(504.5,542.75,-1,6,CZ-104.25,CZ+104.25)); fpx=U(fpx,box(503.7,543.55,0,5.8,CZ-105.05,CZ+105.05).cut(box(504.5,542.75,-1,5,CZ-104.25,CZ+104.25)))
HG=[(523.0,CZ-76,-3.2,14),(523.0,CZ+76,-3.2,14),(528.0,CZ-45,0,10),(528.0,CZ+45,0,10)]
for x,z,_,_ in HG: fpx=fpx.cut(yc(2.75,0,7,x,z))
P['front_panel']['s']=fpx.cut(box(84,95.5,-2,3,CZ-10,CZ+10))
hk=D2('latch_hook_screw',DZ).cut(*[yc(5.1,-20,-14.8,x,z) for x,z in HK]); hk=U(hk,*[yc(5.2,-14.8,-12.8,x,z) for x,z in HK]).cut(*[yc(4.6,-12.8,-4,x,z) for x,z in HK],*[yc(2.2,-20,-4,x,z) for x,z in HK])
add('door_hook',hk,'D','steel',STEEL,'항복 355 MPa 이상 강판 (잠긴 문 550 N 에서 발 휨 약 260, 손 계산). 건조기 걸쇠 + 나사 자리 둘을 평평한 2.0 원판으로 (경사진 발에서는 머리가 반만 눌리고 고리에 닿았음). 고리에 나사 둘로 바로 묶임')
P['door_lock']['s']=P['door_lock']['s'].cut(box(84,95.5,0,20,CZ-8,CZ+8))
HD=[(447.27,287.5),(447.27,592.5),(462.4,303.73),(462.4,576.27)]
# 외장 나사
for s,x in (('L',7.5),('R',592.5)):
    for y in NS: screw(f'scr_base_{s}{y}','M4x8 T20 + 용접 너트 (밑에서)',(x,y,20),(0,0,1),4,8,['base_pan'],f'side_panel_{s}','F',hd=8,hh=2.4)
    for y in YB[s]: xx=9 if s=='L' else 591; screw(f'scr_bar_{s}{y}','M5x10 낮은 머리 + 용접 너트 (윗판 아래)',(xx,y,846),(0,0,-1),5,7,[f'side_panel_{s}'],f'spring_rail_{s}','F',hd=8.5,hh=2.4)
    for y,ra in ((30,'rail_front'),(587,'rail_rear')): screw(f'scr_rail_{s}{y}','M4x8 낮은 머리 + 용접 너트',(x,y,846),(0,0,-1),4,6,[f'side_panel_{s}'],ra,'F',hd=8,hh=2.2)
for x in (7,593):
    for z in (120,320,560,750): screw(f'scr_rear_{x}_{z}','M4x8 이빨 와셔 + 용접 너트 (접지)' if z==320 else 'ST4.2x9.5 버링',(x,599.4,z),(0,-1,0),4.0 if z==320 else 4.2,6 if z==320 else 9.5,['rear_panel'],'side_panel_'+('L' if x<300 else 'R'),'F',hd=8,hh=2)
for x in (150,450): screw(f'scr_rear_b{x}','M4x8 + 용접 너트',(x,599.4,35),(0,-1,0),4,6,['rear_panel'],'base_pan','F',hd=8,hh=2)
for x in (200,420): screw(f'scr_rear_t{x}','M4x8 + 용접 너트',(x,599.4,811),(0,-1,0),4,6,['rear_panel'],'rail_rear','F',hd=8,hh=2); screw(f'scr_top_{x}','M4x8 + 용접 너트',(x,599.4,831),(0,-1,0),4,6,['top_panel'],'rail_rear','F',hd=8,hh=2)
for x,_,z in BN: screw(f'scr_front_{x}','M4x8 이빨 와셔 + 용접 너트 (접지, 아래 덮개 뒤)',(x,2.15,z),(0,1,0),4,6,['front_panel'],'base_pan','F',hd=8,hh=2)
for x,z,y_,l_ in HG: screw(f'scr_hinge_{int(z)}',f'M5x{l_} (강판 4 탭)',(x,y_,z),(0,1,0),5,l_,(['finger_guard_ground'] if y_<0 else [])+['hinge_fixed','front_panel'],'hinge_tap_1','F',hd=9,hh=2.5)
for i,(x,z) in enumerate(HD): screw(f'scr_hdoor_{i+1}','M5x8 검은 머리 (3 mm 판 전조 탭, 물림 3.0 예외, 3.5 N·m + 고정제)',(x,-20,z),(0,-1,0),5,8,[f'ring_sleeve_{(1,3,2,4)[i]}','door_ring'],'hinge_door','D',hd=9,hh=3)
for z in (418,462): screw(f'scr_lock_{z}','PT4x12 접시, 흰 머리',(80,0,z),(0,1,0),4,12,['front_panel'],'door_lock','F',hd=7,hh=1.6)
screw('scr_pump_1','M5x12 + 고무 와셔 + 용접 너트 (앞에서, 아래 덮개와 막이 판 뒤)',(470,29.5,31),(0,1,0),5,12,['pump'],'base_pan','F',hd=10,hh=2.4)
for i,x in enumerate((470,553)): add(f'pump_grommet_{i+1}',U(yt(11,4.05,130.1,133.95,x,46),yt(7.95,4.05,133.9,135.3,x,46),yt(11,4.05,135.25,139,x,46)),'F','epdm',RUB,'펌프 뒤 고무 꽂이: 앞으로 당기면 빠짐')
for y in (425,518): screw(f'scr_pcb_{y}','PT4x12',(578,y,797.95),(0,0,-1),4,12,['spring_rail_R'],'pcb_box','F',hd=8,hh=2)
screw('scr_pcb_r','PT4x12',(520,576.2,785),(0,-1,0),4,12,['rail_rear'],'pcb_box','F',hd=8,hh=2)
for x in (48,142): screw(f'scr_valve_{x}','PT4x12',(x,576.2,816),(0,-1,0),4,12,['rail_rear'],'inlet_valves','F',hd=8,hh=2)
for x in (180,589.4): screw(f'scr_ui_{x}','PT4x12',(x,17.2,826),(0,-1,0),4,12,['rail_front'],'ui_carrier','F',hd=8,hh=2)
for i,(x,z) in enumerate(GS): screw(f'scr_guard_{i+1}','M4x8 낮은 머리 + 용접 너트',(x,1.7,z),(0,1,0),4,8,['guard_plate_L' if i<2 else 'guard_plate_R'],'base_pan','F',hd=8,hh=1.5)
screw('scr_disp_r','PT4x12',(22.5,238,797.95),(0,0,-1),4,12,['spring_rail_L'],'dispenser_box','F',hd=8,hh=2)
screw('scr_disp_f','PT4x12',(146.5,33,839.6),(0,0,-1),4,12,['rail_front'],'dispenser_box','F',hd=8,hh=2)
for i,(x,z) in enumerate(DBS): screw(f'scr_door_{i+1}','PT4x12',(x,-5,z),(0,-1,0),4,12,['door_inner'],'door_ring','D',hd=8,hh=2)
for i,(x,z) in enumerate(HK): screw(f'scr_hook_{i+1}','PT4x14',(x,-12.75,z),(0,-1,0),4,14,['door_hook'],'door_ring','D',hd=8,hh=2)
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
            a=V(*s['ax']);p=V(*s['p']); P[c]['s']=P[c]['s'].cut(cq.Solid.makeCylinder(s['d']/2+.3,s['L'],p-a*.01,a)).clean() if c not in('motor','tub_front','cw_top','cw_front_L','cw_front_R') else P[c]['s']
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
    for k,v in P.items(): cq.exporters.export(cq.Workplane(obj=v['s']),f'{H0}/cad/parts/{k}.step')
    json.dump({k:dict(g=v['g'],mat=v['mat'],color=v['color'],proc=v['proc'],m=round(v['m'],3)) for k,v in P.items()},open(f'{H0}/cad/parts.json','w'),ensure_ascii=False,indent=1)
