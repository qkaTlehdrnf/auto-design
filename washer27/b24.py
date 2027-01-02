import sys,json,math,os
H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0)
import cadquery as cq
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
add('drum_back',rev([(0,Y_DB-22),(85,Y_DB-22),(97,Y_DB),(R_DR,Y_DB),(R_DR,Y_DB+.8),(96.5,Y_DB+.8),(84.5,Y_DB-21.2),(0,Y_DB-21.2)]),'R','sts',STEEL,'STS430 0.8 프레스, 가운데 22 오목')
for i in range(3):
    a=90+120*i
    l=cq.Workplane('XZ',origin=(CX,Y_DF+12,CZ)).polyline([(R_DR-.1,-42),(R_DR-38,-14),(R_DR-44,0),(R_DR-38,14),(R_DR-.1,42)]).close().extrude(-(Y_DB-Y_DF-24)).val()
    l=l.intersect(yc(R_DR-.05,0,600)).cut(cq.Workplane('XZ',origin=(CX,Y_DF+15,CZ)).polyline([(R_DR+2,-38),(R_DR-35,-12),(R_DR-41,0),(R_DR-35,12),(R_DR+2,38)]).close().extrude(-(Y_DB-Y_DF-30)).val())
    add(f'lifter_{i+1}',l.rotate(V(CX,0,CZ),V(CX,1,CZ),-a),'R','pp',INK,'PP 사출, 드럼 밖에서 걸어 끼움 + 나사 1')
# 스파이더: 허브 + 팔 3 (ㄷ 단면) + 끝 발
def arm():
    # 옆 벽 2 + 뒤 웹. 반지름 x, 폭 z, 깊이 y. 앞면은 오목을 따라감
    ys=[(22,Y_DB-20.6),(84,Y_DB-20.6),(98.5,Y_DB+1.0),(R_DR-.4,Y_DB+1.0),(R_DR-.4,Y_DE-1),(97,Y_DE-7),(60,Y_DB+8),(22,Y_DB+8)]
    full=cq.Workplane('XY',origin=(0,0,-22)).polyline(ys).close().extrude(44).val()
    inner=[(34,Y_DB-30),(82,Y_DB-30),(97.5,Y_DB-9),(228,Y_DB-9),(228,Y_DE-8),(97,Y_DE-13.5),(60,Y_DB+1.5),(34,Y_DB+1.5)]
    return full.cut(cq.Workplane('XY',origin=(0,0,-16)).polyline(inner).close().extrude(32).val())
SPA=[30,150,270]
arms=[arm().rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)) for a in SPA]
hub=rev([(0,Y_DB-20.6),(36,Y_DB-20.6),(36,Y_DB+8),(28,Y_DB+10),(0,Y_DB+10)])
shaft=U(yc(17,Y_DB-18,Y_DB+10),yc(21,Y_DB+10,473.9),yc(15,473.9,BR['y0']-9),yc(12.5,BR['y0']-9,553),yc(9.97,553,566.5)).cut(yc(4.2,545,570))
sp=U(hub,*arms).cut(yc(17,Y_DB-18,Y_DB+12))
for a in SPA:    # 끝 발의 반지름 나사 구멍 2개씩 (M6)
    for dz in (-12,12):
        p=V(R_DR-22,Y_DB+12,dz); c=cq.Solid.makeCylinder(2.75,30,p,V(1,0,0)).rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)); sp=sp.cut(c)
        q=cq.Vector(R_DR+t,Y_DB+12,dz); rr=math.radians(a)
        pt=(CX+q.x*math.cos(rr)-dz*math.sin(rr),Y_DB+12,CZ+q.x*math.sin(rr)+dz*math.cos(rr))
        screw(f'scr_spider_{a}_{"a" if dz<0 else "b"}','M6x20 STS A2-70, 알루미늄 탭 1.5d 이상 + 절연 와셔',pt,(-math.cos(rr),0,-math.sin(rr)),6,19,['drum_shell'],'spider','R',hd=13,hh=3)
add('spider',sp,'R','al',GREY,'ADC12 다이캐스트 + 전착 도장 (염소계 세제 부식: 팔 안쪽 물 빠짐)')
add('shaft',shaft,'R','steel','#C9CCCF','SCM440 QT, 스파이더에 넣어 주조(널링), 실 자리에 STS 부시')
pul=U(yt(PUL_R,PUL_R-9,Y_BELT-9,Y_BELT+9),yt(27,10,552.5,Y_BELT+6),*[box(18,PUL_R-5,Y_BELT-4,Y_BELT+3,-11,11).rotate(V(0,0,0),V(0,1,0),-k*60).translate(V(CX,0,CZ)) for k in range(6)])
add('pulley',pul,'R','al',GREY,'ADC12, 폴리 V J형 6산')
screw('scr_pulley','M8x25 10.9 + 접시 와셔, 나사 고정제',(CX,Y_BELT+6,CZ),(0,-1,0),8,22,['pulley'],'shaft','R',hd=24,hh=6)
# ================= M 매달린 묶음
# 수조 앞
tf=rev([(R_TO,Y_TF-14),(R_TO+4,Y_TF-14),(R_TO+4,Y_TF),(R_TB+T_TB,Y_TF),(R_TB+T_TB,Y_TS-6),(R_TB+16,Y_TS-6),(R_TB+16,Y_TS),(R_TB,Y_TS),(R_TB,Y_TF+3),(R_TO,Y_TF+3)])
SX0,SX1,SZ=205.0,395.0,148.0      # 히터 자리 (아래로 내민 통)
sump_o=box(SX0,SX1,Y_TF+2,Y_TS,SZ,CZ-215); sump_i=box(SX0+3,SX1-3,Y_TF+5,Y_TS+1,SZ+3,CZ-200)
tf=U(tf,sump_o.cut(yc(R_TB+1,0,600))).cut(sump_i.cut(yc(R_TB-1,0,600)))
tf=tf.cut(box(250,350,Y_TF-1,Y_TF+6,158,180))    # 히터 꽂는 구멍
tf=U(tf,cyl(13.5,(160,190,652),(152,190,671)).cut(yc(R_TB+1,0,600))).cut(cyl(11,(168,190,633),(151,190,673.4)))
tf=U(tf,cyl(19,(350,150,SZ-22),(350,150,SZ+1))).cut(cyl(16,(350,150,SZ-23),(350,150,SZ+5)))  # 배수구
# 수조 뒤
wall=[(R_TB,Y_TS),(R_TB+16,Y_TS),(R_TB+16,Y_TS+6),(R_TB+T_TB,Y_TS+6),(R_TB+T_TB,Y_TR+4),(54,Y_TR-5),(54,552),(37,552),(37,530.9),(37,Y_SEAL[0]-.5),(54,Y_SEAL[0]-.5),(R_TB,Y_TR)]
tr=rev(wall)
ribs=[]
for k in range(12):
    a=15+30*k
    r=cq.Workplane('XY',origin=(0,0,-1.75)).polyline([(50,Y_TR-6),(R_TB+2.5,Y_TR+2),(R_TB+2.5,Y_TR+14),(150,Y_TR+50),(50,Y_TR+68)]).close().extrude(3.5).val()
    ribs.append(r.rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)))
ribs+=[yt(152,148.5,Y_TR-2,Y_TR+44),yt(R_TB+T_TB,R_TB-.2,Y_TR+2,Y_TR+14),yt(208,205,Y_TR-2,Y_TR+26)]
sump_r=box(SX0,SX1,Y_TS,452,SZ,CZ-215).cut(yc(R_TB+1,0,600))
tr=U(tr,*ribs,sump_r).cut(box(SX0+3,SX1-3,Y_TS-1,449,SZ+3,CZ-200).cut(yc(R_TB-1,0,600)))
tr=tr.cut(yc(R_TB,Y_TS-1,Y_TR-14)) if False else tr
# 이음 나사 (둘레 12, 옆 19 mm 틈을 지키려 수평 ±20도는 비움) + 히터통 나사 귀
BA=[28,50,72,94,116,138,152,208,228,312,332]
for a in BA:
    x,z=pol(R_TB+9.5,a); tr=tr.cut(yc(2.1,Y_TS-1,Y_TS+15,x,z)); tr=U(tr,yt(6.2,2.1,Y_TS+5,Y_TS+17,x,z))
    tf=tf.cut(yc(2.8,Y_TS-7,Y_TS+1,x,z))
    screw(f'scr_tub_{a}','PT5x20 (PP-GF30 보스, 물림 14)',(x,Y_TS-6,z),(0,1,0),5,20,['tub_front'],'tub_rear','M',hd=10,hh=3)
for sx in (SX0-7,SX1+7):
    z=190.0
    tf=U(tf,box(min(sx-7,sx+7),max(sx-7,sx+7),Y_TS-6,Y_TS,z-8,z+8)).cut(yc(2.8,Y_TS-7,Y_TS+1,sx,z))
    tr=U(tr,box(sx-7,sx+7,Y_TS,Y_TS+18,z-8,z+8)).cut(yc(2.1,Y_TS-1,Y_TS+15,sx,z))
    screw(f'scr_tub_s{int(sx)}','PT5x20',(sx,Y_TS-6,z),(0,1,0),5,20,['tub_front'],'tub_rear','M',hd=10,hh=3)
# 베어링 하우징 (강 인서트)
ins=rev([(BF['D']/2,BF['y0']),(36.9+.1,BF['y0']-.2),(54,BF['y0']-.2)]) if False else None
bh=yt(47,31,BF['y0'],552).cut(yc(36,BF['y0']-1,BF['y0']+19)).cut(yc(31,530.9,553)).cut(yc(27,BF['y0']-1,553))
bh=yc(46,BF['y0']-.0,549).cut(yc(36,BF['y0']-1,BF['y0']+19.2)).cut(yc(31,BR['y0'],553)).cut(yc(28,480,540))
tr=tr.cut(yc(46,BF['y0'],549)).cut(yc(31.5,540,560))
tr=tr.cut(yc(36,Y_SEAL[0]-2,Y_SEAL[1]+1)).cut(yc(27,460,560))
lip=None
add('bearing_housing',bh,'M','al',GREY,'ADC12 인서트, 수조 사출에 넣어 성형 (바깥 둘레 홈)')
add('bearing_front',yt(36,15,BF['y0'],BF['y0']+19),'M','steel','#DADDE0','표준품 6306-2RS C3',mass=.35)
add('bearing_rear',yt(31,12.5,BR['y0'],BR['y0']+17),'M','steel','#DADDE0','표준품 6305-2RS C3',mass=.23)
add('shaft_seal',yt(35.9,21.2,*Y_SEAL),'M','epdm',RUB,'NBR 3입술 42x72x9.5')
# 걸이 귀·댐퍼 귀·모터 귀
def lug(a,y,r0=R_TB+1,r1=R_TB+22,w=7,rh=4.1):
    x0,z0=pol(r0,a);x1,z1=pol(r1,a); l=box(0,r1-r0+6,y-w,y+w,-9,9).rotate(V(0,0,0),V(0,1,0),-a).translate(V(x0,0,z0))
    return l.cut(cyl(rh,(x1,y-w-1,z1),(x1,y+w+1,z1)))
Y_SP=300.0; A_SP=40; Y_DM=(190.0,380.0); A_DM=(232,308)
SPT=[pol(R_TB+22,A_SP),pol(R_TB+22,180-A_SP)]
tr=U(tr,lug(A_SP,Y_SP+3),lug(180-A_SP,Y_SP+3)); 
DMT=[]
for a in A_DM:
    tf=U(tf,lug(a,Y_DM[0],r1=R_TB+20).cut(sump_i)); tr=U(tr,lug(a,Y_DM[1],r1=R_TB+20).cut(box(SX0+3,SX1-3,Y_TS-1,449,SZ+3,CZ-200)))
MX,MZ=MOT
mb=[]
for dx,dz in ((-52,58),(40,66)):
    px,pz=MX+dx,MZ+dz
    mb.append((px,pz))
    dd=V(px-CX,0,pz-CZ); q=dd.normalized()*(R_TB+1.5); 
    tr=U(tr,cyl(9,(CX+q.x,455,CZ+q.z),(CX+q.x,478,CZ+q.z)),yc(9,455,478,px,pz),box(-9,9,455,478,0,(dd-q).Length).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(px-(CX+q.x),pz-(CZ+q.z)))).translate(V(CX+q.x,0,CZ+q.z)))
    
tr=tr.cut(yc(R_TB-.03,Y_TS-1,Y_TR-12))
for px,pz in mb: tr=tr.cut(yc(3.4,460,480,px,pz))
# 윗 추 자리, 운송 볼트 자리
TBX=[(CX-163,CZ+161),(CX+163,CZ+161),(CX-172,CZ-148),(CX+118,CZ-118-20)]
for x,z in TBX[:3]: tr=U(tr,yc(11,Y_TR-.5,Y_TR+30,x,z)).cut(yc(4.93,Y_TR+10.3,Y_TR+31,x+.07,z+.05))
TBX=TBX[:3]
# 윗 추 (콘크리트) 보스 4
CW=(208.0,430.0,120.0,265.0)
add('tub_front',tf,'M','ppgf',TUBC,'PP-GF30 사출')
add('tub_rear',tr,'M','ppgf',TUBC,'PP-GF30 사출 + 알루미늄 베어링통 인서트')
# 앞 추 (아래 반달 2개) 콘크리트
_=0
def ringsec(a0,a1,r0,r1,y0,y1):
    n=24; pts=[pol(r1,a0+(a1-a0)*i/n) for i in range(n+1)]+[pol(r0,a1-(a1-a0)*i/n) for i in range(n+1)]
    return prism_xz(pts,y0,y1)
CWF=[('L',98,262),('R',-82,82)]
for nm,a0,a1 in CWF:
    c=ringsec(a0,a1,186,258,Y_TF-34,Y_TF-.5)
    c=c.cut(box(240,360,0,90,140,200))
    for a in ((115,180,240) if nm=='L' else (-60,0,65)):
        x,z=pol(220,a); c=c.cut(yc(4.2,0,Y_TF,x,z)).cut(yc(9,0,Y_TF-22,x,z))
        P['tub_front']['s']=U(P['tub_front']['s'],yc(7,Y_TF-.5+.5,Y_TF+9,x,z)).cut(yc(2.6,Y_TF-1,Y_TF+8,x,z))
        screw(f'scr_cwf_{nm}{a}','PT6x30 + 와셔 (보스 물림 9 -> 아래 표 미달 주의)',(x,Y_TF-22,z),(0,1,0),6,30,[f'cw_front_{nm}'],'tub_front','M',hd=15,hh=4)
    add(f'cw_front_{nm}',c,'M','conc',CONC,'콘크리트 2.4')
ct=box(CW[0],CW[1],CW[2],CW[3],CZ+200,CZ+370).cut(yc(R_TB+9,0,600))
pts_b=[(226,140),(412,140),(226,246),(412,246)]
add('cw_top',ct,'M','conc',CONC,'콘크리트 2.4, 위 추')
# 벨로즈, 히터, 모터, 벨트
add('door_gasket',rev([(R_TO-4,10),(R_TO+20,10),(R_TO+20,13),(R_TO+1,13),(R_TO+1,28),(R_TO+12,34),(R_TO+12,50),(R_TO+6,58),(R_TO+6,Y_TF-10),(R_TO+4.1,Y_TF-10),(R_TO+4.1,Y_TF-14.1),(R_TO-2,Y_TF-14.1),(R_TO-2,54),(R_TO+9,47),(R_TO+9,37),(R_TO-2,31),(R_TO-4,28)]),'B','epdm','#6E7378','EPDM 60±5, 항균제 대신 물 빠짐 구멍 3 + 접힘 얕게')
hz=167.0
add('heater',U(cyl(4,(262,Y_TF+4,hz),(262,435,hz)),cyl(4,(338,Y_TF+4,hz),(338,435,hz)),box(258,342,431,439,hz-4,hz+4),box(252,348,Y_TF-3.5,Y_TF+2.9,159.5,178.5)),'M','sts','#9AA0A6','시즈 히터: 230 V 2,000 W / 120 V 1,000 W (권선만 다름), 온도 퓨즈 2, NTC 일체',mass=.45)
mot=U(yc(60,438,536,MX,MZ),yc(8,536,545,MX,MZ)); ears=[]
for px,pz in mb:
    dd=V(px-MX,0,pz-MZ); ears.append(box(-10,10,442,454.7,40,dd.Length+9).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(dd.x,dd.z))).translate(V(MX,0,MZ)))
mot=U(mot,*ears)
for px,pz in mb: mot=mot.cut(yc(3.4,430,460,px,pz)); screw(f'scr_motor_{int(px)}','M6x30 + 인서트 너트 (수조 보스)',(px,442,pz),(0,1,0),6,30,['motor'],'tub_rear','M',hd=13,hh=4)
add('motor',mot,'M','steel','#5E646B','BLDC(PMSM) 안쪽 회전자, 정격 700 W 연속·최대 15,000 rpm, 권선 온도 NTC',mass=4.2)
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
sl=U(box(0,tk,1.5,598.5,22,846),box(0,14,1.5,1.5+tk,22,770),box(0,14,597.7,598.5,22,846),box(0,14,1.5,598.5,845.2,846))
# 옆판 세로 눌림 (강성) 3줄
for y in (150,300,450): sl=U(sl,box(0,0.8,y-1,y+1,80,780).translate(V(.8,0,0)),) 
srr=sl.mirror('YZ',V(CX,0,0))
add('side_panel_L',sl,'F','steel',WHITE,'SPCC/PCM 0.8 분체, 눌림 3줄'); add('side_panel_R',srr,'F','steel',WHITE,'SPCC/PCM 0.8 분체, 눌림 3줄')
base=box(1,599,3,597,20,46).cut(box(2.2,597.8,4.2,595.8,21.2,47))
for fx in (45,555):
    for fy in (45,555): base=base.cut(cyl(5.2,(fx,fy,10),(fx,fy,30)))
DB=[]   # 댐퍼 아래 점
for a,y in [(A_DM[0],Y_DM[0]),(A_DM[0],Y_DM[1]),(A_DM[1],Y_DM[0]),(A_DM[1],Y_DM[1])]:
    x1,z1=pol(R_TB+20,a); x0=x1-52 if a<270 else x1+52; z0=52.0; DB.append(((x0,y,z0),(x1,y,z1)))
    sx=-1 if a<270 else 1
    base=U(base,box(x0-14,x0+14,y-18,y-16,21,62),box(x0-14,x0+14,y+16,y+18,21,62)).cut(cyl(4.1,(x0,y-20,z0),(x0,y+20,z0)))
add('base_pan',base,'F','steel',GREY,'SPHC 1.2 바닥판 + 댐퍼 받침 (용접), 물 샘 감지 자리')
for i,(fx,fy) in enumerate([(45,45),(555,45),(45,555),(555,555)]): add(f'foot_{i+1}',U(cyl(20,(fx,fy,0),(fx,fy,10)),cyl(5,(fx,fy,10),(fx,fy,38)),cyl(9,(fx,fy,21.3),(fx,fy,27)),cyl(9,(fx,fy,13),(fx,fy,19.8))),'F','steel',RUB,'M10 조절 발 + 고무, 잠금 너트')
rp=box(14.3,585.7,597.0,597.8,48,800)
rp=U(box(1,599,598.6,599.4,48,845))
add('rear_panel',rp,'F','steel',GREY,'SGCC 0.8, 풀리 점검 겸용 (나사 10)')
# 위 가로대 앞·뒤 + 스프링 걸이 옆대
add('rail_front',U(box(150,585,16,17.2,792,838) ,box(15,585,16,44,838.4,839.6),box(150,585,16,17.2,836,839.6)),'F','steel',GREY,'SGCC 1.2 ㄱ')
add('rail_rear',U(box(15,585,575,576.2,780,838),box(15,585,548,576.2,836.8,838)),'F','steel',GREY,'SGCC 1.2 ㄱ')
SPB=[]
for s,(lx,lz) in (('L',SPT[1]),('R',SPT[0])):
    sg=-1 if s=='L' else 1; x0=CX+sg*(298.2-.0); xh=CX+sg*272
    bar=U(box(min(x0,x0-sg*1.6),max(x0,x0-sg*1.6),270 if s=='L' else 45,574,796,835.5),box(min(x0,x0-sg*30),max(x0,x0-sg*30),270 if s=='L' else 45,574,796,798),box(min(xh-9,xh+9),max(xh-9,xh+9),Y_SP-4,Y_SP+10,798,812)).cut(cyl(3,(xh-20,Y_SP+3,806),(xh+20,Y_SP+3,806)))
    add(f'spring_rail_{s}',bar,'F','steel',GREY,'SGCC 1.6 옆대 (앞뒤 가로대에 점용접), 스프링 걸이')
    SPB.append(((xh,Y_SP+3,796.0),(lx,Y_SP+3,lz)))
    a_,b_=V(xh,Y_SP+3,795.5),V(lx,Y_SP+3,lz+15)
    add(f'spring_{s}',cyl(14,a_.toTuple(),b_.toTuple()),'S','steel','#7E848A','SWP-B 선 Ø3.6, 평균 지름 24 인장 스프링 8 N/mm (CAD 는 바깥 부피)',mass=.35)
for i,(a_,b_) in enumerate(DB):
    a_,b_=V(*a_),V(*b_); u=(b_-a_).normalized(); Lg=(b_-a_).Length
    s=U(cyl(13,(a_+u*9).toTuple(),(a_+u*(Lg*.6)).toTuple()),cyl(7,(a_+u*(Lg*.55)).toTuple(),(b_-u*13).toTuple()),cyl(11,(a_.x,a_.y-14,a_.z),(a_.x,a_.y+14,a_.z)))
    add(f'damper_{i+1}',s,'S','abs',RUB,f'마찰 댐퍼 {F_DMP:.0f} N (폼 + 그리스), 핀 Ø8',mass=.25)
fp=box(.5,599.5,0,tk,70,772).cut(yc(196,-5,5))
fp=U(fp,rev([(196,0),(R_TO+22,8),(R_TO+22,13.6),(R_TO+21.2,13.6),(R_TO+21.2,8.0),(195.2,0)]) if False else yt(196,195.2,0,13))
add('front_panel',fp,'F','steel',WHITE,'SPCC 0.8 분체, 문 구멍 턱 말음')
kk=box(1,599,-1.2,1.3,20,69.4); add('kick_plate',kk.cut(box(440,560,-2,3,28,64)),'F','abs',WHITE,'ABS 아래 덮개'); add('filter_door',box(440.6,559.4,-1.2,1.3,28.6,63.4),'F','abs',WHITE,'배수 필터 문 (동전으로 여는 잠금, 아이 못 엶)')
tp=U(box(0,600,0,599.4,848.8,850),box(0,1.2,0,599.4,846.6,850),box(598.8,600,0,599.4,846.6,850)); add('top_panel',tp,'F','steel',WHITE,'PCM 0.8~1.2, 건조기 쌓기 받침 자리 4')
# 조작부·세제 서랍 (건조기 D2 앞면과 같은 줄: z773~849, 서랍 x1.8~147, 띠 x149~600)
add('band_control',box(149,598.2,-3,0,774,846),'F','glass',GLASS,'건조기 D2 와 같은 검은 유리 띠 (강화 3 mm)')
add('ui_pcb',box(236,560,4,9,785,832),'F','pcb','#1B5E3A','조작 기판 (건조기와 공통 보드 목표)')
add('ui_carrier',box(150,597,0.2,3.6,775,845).cut(box(232,564,-1,4,782,836)),'F','abs',INK,'ABS 받침')
add('drawer_front',box(1.8,147,-3,0,774,846),'W','glass',GLASS,'세제 서랍 앞 (띠와 이어짐)')
dr=box(10,139,0.2,232,777,828).cut(box(12,76,3,228,779.5,830)).cut(box(78.5,137,3,110,779.5,830)).cut(box(78.5,137,112.5,228,779.5,830)); add('drawer',dr,'W','pp','#E8ECEF','세제·유연제·예비 세제 서랍')
dh=box(6,143,4,262,771.5,834).cut(box(8.5,140.5,3,240,774,836)); dh=dh.cut(box(8.5,140.5,241,259,774,836)).cut(box(20,120,239,243,774,786)); dh=U(dh,cyl(14,(75,248,752),(75,248,772.5))).cut(cyl(11.5,(75,248,750),(75,248,776))); add('dispenser_box',dh,'F','pp','#DDE3E8','세제함 통 + 물 나누는 윗판 자리')
add('dispenser_lid',box(6,143,4,262,834.3,838) .cut(box(0,40,0,46,830,840)) if False else box(20,143,46,262,834.3,836.5),'F','pp','#DDE3E8','물 노즐 윗판')
add('inlet_valves',U(box(60,130,500,546,800,832),cyl(12,(75,546,815),(75,612,815)),cyl(12,(112,546,815),(112,612,815))),'F','pp','#E2C044','3구 급수 밸브 (온수는 선택), 역류 방지')
P['rear_panel']['s']=P['rear_panel']['s'].cut(box(55,132,590,605,798,832))
P['rail_rear']['s']=P['rail_rear']['s'].cut(box(55,132,570,580,797,834))
add('hose_inlet',sweep([(95,499.5,815),(95,420,812),(80,330,815),(80,262.3,815)],6,4),'F','epdm',RUB,'급수 안쪽 호스')
add('hose_disp',sweep([(75,248,751.5),(75,248,735),(95,235,712),(128,205,700),(149.5,190,677)],13,10.5),'B','epdm',RUB,'세제함 -> 수조 호스 (주름)')
x_,z_=152,668
add('pcb_box',box(440,568,400,545,752,794).cut(box(442,566,402,543,754,796)),'F','abs',GREY,'난연 ABS V-0 (접점 받침 GWFI 850/GWIT 775 성적서 조건), 뚜껑'); add('pcb_main',box(446,562,408,536,758,786),'F','pcb','#1B5E3A','주 기판: 인버터 + PFC (120/230 V 겸용), 방열판',mass=.7)
add('pump',U(cyl(8,(560,120,83),(570,120,83)),box(446,560,36,150,58,108) ,cyl(20,(500,3.2,48+35),(500,36,83)),cyl(13,(446,110,90),(425.2,110,90))).cut(box(430,570,30,160,40,57)),'F','pp','#3B5B8C','배수 펌프 BLDC 30 W + 손 닿는 필터',mass=.8)
add('hose_sump',sweep([(350,150,125.5),(350,148,112),(362,138,98),(395,118,90),(424.5,110,90)],14,12) if False else sweep([(350,150,125.8),(351,149,113),(368,136,98),(400,115,91),(424.3,110,90)],12.5,10.5),'B','epdm',RUB,'배수 주름 호스')
add('hose_drain',sweep([(570.5,120,83),(579,180,95),(585,330,300),(587,480,600),(582,568,740),(571,612,760)],9,7),'F','epdm',RUB,'배수 호스 (안쪽 높이 760 까지 올림: 사이펀 막이)') 
P['rear_panel']['s']=P['rear_panel']['s'].cut(cyl(13,(570.5,590,757),(570.5,610,757)))
P['rail_rear']['s']=P['rail_rear']['s']
add('door_lock',box(68,98,2,38,410,470),'F','abs',INK,'문 잠금 (자석 2중 코일, 회전 중 못 엶)')
add('pressure_sensor',box(152,182,540,560,770,790),'F','abs',INK,'수위·거품 압력 센서')
for i,(x,z) in enumerate(TBX): add(f'transport_bolt_{i+1}',U(cyl(4.8,(x,Y_TR+12,z),(x,604,z)),cyl(10,(x,603.4,z),(x,612,z)),cyl(9,(x,Y_TR+31,z),(x,598,z))),'T','steel','#C8452F','운송 볼트 (쓰기 전 뺌)'); P['rear_panel']['s']=P['rear_panel']['s'].cut(yc(10.5,590,610,x,z))
# ================= D 문 (건조기 D2 원형 문과 같은 지름 456)
add('door_ring',rev([(168,-30),(228,-30),(228,-2),(222,-2),(222,-24),(168,-24)]),'D','abs',INK,'먹색 ABS + 금속 느낌 얇은 테')
add('door_lens',rev([(0,-34),(226,-34),(226,-30.1),(0,-30.1)]),'D','glass',GLASS,'검은 강화유리 3.9 (가운데 들여다보는 창 Ø300)')
add('door_bowl',rev([(0,62),(120,62),(146,50),(158,10),(162,-8),(190,-8),(190,-23.9),(184,-23.9),(184,-13),(157,-13),(153,8),(142,46),(118,57),(0,57)]),'D','glass','#AFC6D2','붕규산 유리 그릇 5 mm')
add('door_inner',rev([(162.5,-7.9),(221.5,-7.9),(221.5,-5),(162.5,-5)]),'D','abs',INK,'안쪽 테, 나사 8')
add('door_hinge',U(box(528-20,528+14,-7,-1.1+.9,CZ-60,CZ+60)).cut(yc(228.6,-10,0)) ,'F','steel',GREY,'오른쪽 경첩 (건조기와 같은 방향), 앞판 뒤 보강판에 M5 4')
add('door_hook',box(74,82,-1.9,6,436,444),'D','steel',STEEL,'잠금 걸쇠')
P['front_panel']['s']=P['front_panel']['s'].cut(box(70,86,-2,3,430,450)); 
P['door_lock']['s']=P['door_lock']['s'].cut(box(72,84,0,3,432,448))
# 외장 나사
for s,x,ax in (('L',0,1),('R',600,-1)):
    for y in (80,300,520): screw(f'scr_base_{s}{y}','M4x8 T20 + 바닥판 클린치 너트',(x,y,34),(ax,0,0),4,8,[f'side_panel_{s}'],'base_pan','F',hd=8,hh=1.5)
for x in (7,593):
    for z in (120,320,560,780): screw(f'scr_rear_{x}_{z}','ST4.2x9.5 버링',(x,599.4,z),(0,-1,0),4.2,9.5,['rear_panel'],'side_panel_'+('L' if x<300 else 'R'),'F',hd=8,hh=2)
# 추 나사(윗 추): 옆 어깨 보스
for i,(x,y) in enumerate(pts_b):
    zt=CZ+370; zr=CZ+math.sqrt((R_TB+1)**2-(x-CX)**2)
    part='tub_front'
    bs=cyl(8,(x,y,zr-2),(x,y,zt-116)).cut(yc(R_TB+.5,0,600))
    P['cw_top']['s']=P['cw_top']['s'].cut(cyl(8.6,(x,y,zr-5),(x,y,zt-115.8))).cut(cyl(4.2,(x,y,600),(x,y,800))).cut(cyl(10,(x,y,zt-78),(x,y,800)))
    P[part]['s']=U(P[part]['s'],bs).cut(cyl(2.6,(x,y,zr+1),(x,y,800)))
    screw(f'scr_cwt_{i}','PT6x55 (물림은 표)',(x,y,zt-78),(0,0,-1),6,62,['cw_top'],part,'M',hd=17,hh=4)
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
