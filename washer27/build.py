import sys,json,math,os
H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0)
import cadquery as cq
from spec import *
P={}   # name -> shape, group(F 고정/M 매달린 묶음/R 회전/D 문), rho, mat, color, kind
RHO=dict(steel=7.85e-6,sts=7.75e-6,al=2.70e-6,ppgf=1.14e-6,pp=0.95e-6,abs=1.05e-6,conc=2.4e-6,epdm=1.25e-6,glass=2.5e-6,cu=4.2e-6,pcb=1.9e-6,pc=1.2e-6,pa=1.14e-6,pcabs=1.15e-6)
def add(n,s,g,mat,color,proc='',kind='part',mass=None):
    if isinstance(s,cq.Workplane): s=s.val() if s.size()==1 else cq.Compound.makeCompound(s.vals())
    assert n not in P,n
    assert s.isValid(),('invalid',n)
    P[n]=dict(s=s,g=g,mat=mat,color=color,proc=proc,kind=kind,mass0=mass,m=mass if mass is not None else s.Volume()*RHO[mat])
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
METAL='#B9B2A8'   # 건조기와 같은 금속풍 도장
# ================= R 회전체 (Y_DB 기준으로 씀)
t=T_DR; B=Y_DB
add('drum_shell',rev([(R_DR,Y_DF),(R_DR+t,Y_DF),(R_DR+t,Y_DE),(R_DR,Y_DE)]),'R','sts',STEEL,'STS430J1L 0.7, 말아 겹친 이음, 구멍 Ø3.5 피치 14 (구멍은 FEA 물성으로 환산, CAD 는 민면)')
add('drum_front',rev([(R_DO,Y_DF+6),(R_DO+t,Y_DF-8),(R_DO+8,Y_DF-8),(R_DO+18,Y_DF-.8),(R_DR,Y_DF-.8),(R_DR,Y_DF),(R_DO+17.5,Y_DF),(R_DO+7.5,Y_DF-7.2),(R_DO+1.5,Y_DF-7.2),(R_DO+.8,Y_DF+6)]),'R','sts',STEEL,'STS430 0.8 프레스, 앞 입 말음')
add('drum_back',rev([(0,B-CONE),(95,B-CONE),(200,B),(R_DR,B),(R_DR,B+.9),(199.8,B+.9),(94.8,B-CONE+.9),(0,B-CONE+.9)]),'R','sts',STEEL,'STS430 0.9 프레스, 가운데 40 원뿔, 스파이더 팔 따라 눌림')
for i in range(3):
    a=90+120*i
    l=cq.Workplane('XZ',origin=(CX,Y_DF+14,CZ)).polyline([(R_DR-.1,-46),(R_DR-44,-15),(R_DR-51,0),(R_DR-44,15),(R_DR-.1,46)]).close().extrude(-(B-Y_DF-28)).val()
    l=l.intersect(yc(R_DR-.05,0,900)).cut(cq.Workplane('XZ',origin=(CX,Y_DF+17,CZ)).polyline([(R_DR+2,-42),(R_DR-41,-13),(R_DR-48,0),(R_DR-41,13),(R_DR+2,42)]).close().extrude(-(B-Y_DF-34)).val())
    add(f'lifter_{i+1}',l.rotate(V(CX,0,CZ),V(CX,1,CZ),-a),'R','pp',INK,'PP 사출, 24인치와 같은 걸쇠 방식, 드럼 밖에서 나사 1')
HB=B+1.5   # 스파이더 허브 뒤
def arm():
    front=[(24,B-CONE+1.2),(95,B-CONE+1.2),(200,B+1.2),(R_DR-.2,B+1.2)]; back=[(R_DR-.2,Y_DE-1),(110,B+6.5),(66,HB),(24,HB)]
    full=cq.Workplane('XY',origin=(0,0,-25)).polyline(front+back).close().extrude(50).val()
    inner=[(44,B-60),(R_DR-30,B-60),(R_DR-30,B+4),(R_DR-48,B+10.5),(110,B-2.5),(66,HB-9),(44,HB-9)]   # 웹 9, 끝은 비스듬히 (모서리 응력)
    return full.cut(cq.Workplane('XY',origin=(0,0,-17)).polyline(inner).close().extrude(34).val()).intersect(cyl(R_DR-.3,(0,0,0),(0,900,0)))
SPA=[30,150,270]
arms=[arm().rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)) for a in SPA]
hub=rev([(0,B-CONE+1.2),(44,B-CONE+1.2),(44,HB),(32,HB+2),(0,HB+2)])
Y1,Y2=BF['y0'],BR['y0']
shaft=U(yc(22,B-CONE+4,HB+2),yc(24,HB+2,Y1-.2),yc(BF['d']/2,Y1-.2,Y2-9),yc(BR['d']/2,Y2-9,Y2+BR['B']+4),yc(12.47,Y2+BR['B']+4,Y2+BR['B']+12)).cut(yc(4.4,Y2+BR['B']-22,Y2+BR['B']+12))
sp=U(hub,*arms).cut(rev([(0,B-70),(R_DR,B-70),(R_DR,B+1.2),(199.6,B+1.2),(94.6,B-CONE+1.2),(0,B-CONE+1.2)])).cut(yc(22,B-CONE+4,HB+4))
for a in SPA:
    for dz in (-14,14):
        y=B+13; c=cq.Solid.makeCylinder(2.75,30,V(R_DR-26,y,dz),V(1,0,0)).rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)); sp=sp.cut(c)
        rr=math.radians(a); qx=R_DR+t
        pt=(CX+qx*math.cos(rr)-dz*math.sin(rr),y,CZ+qx*math.sin(rr)+dz*math.cos(rr))
        screw(f'scr_spider_{a}_{"a" if dz<0 else "b"}','M6x25 STS A2-70, 알루미늄 탭 물림 19 + 절연 와셔',pt,(-math.cos(rr),0,-math.sin(rr)),6,20,['drum_shell'],'spider','R',hd=13,hh=3)
add('spider',sp,'R','al',GREY,'ADC12 다이캐스트 + 전착 도장, 팔 ㄷ 단면은 뒤가 막히고 앞이 열림 -> 물 빠짐 홈 필요')
add('shaft',shaft,'R','steel','#C9CCCF','SCM440 QT, 스파이더에 넣어 주조 (널링), 실 자리 STS 부시')
PH=Y2+BR['B']+4.5
pul=U(yt(PUL_R,PUL_R-9,Y_BELT-9,Y_BELT+9),yt(32,12.5,PH,PH+13).cut(yc(14.5,PH+8,PH+14)),*[box(24,PUL_R-5,PH+1,Y_BELT+9,-12,12).rotate(V(0,0,0),V(0,1,0),-k*60).translate(V(CX,0,CZ)) for k in range(6)])
add('pulley',pul,'R','al',GREY,'ADC12, 폴리 V J형 6산')
screw('scr_pulley','M10x30 10.9 + 접시 와셔, 나사 고정제',(CX,PH+8,CZ),(0,-1,0),10,26,['pulley'],'shaft','R',hd=26,hh=6)
# ================= M 매달린 묶음
S=Y_TS; TT=R_TB+T_TB; FL=R_TB+16
tf=rev([(R_TO,Y_TF-14),(R_TO+4,Y_TF-14),(R_TO+4,Y_TF),(TT,Y_TF),(TT,S-6),(FL,S-6),(FL,S),(R_TB,S),(R_TB,Y_TF+3.2),(R_TO,Y_TF+3.2)])
SX0,SX1,SZ=CX-95,CX+95,CZ-334
YSE=B-45   # 히터통 뒤 끝
ZT=CZ-240
sump_o=box(SX0,SX1,Y_TF+2,S,SZ,ZT); sump_i=box(SX0+3,SX1-3,Y_TF+5,S+1,SZ+3,ZT+10)
tf=U(tf,sump_o.cut(yc(R_TB+1,0,900))).cut(sump_i.cut(yc(R_TB-1,0,900)))
HZ=SZ+19
tf=tf.cut(box(CX-48,CX+48,Y_TF-1,Y_TF+6,HZ-9.5,HZ+9.5))
tf=tf.cut(yc(5.0,Y_TF-3,Y_TF+8,CX+76,HZ-4))      # 물 온도 센서 구멍: 히터 마개와 따로 (인증 13절)
DX,DZ=CX-170,CZ+250   # 세제 들어오는 관 (왼쪽 위)
tf=U(tf,cyl(15,(DX,230,DZ),(DX-8,230,DZ+24)).cut(yc(R_TB+1,0,900))).cut(cyl(12.3,(DX+12,230,DZ-36),(DX-8.5,230,DZ+25.5)))
OX,OY=CX+40,150.0        # 배수구
tf=U(tf,cyl(21,(OX,OY,SZ-24),(OX,OY,SZ+1))).cut(cyl(18,(OX,OY,SZ-25),(OX,OY,SZ+5)))
HO,HE=66.0,BR['y0']+BR['B']+1.5    # 수조 뒤 허브 반지름, 끝
yo=lambda r: B+16.5+(r-HO)*(Y_TR+4-B-16.5)/(TT-HO)   # 수조 뒤벽 바깥 면
RIN=152.0    # 인서트 원판 반지름: 뒤벽 기울기 강성 (탈수 회전수와 공진하지 않게)
wall=[(R_TB,S),(FL,S),(FL,S+6),(TT,S+6),(TT,Y_TR+4),(HO,Y_SEAL[0]+10),(HO,HE),(46,HE),(46,Y_SEAL[0]-.5),(HO,Y_SEAL[0]-.5),(R_TB,Y_TR)]
tr=rev(wall)
ribs=[]
for k in range(28):      # 살 28개: 인서트 둘레 (r 152)~수조 벽 사이가 가장 무른 곳이라 여기를 두 배로
    a=360/28*(k+1)
    r=cq.Workplane('XY',origin=(0,0,-2.2)).polyline([(RIN,yo(RIN)-1.5),(R_TB+2.5,Y_TR+2),(R_TB+2.5,Y_TR+48),(170,B+92),(RIN,B+92)]).close().extrude(4.4).val()
    ribs.append(r.rotate(V(0,0,0),V(0,1,0),-a).translate(V(CX,0,CZ)))
ribs+=[yt(172,168,B+25,B+86),yt(TT,R_TB-.2,Y_TR+2,Y_TR+26),yt(238,234.5,B+35,Y_TR+44)]
sump_r=box(SX0,SX1,S,YSE,SZ,ZT).cut(yc(R_TB+1,0,900)); SR_I=box(SX0+3,SX1-3,S-1,YSE-3,SZ+3,ZT+10).cut(yc(R_TB-1,0,900))
tr=U(tr,*ribs,sump_r).cut(SR_I)
BA=[15,33,51,69,90,111,129,147,165,183,204,226,314,336,357]
for a in BA:
    x,z=pol(R_TB+9.5,a); tf=U(tf,yt(6.2,2.1,S-17,S-5,x,z)).cut(yc(2.1,S-15,S+1,x,z)); tr=tr.cut(yc(2.8,S-1,S+7,x,z))
    screw(f'scr_tub_{a}','PT5x20 (PP-GF30 보스, 물림 14)',(x,S+6,z),(0,-1,0),5,20,['tub_rear'],'tub_front','M',hd=10,hh=3)
# 히터통 둘레 이음 테 + 고무 줄 홈 (둥근 벽과 히터통을 한 줄로 이음)
fr_=lambda y0,y1:box(SX0-18,SX1+18,y0,y1,SZ-18,ZT-10).cut(yc(R_TB+1,0,900)).cut(box(SX0+3,SX1-3,0,900,SZ+3,ZT+10))
tf=U(tf,fr_(S-6,S)); tr=U(tr,fr_(S,S+6))
for k_,(sx,z) in enumerate([(SX0-11,SZ+20),(SX1+11,SZ+20),(CX-45,SZ-11),(CX+45,SZ-11)]):
    tf=U(tf,box(sx-6.5,sx+6.5,S-18,S,z-6.5,z+6.5)).cut(yc(2.1,S-15,S+1,sx,z)); tr=tr.cut(yc(2.8,S-1,S+7,sx,z))
    screw(f'scr_tub_s{k_}','PT5x20 (PP-GF30 보스, 물림 14), 뒤에서 조임',(sx,S+6,z),(0,-1,0),5,20,['tub_rear'],'tub_front','M',hd=10,hh=3)
def path(o,y0,y1): return U(yc(305.6+o,y0,y1),box(SX0-3.2-o,SX1+3.2+o,y0,y1,SZ-3.2-o,CZ-150))
tr=tr.cut(path(2.0,S-1,S+3.0).cut(path(-2.0,S-2,S+4)))
add('tub_gasket',path(1.95,S+.05,S+2.95).cut(path(-1.95,S-1,S+4)),'M','epdm',RUB,'EPDM 둥근 줄 Ø4 (눌려 3.0), 낱개로 바꿈, 접착·용접 안 함')
tf=tf.cut(sump_i.cut(yc(R_TB-1,0,900))); tr=tr.cut(SR_I)
# 베어링 하우징 (알루미늄 인서트)
Rf,Rr=BF['D']/2,BR['D']/2; HEI=HE-2
bh=rev([(0,Y1),(51,Y1),(55,Y1+4),(55,HEI),(0,HEI)]).cut(yc(Rf,Y1-1,Y1+BF['B']+.2)).cut(yc(Rr,Y2,HEI+1)).cut(yc(36,Y1,HEI))
bh=U(bh,rev([(54,yo(54)-3.5),(RIN,yo(RIN)-3.5),(RIN,yo(RIN)+1.8),(54,yo(54)+2.5)]),*[cq.Workplane('XY',origin=(0,0,-2.2)).polyline([(53,yo(54)-1),(RIN,yo(RIN)-1),(RIN,B+80),(66,B+92),(53,B+92)]).close().extrude(4.4).val().rotate(V(0,0,0),V(0,1,0),-360/14*(k+.5)).translate(V(CX,0,CZ)) for k in range(14)])
for k in range(14):
    for rr_ in (88,122): x,z=pol(rr_,360/14*k); bh=bh.cut(yc(5,B-10,HEI+5,x,z))
tr=tr.cut(bh).cut(yc(49,Y1,HEI)); tr=max(tr.Solids(),key=lambda q:q.Volume()).cut(yc(40.5,HEI-1,HE+2)).cut(yc(47.5,Y_SEAL[0]-2,Y1+.01)).cut(yc(34,Y_SEAL[0]-5,Y1)); tr=max(tr.Solids(),key=lambda q:q.Volume())   # 인서트 바깥 허브 둘레의 떨어진 수지 통은 뺌
add('bearing_housing',bh,'M','al',GREY,'ADC12 인서트 (원판 Ø304 + 살 14), 수조 사출에 넣어 성형. 원판 구멍으로 수지가 맞물리게 (구멍은 금형 설계 때)')
add('bearing_front',yt(Rf,BF['d']/2,Y1,Y1+BF['B']),'M','steel','#DADDE0','표준품 6308-2RS C3',mass=.63)
add('bearing_rear',yt(Rr,BR['d']/2,Y2,Y2+BR['B']),'M','steel','#DADDE0','표준품 6307-2RS C3',mass=.46)
add('shaft_seal',yt(47.4,24.2,*Y_SEAL),'M','epdm',RUB,'NBR 3입술 48x95x10.5 (베어링 Ø90 이 실 자리를 긁지 않고 지나가게 크게)')
def lug(a,y,r0=R_TB+1,r1=R_LUG,w=8,rh=4.1):
    x0,z0=pol(r0,a);x1,z1=pol(r1,a); l=box(0,r1-r0+8,y-w,y+w,-11,11).rotate(V(0,0,0),V(0,1,0),-a).translate(V(x0,0,z0))
    return l.cut(cyl(rh,(x1,y-w-1,z1),(x1,y+w+1,z1)))
SPT=[];SPB=[];DMT=[];DMB=[]
for a in (A_SP,180-A_SP):
    for y in Y_SP:
        l=lug(a,y); x,z=pol(R_LUG,a); SPT.append((x,y,z)); SPB.append((CX+(X_HOOK if a<90 else -X_HOOK),y,Z_HOOK))
        if y<S: tf=U(tf,l)
        else: tr=U(tr,l)
for a in A_DM:
    for y in Y_DM:
        l=lug(a,y); x,z=pol(R_LUG,a); DMT.append((x,y,z)); DMB.append((x+(-DX_DM if a<270 else DX_DM),y,52.0))
        if y<S: tf=U(tf,l).cut(sump_i.cut(yc(R_TB-1,0,900)))
        else: tr=U(tr,l).cut(SR_I)
MX,MZ=MOT; YM1=Y_BELT-20; YM0=YM1-128; YE=Y_TR-16    # 모터 몸통 앞뒤, 귀가 닿는 면
mb=[]
for dx,dz in ((-85.2,13.6),(16.4,84.8)):
    px,pz=MX+dx,MZ+dz; mb.append((px,pz)); dd=V(px-CX,0,pz-CZ); q=dd.normalized()*(R_TB+1.5)
    tr=U(tr,cyl(10,(CX+q.x,YE,CZ+q.z),(CX+q.x,Y_TR+2,CZ+q.z)),yc(10,YE,Y_TR+2,px,pz),box(-10,10,YE,Y_TR+2,0,(dd-q).Length).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(px-(CX+q.x),pz-(CZ+q.z)))).translate(V(CX+q.x,0,CZ+q.z)))
tr=tr.cut(yt(R_TB-.03,215,S-1,Y_TR-14))   # 안쪽으로 나온 귀만 지움. 원통으로 자르면 허브 앞 벽까지 잘림 (있었던 잘못)
for px,pz in mb: tr=tr.cut(yc(4.0,YE-1,YE+19,px,pz))
for i,(px,pz) in enumerate(mb): add(f'insert_motor_{i+1}',yt(3.98,3.3,YE+.02,YE+18,px,pz),'M','steel','#B08D3C','강 통 Ø8x18 (수지가 눌려 풀리지 않게)')
# 운송 볼트 자리 3
TBX=[pol(238,40),pol(238,140),pol(238,218)]; TBX.append(pol(238,-35)) if False else None
for x,z in TBX: tr=U(tr,yc(12,Y_TR-.5,Y_TR+42,x,z)).cut(yc(5.0,Y_TR+10,Y_TR+60,x,z)).cut(yc(11,Y_TR+42,Y_TR+60,x,z))
add('tub_front',tf,'M','ppgf',TUBC,'PP-GF30 사출 (수축 여유 0.4 %)'); add('tub_rear',tr,'M','ppgf',TUBC,'PP-GF30 사출 + 알루미늄 베어링통 인서트')
def ringsec(a0,a1,r0,r1,y0,y1):
    n=28; pts=[pol(r1,a0+(a1-a0)*i/n) for i in range(n+1)]+[pol(r0,a1-(a1-a0)*i/n) for i in range(n+1)]
    return prism_xz(pts,y0,y1)
CWR=(R_TO+20,R_TB-3); CWY=(Y_TF-42,Y_TF-.5); CB=Y_TF-26
for nm,a0,a1 in (('L',99,261),('R',-81,81)):
    c=ringsec(a0,a1,*CWR,*CWY)
    c=c.cut(box(CX-60,CX+60,0,90,SZ-10,HZ+45)).cut(box(30,162,0,60,CZ-66,CZ+56))
    for a in ((118,157,205,242) if nm=='L' else (-62,0,62)):
        x,z=pol(255,a); c=c.cut(yc(4.2,0,Y_TF,x,z)).cut(yc(9.3,CB-.3,Y_TF,x,z))
        P.setdefault('_',0); 
        P['tub_front']['s']=U(P['tub_front']['s'],yc(8.5,CB,Y_TF+1,x,z)).cut(yc(2.6,CB-1,Y_TF-1.5,x,z))
        screw(f'scr_cwf_{nm}{a}','PT6x37 + 와셔 (물림 21)',(x,CWY[0],z),(0,1,0),6,37,[f'cw_front_{nm}'],'tub_front','M',hd=17,hh=4)
    add(f'cw_front_{nm}',c,'M','conc',CONC,'콘크리트 2.4, 앞 추')
P.pop('_',None)
CW=(CX-113,CX+113,CWT_Y0,CWT_Y1); ZCT=CZ+CWT_H
ct=box(*CW,CZ+220,ZCT).cut(yc(FL+5,0,900))
add('cw_top',ct,'M','conc',CONC,'콘크리트 2.4, 위 추')
G=R_TO
add('door_gasket',rev([(G-4,10),(G+20,10),(G+20,13),(G+1,13),(G+1,28),(G+12,34),(G+12,50),(G+6,58),(G+6,Y_TF-10),(G+4.1,Y_TF-10),(G+4.1,Y_TF-14.1),(G-2,Y_TF-14.1),(G-2,54),(G+9,47),(G+9,37),(G-2,31),(G-4,28)]),'B','epdm','#6E7378','EPDM 60±5, 접힘 얕게, 아래 물 빠짐 구멍 3 (냄새: 고객 불만 큰 항목)')
add('ntc_water',U(yc(3,Y_TF,118,CX+76,HZ-4),yc(5,Y_TF+2,Y_TF+5,CX+76,HZ-4),yc(8,Y_TF-1,Y_TF+2,CX+76,HZ-4),yc(7,Y_TF+5,Y_TF+7,CX+76,HZ-4),yc(6,Y_TF-12,Y_TF-1,CX+76,HZ-4)),'M','sts','#9AA0A6','물 온도 센서 NTC (스테인리스 통 Ø6, 고무 마개로 수조 앞벽에 끼움): 히터에서 떨어뜨린 안전 저전압 센서, 전선은 아래로 늘어뜨림',mass=.02)
add('heater',U(cyl(4,(CX-38,Y_TF+2,HZ),(CX-38,B-62,HZ)),cyl(4,(CX+38,Y_TF+2,HZ),(CX+38,B-62,HZ)),box(CX-42,CX+42,B-66,B-58,HZ-4,HZ+4),box(CX-47.5,CX+47.5,Y_TF-3.5,Y_TF+3,HZ-9,HZ+9)),'M','sts','#9AA0A6','시즈 히터: 120 V 1,100 W / 220~240 V 2,000 W, 온도 퓨즈 2 (물 온도 센서는 따로)',mass=.5)
mot=U(yc(60,YM0,YM1,MX,MZ),yc(8,YM1,Y_BELT-16,MX,MZ)); ears=[]
for px,pz in mb:
    dd=V(px-MX,0,pz-MZ); ears.append(box(-11,11,YE-13,YE-.3,40,dd.Length+10).rotate(V(0,0,0),V(0,1,0),math.degrees(math.atan2(dd.x,dd.z))).translate(V(MX,0,MZ)))
mot=U(mot,*ears)
for px,pz in mb: mot=mot.cut(yc(3.4,YE-20,YE+2,px,pz)); add(f'nut_motor_{mb.index((px,pz))+1}',yt(6.0,2.5,YE-19,YE-13.05,px,pz),'M','steel','#AEB4BA','M6 용접 너트 (모터 귀 앞)'); screw(f'scr_motor_{int(px)}','M6x40 플랜지 볼트, 뒤에서 조임',(px,YE+18,pz),(0,-1,0),6,40,['tub_rear',f'insert_motor_{mb.index((px,pz))+1}'],f'nut_motor_{mb.index((px,pz))+1}','M',hd=13,hh=4)
add('motor',mot,'M','steel','#5E646B','BLDC 안쪽 회전자, 24인치와 같은 강판 모양 (Ø120) 에 적층 50 -> 80 mm, 연속 토크 5.5 N.m (10 kPa) , 최대 15,000 rpm',mass=5.8)
add('motor_pulley',yc(MP_R,Y_BELT-16,Y_BELT+10,MX,MZ),'M','steel',GREY,'소결강, 모터 축에 압입')
d=math.hypot(MX-CX,MZ-CZ); ux,uz=(MX-CX)/d,(MZ-CZ)/d
def beltloop(o):
    r1,r2=PUL_R+o,MP_R+o; th=math.acos((r1-r2)/d); pts=[]; base=math.atan2(uz,ux)
    for i in range(61): a=base+th+(2*math.pi-2*th)*i/60; pts.append((CX+r1*math.cos(a),CZ+r1*math.sin(a)))
    for i in range(21): a=base-th+2*th*i/20; pts.append((MX+r2*math.cos(a),MZ+r2*math.sin(a)))
    return pts
add('belt',prism_xz(beltloop(4.0),Y_BELT-7,Y_BELT+7).cut(prism_xz(beltloop(.25),Y_BELT-8,Y_BELT+8)),'M','epdm',RUB,'탄성 폴리 V 6PJE (늘여 끼움, 장력 부품 없음)')
BELT_L=sum(math.dist(a,b) for a,b in zip(beltloop(0),beltloop(0)[1:]+beltloop(0)[:1]))
# ================= F 고정: 외장
tk=0.8; DI=D-1.5; ZP=H-4
sl=U(box(0,tk,1.5,DI,19.1,ZP),box(0,14,1.5,DI-.9,19.1,19.9),box(0,14,1.5,1.5+tk,22,H-82),box(0,14,DI-.8,DI,22,ZP),box(0,14,1.5,DI,ZP-.8,ZP))
for y in (160,300,440,580,700): sl=U(sl,box(.8,1.6,y-1,y+1,80,900))
srr=sl.mirror('YZ',V(CX,0,0))
add('side_panel_L',sl,'F','steel',WHITE,'PCM 0.8, 눌림 5줄'); add('side_panel_R',srr,'F','steel',WHITE,'PCM 0.8, 눌림 5줄')
base=box(1,W-1,3,D-3,20,46).cut(box(2.4,W-2.4,4.4,D-4.4,21.4,47))
FX,FY=(45.0,W-45),(45.0,D-45)
for fx in FX:
    for fy in FY: base=base.cut(cyl(5.2,(fx,fy,10),(fx,fy,30)))
for (x0,y,z0) in DMB: base=U(base,box(x0-15,x0+15,y-19,y-16.5,21,64),box(x0-15,x0+15,y+16.5,y+19,21,64)).cut(cyl(4.1,(x0,y-20,z0),(x0,y+20,z0)))
base=U(base,box(15.6,63,4,16.4,21,38)).cut(box(17,61.6,2.9,15.3,19,47))   # 넘침 관 구멍: 둘레 턱 높이 17 이라 샌 물은 받이에 남음
add('base_pan',base,'F','steel',GREY,'SPHC 1.4 바닥판 + 댐퍼 받침 (용접), 물 샘 감지 자리')
for i,(fx,fy) in enumerate([(a,b) for b in FY for a in FX]): add(f'foot_{i+1}',U(cyl(22,(fx,fy,0),(fx,fy,10)),cyl(5,(fx,fy,10),(fx,fy,38)),cyl(9,(fx,fy,21.5),(fx,fy,27)),cyl(9,(fx,fy,13),(fx,fy,19.8))),'F','steel',RUB,'M10 조절 발 + 고무, 잠금 너트')
rp=box(1,W-1,DI+.1,DI+.9,24,ZP-1)
add('rear_panel',rp,'F','steel',GREY,'SGCC 0.8, 풀리 점검 겸용 (옆 10 + 아래 3 나사)')
add('rail_front',U(box(15,W-15,16,44,ZP-7.2,ZP-6),box(160,W-15,20,21.2,ZP-50,ZP-6)),'F','steel',GREY,'SGCC 1.2 ㄱ')
add('rail_rear',U(box(15,W-15,D-25,D-23.8,ZP-64,ZP-6),box(15,W-15,D-52,D-23.8,ZP-7.2,ZP-6)),'F','steel',GREY,'SGCC 1.2 ㄱ')
for s in 'LR':
    sg=-1 if s=='L' else 1; x0=CX+sg*(W/2-1.9); xh=CX+sg*X_HOOK; y0,y1=(270 if s=='L' else 45),D-26
    f=lambda a,b,*r: box(min(a,b),max(a,b),*r)
    bar=U(f(x0,x0-sg*2,y0,y1,Z_HOOK-11,ZP-8),f(x0,x0-sg*33,y0,y1,Z_HOOK-11,Z_HOOK-9),*[box(xh-9,xh+9,y-4,y+4,Z_HOOK-9,Z_HOOK+8) for y in Y_SP])
    for y in Y_SP: bar=bar.cut(cyl(3,(xh-20,y,Z_HOOK),(xh+20,y,Z_HOOK))).cut(box(xh-14*1,xh+14,y-15,y-4.0,Z_HOOK-12,Z_HOOK-8) if False else cyl(1,(xh,y,0),(xh,y,1)))
    add(f'spring_rail_{s}',bar,'F','steel',GREY,'SGCC 2.0 옆대 (앞뒤 가로대에 용접 + 옆판 나사), 스프링 걸이 2')
for i,(a_,b_) in enumerate(zip(SPB,SPT)):
    u=(V(*b_)-V(*a_)).normalized(); add(f'spring_{i+1}',cyl(14,(V(*a_)+u*16).toTuple(),(V(*b_)-u*15).toTuple()),'S','steel','#7E848A','SWP-B Ø3.6, 평균 지름 24, 인장 스프링 7.5 N/mm (CAD 는 바깥 부피)',mass=.33)
for i,(a_,b_) in enumerate(zip(DMB,DMT)):
    a_,b_=V(*a_),V(*b_); u=(b_-a_).normalized(); Lg=(b_-a_).Length
    s=U(cyl(13,(a_+u*9).toTuple(),(a_+u*(Lg*.6)).toTuple()),cyl(7,(a_+u*(Lg*.55)).toTuple(),(b_-u*15).toTuple()),cyl(11,(a_.x,a_.y-15,a_.z),(a_.x,a_.y+15,a_.z)))
    add(f'damper_{i+1}',s,'S','abs',RUB,f'빈 행정 마찰 댐퍼 {F_DMP:.0f} N, ±3 mm 안은 15 N, 아래로 40 mm 에서 멈춤 고무, 핀 Ø8, 24인치와 같은 몸통',mass=.28)
D27=lambda n: cq.importers.importStep(f'{H0}/d27/{n}.step').val()
RH=G+25
fp=U(box(.5,W-.5,0,tk,122,915).cut(yc(RH,-5,5)),yt(RH,RH-.8,0,9))
_r=box(536,626,-1,6.5,340,720); _d=D27('front_panel_dryer').intersect(_r).cut(yc(RH-.8,-5,20))      # 경첩이 앉는 오목 바닥 (깊이 5): 건조기 앞판과 같은 꼴
fp=U(fp.cut(_r),_d,yt(RH,RH-.8,0,9).intersect(box(300,546,-1,10,200,860)),yt(RH,RH-.8,5,9).intersect(box(544.9,626,-1,10,200,860)))
add('front_panel',fp,'F','steel',WHITE,'PCM 0.8, 문 구멍 턱 말음, 경첩 자리 오목 바닥 깊이 5 (건조기와 같은 꼴)')
ks=U(box(3,683,16.5,17.3,21.5,160),box(80,606,17.3,28,21.5,22.3)).cut(yc(21.5,10,20,586,83)).cut(yc(6,10,20,542,51))
add('kick_shield',ks,'F','steel',GREY,'안쪽 막이 판 SGCC 0.8: 아래 덮개를 떼도 마개와 작은 호스만 보임. 윗변 z160 은 앞판 아래 끝보다 38 위')
add('heater_cover',box(292,394,62,78.4,202,228).cut(box(293.8,392.2,63.8,79,203.8,226.2)).cut(box(335,351,66,74,200,205)),'M','abs',GREY,'난연 V-0 히터 단자 덮개, 전선은 아래로 나가 물 떨어짐 고리')
# 27인치 건조기와 같은 부품 (d27/: dryer27/cad/parts 에서 그대로 가져옴)
kf=U(box(.3,685.7,-3,-.1,34,252),box(6,680,-.1,1.3,34,121.4),box(6,7.5,-.1,0,121,245)).cut(box(20,666,-1.0,2,36,119.5)) if False else U(box(.3,685.7,-3,-.1,34,252),*[box(a,c,-.1,1.3,34,121.4) for a,c in ((6,8),(678,680))],box(6,680,-.1,1.3,119.4,121.4))
HKX=(40,235,451,646)   # 위 혀 넷: 앞판 홈에 걸림. 아래를 앞으로 당겨 내리며 뺌 (문 고리에 안 걸림)
kf=U(kf,*[box(x-12,x+12,-.2,2.6,233,235.2) for x in HKX],*[box(x-12,x+12,1.1,2.6,233,242) for x in HKX])
for x in HKX: P['front_panel']['s']=P['front_panel']['s'].cut(box(x-12.6,x+12.6,-.1,.99,232,239))
LTX=(78,608)
for i,x in enumerate(LTX):
    kf=kf.cut(yc(6.15,-4,2,x,52)); kf=U(kf,yt(8.5,6.15,-.2,1.3,x,52))
    lt=U(yc(6,-2.9,1.3,x,52),yc(3,1.2,4.8,x,52),box(x-4,x+4,4.8,6.6,39,56)).cut(box(x-5,x+5,-3.5,-1.3,51.1,52.9)); add(f'kick_latch_{i+1}',lt,'F','abs',WHITE,'동전 걸쇠: 반의 반 바퀴 돌리면 날개가 바닥판 앞 턱 뒤로 걸림')
add('kick_flap',kf,'F','abs',WHITE,'아래 덮개: 건조기 kick_flap 과 겉이 같음 (윗줄 z252). 앞판 앞에 겹침. 열면 거름망, 걸쇠는 동전 꼴 (인증)')
add('front_strip',U(box(.5,W-.5,0,.8,19,33.6),box(14.5,W-14.5,.8,3,32.8,33.6)),'F','steel',WHITE,'PCM 0.8 아래 흰 띠: 건조기 앞판 아래와 같은 높이 (z19~33.6), 바닥판 앞 턱에 클린치')
add('hose_emergency',cyl(5,(542,4,51),(542,62,51)),'F','epdm',RUB,'남은 물 빼는 작은 호스 + 마개')
tp=U(box(0,W,0,D-.6,H-1.2,H),box(0,1.2,0,D-.6,H-3.6,H),box(W-1.2,W,0,D-.6,H-3.6,H),*[box(CX-240,CX+240,y-10,y+10,H-4,H-1.2) for y in (200,400,600)])
add('top_panel',tp,'F','steel',WHITE,'PCM 1.2 + 안쪽 보강 3줄, 쌓기 받침 자리 x45/641 y45/750')
for i,(y0,y1) in enumerate(((17,75),(720,778))):
    for s_ in 'LR':
        g_=U(box(1.2,77,y0,y1,ZP+.1,ZP+2.1),box(75,77,y0,45.5 if s_+str(i)=='L0' else y1,H-9.95,ZP+2.1))
        add(f'stack_bracket_{s_}{i+1}',g_ if s_=='L' else g_.mirror('YZ',V(CX,0,0)),'F','steel',GREY,'SGCC 2.0 모서리 받침: 쌓은 건조기 발 힘을 옆판 윗 턱과 가로대로')
def holed(n,*c): 
    for q in c: P[n]['s']=P[n]['s'].cut(q)
Z0,Z1=917.1,H-1.0   # 건조기 (27인치) 띠와 같은 높이·이음
add('band_control',D27('band_control_homelip'),'F','pc',GLASS,'건조기와 같은 부품: 검은 띠'); add('knob_seat',D27('knob_seat'),'F','abs',INK,'건조기와 같은 부품'); add('knob',D27('knob'),'F','abs',METAL,'건조기와 같은 부품: 다이얼')
for n_ in ('button_power','button_start','button_opt_1','button_opt_2','button_opt_3'): add(n_,D27(n_),'F','pc','#3A3F45' if n_!='button_start' else METAL,'건조기와 같은 부품')
holed('side_panel_R',box(W-2,W+1,0,4.8,916,990)); holed('top_panel',box(W-2,W+1,-1,4.8,980,989.2))
add('ui_pcb',box(279,621,4.5,6.1,926,972),'F','pcb','#1B5E3A','조작 기판 (건조기와 같은 자리)')
add('ui_carrier',D27('ui_carrier_fr'),'F','pc',INK,'건조기와 같은 부품: 조작부 받침 PC V-0')
add('drawer_front',D27('band_drawer'),'W','pc',GLASS,'건조기와 같은 부품: 서랍 앞 띠 (손 넣는 자리는 오른쪽 띠 뒷면 파냄)')
Z24=140.0   # 세제 서랍·통은 24인치 세탁기 것 그대로 (금형 함께 쓰기), 높이만 +140
z_=lambda a,c,d,e,f,g: box(a,c,d,e,f+Z24,g+Z24)
# 세제 서랍·세제함·윗판·넘침 받이: 24인치 세탁기 (washer/, 3차) 의 STEP 그대로, z 만 +140. 앞 턱 z923, 서랍 앞 바닥은 9 올라가 있어 뒤가 막히면 물이 턱을 넘음
D24=lambda n: cq.importers.importStep(f'{H0}/d24/{n}.step').val().translate(V(0,0,Z24))
add('drawer',D24('drawer'),'W','pp','#4A5057','24인치와 같은 부품: 세제·유연제·예비 세제 서랍, 손 넣는 칸 깊이 29')
add('dispenser_box',D24('dispenser_box'),'F','pp','#DDE3E8','24인치와 같은 부품: 세제함 통'); add('dispenser_lid',D24('dispenser_lid'),'F','pp','#DDE3E8','24인치와 같은 부품: 물 노즐 윗판')
add('overflow_trough',D24('overflow_trough'),'F','pp','#DDE3E8','24인치와 같은 부품: 넘침 받이')
add('hose_overflow',box(17.6,61,4.4,14.9,16,851.9).cut(box(19.1,59.5,5.9,13.4,10,860)),'F','pp','#DDE3E8','넘침 납작 관 안 40.4 x 7.5 (24인치와 같은 단면, 길이만 다름), 바닥판 구멍을 지나 제품 앞 바닥으로')
add('inlet_valves',U(box(60,150,690,740,925,960),*[cyl(13,(x,740,942),(x,808,942)) for x in (77,131)]),'F','pp','#E2C044','온수·냉수 밸브, 하나에 공칭 7.5 L/분 이하, 번갈아 엶 (북미 3/4 GHT, 그 밖 G3/4), 역류 방지')
holed('rear_panel',box(55,155,D-10,D+5,920,965)); holed('rail_rear',box(55,155,D-60,D-20,919,966))
add('hose_inlet',sweep([(95,689.5,945),(93,580,949),(91,470,957),(90,360,970),(90,246.5,981.3)],6,4),'F','epdm',RUB,'급수 안쪽 호스')
add('hose_disp',U(sweep([(92,222.5,873),(92.3,222.5,862),(104,224,846),(135,231,825),(DX-13.5,230,DZ+40),(DX-9,230,DZ+26.9)],14,11.8),cyl(17.5,(92,222.5,872.5),(92,222.5,894)).cut(cyl(15.85,(92,222.5,876),(92,222.5,900))).cut(cyl(11.8,(92,222.5,870),(92,222.5,880)))),'B','epdm',RUB,'세제함 -> 수조 주름 호스: 위 안지름 31.7, 아래 23.6')
add('pcb_box',box(516,646,590,742,893,936).cut(box(518,644,592,740,895,938)),'F','abs',GREY,'난연 ABS V-0 (접점 받침 GWFI 850/GWIT 775), 뚜껑'); add('pcb_main',box(522,640,598,734,899,928),'F','pcb','#1B5E3A','주 기판: 인버터 + PFC (100~127 / 220~240 V), 방열판, 24인치와 같은 기판 (모터 전류 부품만 한 단계 위)',mass=.75)
add('pump',U(cyl(8,(646,120,83),(658,120,83)),box(532,646,36,150,58,108),cyl(20,(586,3.2,83),(586,36,83)),cyl(13,(532,110,90),(513,110,90))).cut(box(516,656,30,160,40,57)),'F','pp','#3B5B8C','배수 펌프 BLDC 40 W + 앞에서 꺼내는 거름망 (마개를 누르고 한 바퀴 반 이상 돌려야 열림, 24인치와 같은 마개; 단자는 거름망 자리에서 손가락이 안 닿는 뒤쪽)',mass=.85)
add('hose_sump',sweep([(OX,OY,SZ-25),(OX+2,OY-1,SZ-45),(OX+28,138,SZ-72),(OX+62,120,98),(488,110.5,90.5),(509.5,110,90)],14.5,12.2),'B','epdm',RUB,'배수 주름 호스')
add('hose_drain',sweep([(658.3,120,83),(663,120,83),(669,128,83),(670,190,84),(669,450,86),(668,700,92),(667,757,140),(667,759,400),(667,759,780),(655,775,880),(650,808,900)],9,7),'F','epdm',RUB,'배수 호스 (안쪽 높이 900 까지 올림: 사이펀 막이, 북미 세움 배수관 높이 확인)')
holed('rear_panel',cyl(14,(650,780,900),(650,800,900)),cyl(14,(652,780,893),(652,800,893))); holed('rail_rear',cyl(1,(0,0,0),(0,1,0)))
LX=CX-255+1
add('door_lock',box(LX-26,LX+11,2,38,CZ-30,CZ+30).cut(box(LX-4,LX+9.5,0,12,CZ-10,CZ+10)),'F','abs',INK,'문 잠금 (자석 2중 코일, 회전 중 못 엶), 24인치와 같은 부품')
add('pcb_lid',box(513.5,648.5,587.5,744.5,930,938).cut(box(515.8,646.2,589.8,742.2,929,936.2)),'F','abs',GREY,'기판 상자 뚜껑 V-0, 겹치는 턱 6 (윗면에 물을 부어도 안 들어가게)'); add('door_lock_roof',box(LX-26.5,LX+10,2,40,CZ+31,CZ+33),'F','abs',INK,'문 잠금 지붕 (세제함에서 넘친 물)')
add('pressure_sensor',box(190,220,700,720,940,960),'F','abs',INK,'수위·거품 압력 센서')
for i,(x,z) in enumerate(TBX):
    add(f'transport_bolt_{i+1}',U(cyl(4.7,(x,Y_TR+13,z),(x,D+8,z)),cyl(11,(x,D+.6,z),(x,D+9,z)),cyl(9,(x,Y_TR+42.3,z),(x,DI-.5,z))),'T','steel','#C8452F','운송 볼트 M10 (쓰기 전 뺌)'); holed('rear_panel',yc(10.5,D-10,D+5,x,z))
# ================= D 문
RD=255.0
for n_,mt_,cl_,pr_ in (('door_ring','abs',METAL,'금속풍 도장 고리'),('door_trim','abs',METAL,'금속풍 고리 Ø539.5'),('door_lens','glass',GLASS,'강화유리 3.2, Ø507'),('hinge_door','steel',GREY,'경첩 문 쪽 강판 3.0'),('hinge_barrel_1','pa',WHITE,'경첩 통 (흰색)'),('hinge_barrel_2','pa',WHITE,'경첩 통 (흰색)'),('hinge_bush_1','steel',GREY,'기름 밴 청동 부시 Ø10/12'),('hinge_bush_2','steel',GREY,'소결 부시'),('pin_plug_1','pa',WHITE,'핀 마개'),('pin_plug_2','pa',WHITE,'핀 마개'),('plug_lock_screw_top','steel',STEEL,'핀 눌림 나사 M4'),('plug_lock_screw_bot','steel',STEEL,'핀 눌림 나사 M4'),('hinge_contact_x2','sts',STEEL,'핀 둘레 접점 고리 둘: 접지 길, 고정 경첩과 한 묶음'),('hinge_pin','sts',STEEL,'경첩 핀 Ø10 h7 STS304 냉간 인발')): add(n_,D27(n_),'D',mt_,cl_,'건조기와 같은 부품: '+pr_)
add('door_frame',D27('door_frame'),'D','steel','#1A1C1E','건조기와 같은 부품: 문 속 강판 테 1.6, 경첩판에 점용접 14')
add('hinge_glass_pad',D27('hinge_glass_pad'),'D','epdm','#141414','건조기와 같은 부품: 경첩판 앞 검은 고무 띠 1.0, 유리가 강판에 안 닿게')
add('ring_sleeve_x4',D27('ring_sleeve_x4'),'D','steel',GREY,'건조기와 같은 부품: 고리 기둥 속 강 통 4')
for i,(x,z) in enumerate(((508.7,358.4),(525.7,376.7),(525.7,683.3),(508.7,701.6))): screw(f'scr_hdoor_{i+1}','M5x8 T25 검은 머리, 3.5 N.m + 고정제 (건조기와 같음)',(x,-20,z),(0,-1,0),5,8,['ring_sleeve_x4'],'hinge_door','D',hd=9,hh=3)
for a_ in (26,45,75,105,135,165,-26,-45,-75,-105,-135,-165):
    x,z=pol(259,a_); screw(f'scr_trim_{a_}','ST2.9x9.5 T8 (건조기와 같음)',(x,-21.6,z),(0,-1,0),2.9,9.5,['door_ring'],'door_trim','D',hd=5.5,hh=1.8)
HF=D27('hinge_fixed'); add('finger_guard',D27('finger_guard'),'F','abs',WHITE,'건조기와 같은 부품: 손끼임 막이, 경첩 구멍을 가림'); add('hinge_fixed',HF,'F','steel',GREY,'건조기와 같은 부품: 고리 뒤에 숨은 경첩 팔')
for i,(x,z,y_) in enumerate(((600.5,485,0),(600.5,575,0),(590.5,442,-3.2),(590.5,618,-3.2))): screw(f'scr_hfix_{i+1}','M5x14 T25, 4.5 N.m (건조기와 같음)'+('' if y_==0 else ', 손끼임 막이를 함께 조임'),(x,y_,z),(0,1,0),5,14,['hinge_fixed','front_panel']+([] if y_==0 else ['finger_guard']),'hinge_tap','F',hd=9,hh=3)
add('guard_sleeve_x2',D27('guard_sleeve_x2'),'F','steel',GREY,'건조기와 같은 부품: 막이 안 강 통 8/5.3 x 3.1, 바깥 M5 둘의 머리가 쇠에 앉음')
screw('scr_tap_box','M3x8 T10, 0.8 ±0.1 N.m (건조기와 같음): 보강 상자를 앞판에 따로 잡음',(581.5,5,575),(0,1,0),3,8,['front_panel'],'hinge_tap','F',hd=5.5,hh=2)
BY=.75; add('door_bowl',rev([(0,66+BY),(155,66+BY),(183,53+BY),(196,10+BY),(201,-3.5+BY),(229.5,-3.5+BY),(229.5,-7.9+BY),(196,-7.9+BY),(191,8+BY),(179,49+BY),(153,61+BY),(0,61+BY)]),'D','glass','#AFC6D2','강화 유리 그릇 5 mm, 날개 4.4 (모서리 불다듬 R1), 고무 띠를 씌워 고리 뒤에 얹음')
add('glass_seal',rev([(223,-7.9+BY-.2),(225.2,-7.9+BY-.2),(225.6,-7.95),(227,-7.95),(227.6,-7.9+BY-.2),(229.6,-7.9+BY-.2),(229.6,-7.95),(230.5,-7.95),(230.5,-1.95),(229.6,-1.95),(229.6,-3.5+BY+.2),(227.6,-3.5+BY+.2),(227,-1.95),(225.6,-1.95),(225.2,-3.5+BY+.2),(223,-3.5+BY+.2),(223,-3.5+BY),(229.55,-3.5+BY),(229.55,-7.9+BY),(223,-7.9+BY)]),'D','epdm',RUB,'유리 둘레 ㄷ 꼴 EPDM 50~60도: 앞뒤 한 줄씩 비스듬한 입술 (반지름 약 226, 두께 0.6, 편 높이 1.6, 그림은 0.8 자리에 누운 모양). 합 400~850 N, 나사 하나 50~110 N (생산기술)')
AB=(60,-60,105,-105,150,-150); AH=(14,-14)
AP=((567.2,CZ+72),(567.2,CZ-72)); DA=math.degrees(math.asin(72/235.5))-14      # 경첩 쪽 통·나사 둘: 손가락 때문에 자른 ±68 의 밖 (생산기술 r12 판정)
_o=D27('door_inner_press2'); di=_o.cut(ringsec(11,23,190,250,-12,3),ringsec(-23,-11,190,250,-12,3))
def _put(a,b_,t,s):      # press2 의 각도 a~b_ 조각을 t 만큼 더 돌려 옮김 (창과 구멍 자리를 14도에서 17.8도로)
    return _o.intersect(ringsec(*sorted((s*a,s*b_)),190,250,-12,3)).rotate(V(CX,0,CZ),V(CX,1,CZ),-s*t)
for s_ in(1,-1): di=U(di,_put(12,16,DA,s_),_put(2,3+DA,9,s_),_put(2,9-DA,14+DA,s_))
di=di.clean()
# 손가락 (인증 14절): 막이가 있는 높이 ±68 에서 문의 쇠를 x573.0 (누름 테는 572.8: 문이 1.1 틀어져도 11.0 이상) 안으로, 가운데 ±34 는 세운 벽과 바깥 턱을 없앰
di=di.cut(box(572.8,640,-9,1,CZ-68,CZ+68)).cut(box(565,640,-9,-1.95,CZ-34,CZ+34))
di=di.cut(ringsec(16,22,240.1,250,-9,1),ringsec(-22,-16,240.1,250,-9,1))      # 높이 75~85 의 바깥 턱을 0.3 들임 (막이 모서리와 틀어진 자리 11.0 이상)
di=max(di.Solids(),key=lambda q:q.Volume())
add('door_inner',di,'D','steel',INK,'유리 누름 테: 아연 도금 강판 1.5 (340 급) + 검은 전착, 생산기술이 고친 꼴 (나사 자리마다 벽에 폭 9.4 창, 안쪽 굽힘 R1.5). 버 0.05 이하, 모서리 R0.2')
P['glass_seal']['s']=P['glass_seal']['s'].cut(di)
add('bowl_sleeve_x6',D27('bowl_sleeve_x6'),'D','steel',GREY,'건조기와 같은 부품: 강 통 여섯 6.5/4.5 x 15.45, 유리 나사의 조임을 쇠끼리 받음')
gr=ringsec(-24,24,214,239,-9.6,-8.0).cut(box(573.0,640,-12,-5,CZ-68,CZ+68))
for x,z in AP: gr=U(gr,yc(3.25,-25.0,-9.5,x,z))
add('glass_rest',gr.cut(*[yc(2.25,-26,-7,x,z) for x,z in AP]),'D','steel',GREY,'유리 받침: 고리가 잘린 경첩 쪽에서 유리 날개를 강판 (1.6) 과 통 둘 (6.5/4.5) 로 경첩판에 바로 받침')
# 경첩판 탭 둘 (Ø3.3) 과 문 고리 구멍 둘 (Ø7.5) 은 건조기 05:0x UTC 판에 들어 있음
for a,(x,z) in zip(AH,AP):
    screw(f'scr_bowlh_{a}','M4x22 T20 나일론 패치 + 와셔 1.0, 1.5 ±0.15 N.m: 경첩판 3.0 에 탭',(x,-6.45,z),(0,-1,0),4,21,['door_inner'],'hinge_door','D',hd=7.6,hh=3.4)
for a_ in AB:
    x,z=pol(235.5,a_); screw(f'scr_bowl_{a_}','M4x22 T20 나일론 패치 + 와셔 1.0, 1.5 ±0.15 N.m (건조기 사발과 같은 나사), 강판 테 버링 탭',(x,-6.45,z),(0,-1,0),4,21,['door_inner'],'door_frame','D',hd=7.6,hh=3.4)

add('hinge_tap',D27('hinge_tap_1').cut(yc(RH+1.5,-5,40)).cut(box(671,700,-5,40,400,700)),'F','steel',GREY,'건조기 hinge_tap_1 에서 문 구멍 쪽만 깎음')
P['hinge_tap']['s']=max(P['hinge_tap']['s'].Solids(),key=lambda q:q.Volume())
# 문 접지선 자리 (인증 288-3): 누름 테의 용접 단자 -> 앞판 오목 바닥 아래쪽 M4
_x,_z=pol(237,-28); _t=cq.Solid.makeBox(5.6,.8,10,V(-2.8,-6.45,-5)).fuse(cq.Solid.makeBox(6.3,.8,8,V(-3.15,-4.9,5)),cq.Solid.makeBox(5.6,2.35,.8,V(-2.8,-6.45,4.2))).clean()
_t=_t.rotate(V(0,0,0),V(0,1,0),28).translate(V(_x,0,_z)); add('earth_tab',_t,'D','steel',STEEL,'문 접지 단자 6.3 (누름 테에 점용접 둘): 물결 와셔와 따로 가는 둘째 접지 길')
add('earth_nut',yc(4.5,5.85,10,572,408).cut(yc(1.7,5,11,572,408)),'F','steel',STEEL,'문 접지선 본체 쪽 M4 용접 너트 (앞판 오목 바닥 뒤)'); screw('scr_earth_door','M4x8 이붙이 와셔, 접지 표시, 1.5 N.m',(572,5,408),(0,1,0),4,8,['front_panel'],'earth_nut','F',hd=8,hh=2.5)
hk=U(box(91.5,105.2,-16.2,-13.2,517.6,542.4),box(91.5,94.5,-16.2,-4,517.6,542.4),box(91.5,94.5,-16.2,10.5,525.2,534.8)).cut(box(91,95,3.5,6.5,527.5,532.5))
for z in (521,539): hk=hk.cut(yc(2.2,-17,-12,101.5,z))
add('door_hook',hk,'D','steel',STEEL,'잠금 걸쇠 강판 3.0 꺾음: 강판 테에 나사 둘 (건조기 걸쇠 자리), 창에 잠금 핀')
for z in (521,539): screw(f'scr_hook_{z}','M4x14 T15 나일론 패치 (건조기 걸쇠와 같은 나사, 유리 나사와 홈을 다르게), 0.6 ±0.1 N.m, 강판 테 M4 탭',(101.5,-13.2,z),(0,-1,0),4,14,['door_hook'],'door_frame','D',hd=7.4,hh=2.4)
holed('front_panel',box(LX-4,LX+9.5,-2,3,CZ-10,CZ+10))
for s,x,ax in (('L',0,1),('R',W,-1)):
    for nn,dx,ys,z in (('base',2.45,(80,280,520,720),34),('rail',3.95,(290,500,700),Z_HOOK+18)):
        for y in ys: add(f'nut_{nn}_{s}{y}',cyl(4,(x+ax*dx,y,z),(x+ax*(dx+4),y,z)).cut(cyl(1.7,(x+ax*(dx-1),y,z),(x+ax*(dx+5),y,z))),'F','steel','#AEB4BA','M4 클린치 너트')
    for y in (80,280,520,720): screw(f'scr_base_{s}{y}','M4x8 T20 + 바닥판 클린치 너트',(x,y,34),(ax,0,0),4,8,[f'side_panel_{s}','base_pan'],f'nut_base_{s}{y}','F',hd=8,hh=1.5)
    for y in (290,500,700): screw(f'scr_rail_{s}{y}','M4x8 T20 + 옆대 클린치 너트',(x,y,Z_HOOK+18),(ax,0,0),4,8,[f'side_panel_{s}',f'spring_rail_{s}'],f'nut_rail_{s}{y}','F',hd=8,hh=1.5)
for x in (7,W-7):
    for z in (130,350,570,790,940):
        n='side_panel_'+('L' if x<300 else 'R'); P[n]['s']=U(P[n]['s'],yc(3.4,DI-3.3,DI-.4,x,z)).cut(yc(1.75,DI-5,DI+1,x,z)); screw(f'scr_rear_{int(x)}_{z}','ST4.2x9.5 (옆판 버링 높이 3.3)',(x,DI+.9,z),(0,-1,0),4.2,9.5,['rear_panel'],'side_panel_'+('L' if x<300 else 'R'),'F',hd=8,hh=2)
for x in (130,343,556):
    P['base_pan']['s']=U(P['base_pan']['s'],yc(3.4,D-7.7,D-3.2,x,34)).cut(yc(1.75,D-9,D,x,34)); screw(f'scr_rear_b{x}','ST4.2x9.5 (바닥판 버링 높이 4.5)',(x,DI+.9,34),(0,-1,0),4.2,9.5,['rear_panel'],'base_pan','F',hd=8,hh=2)
ya,yb=CWT_Y0+26,CWT_Y1-26
for i,(x,y) in enumerate([(CX-92,ya),(CX+92,ya),(CX-92,yb),(CX+92,yb)]):
    zr=CZ+math.sqrt((R_TB+1)**2-(x-CX)**2); zt=CZ+338      # 낮은 자리: 보스 팔을 짧게
    bs=cyl(11.5,(x,y,zr-3),(x,y,zt)).cut(yc(R_TB+.5,0,900))
    P['cw_top']['s']=P['cw_top']['s'].cut(cyl(12.2,(x,y,zr-5),(x,y,zt+.3))).cut(cyl(4.2,(x,y,600),(x,y,1000))).cut(cyl(11,(x,y,zt+22),(x,y,1000)))
    P['tub_front']['s']=U(P['tub_front']['s'],bs).cut(cyl(2.6,(x,y,zt-24),(x,y,1000)))
    # 보스 뿌리 살: 둘레 고리 조각 + 앞뒤 살 (추와 수조 사이 18 mm 안). 추의 관성으로 보스 뿌리가 피로 기준을 넘던 자리
    sec=prism_xz([(CX,CZ)]+[pol(430,a_) for a_ in range(55,126,10)],0,900)
    P['tub_front']['s']=U(P['tub_front']['s'],yt(320.5,R_TB+1,y-3,y+3).intersect(sec).cut(cyl(2.6,(x,y,zt-24),(x,y,1000))),box(x-3,x+3,max(y-34,Y_TF+2),y+(34 if y<220 else 34),CZ+200,CZ+400).intersect(yt(320.5,R_TB+1,0,900)).cut(cyl(2.6,(x,y,zt-24),(x,y,1000))))
    screw(f'scr_cwt_{i}','PT6x45 + 와셔 (물림 22)',(x,y,zt+22),(0,0,-1),6,44,['cw_top'],'tub_front','M',hd=18,hh=4)
def finalize():
    for s in SCR:
        for c in s['clamp']:
            if c in ('motor','tub_front','cw_top','cw_front_L','cw_front_R'): continue
            a=V(*s['ax']);p=V(*s['p']); P[c]['s']=P[c]['s'].cut(cq.Solid.makeCylinder(s['d']/2+.3,s['L'],p-a*.01,a))
    for k,v in P.items():
        assert v['s'].isValid(),k
        if v['mass0'] is None: v['m']=v['s'].Volume()*RHO[v['mat']]
finalize()
if __name__=='__main__':
    print('parts',len(P),'screws',len(SCR),'belt L',round(BELT_L,1))
    print('덩어리 1 아님:',[(k,len(v['s'].Solids())) for k,v in P.items() if len(v['s'].Solids())!=1])
    g={}
    for k,v in P.items(): g[v['g']]=g.get(v['g'],0)+v['m']
    print('질량',{k:round(v,1) for k,v in g.items()},'합(운송볼트 빼고)',round(sum(v for k,v in g.items() if k!='T')+sum(s['s'].Volume()*7.85e-6 for s in SCR),1))
    import shutil; shutil.rmtree(H0+'/cad/parts',ignore_errors=True); os.makedirs(H0+'/cad/parts')
    A=cq.Assembly(name='W27')
    for k,v in P.items():
        cq.exporters.export(cq.Workplane(obj=v['s']),f'{H0}/cad/parts/{k}.step'); A.add(cq.Workplane(obj=v['s']),name=k,color=cq.Color(*[int(v['color'][i:i+2],16)/255 for i in (1,3,5)]))
    for s in SCR: A.add(cq.Workplane(obj=s['s']),name=s['name'],color=cq.Color(.3,.3,.3)); cq.exporters.export(cq.Workplane(obj=s['s']),f'{H0}/cad/parts/{s["name"]}.step')
    A.export(H0+'/cad/W27_assembly.step')
    json.dump({k:dict(g=v['g'],mat=v['mat'],color=v['color'],proc=v['proc'],m=round(v['m'],3)) for k,v in P.items()},open(f'{H0}/cad/parts.json','w'),ensure_ascii=False,indent=1)
    json.dump([{k:v for k,v in s.items() if k!='s'} for s in SCR],open(f'{H0}/cad/screws.json','w'),ensure_ascii=False,indent=1)
    json.dump(dict(SPT=SPT,SPB=SPB,DMT=DMT,DMB=DMB,belt_L=BELT_L,mb=mb,TBX=TBX,YM=[YM0,YM1],HE=HE),open(f'{H0}/cad/geo.json','w'),indent=1)
