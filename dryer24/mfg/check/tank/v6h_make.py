"""물통 6판: 구배 0.5도, 홀 센서 홈, 큰 플로트, 높이 ZT (기본 842).  (plus + 벨트 자리 + 금형 수정): 벽 물결 리브, 손잡이 막대, 접합선 띠 (QA·마케팅 기준 12-27): 바닥을 올려 넘어짐 방지, 위 +10 뒤 +6, 앞 덩어리 비움, 씻는 뚜껑, 뜨는 판 물 구멍, 뒤 손자리"""
import cadquery as cq,json,os
BD=float(os.environ.get('BD','2.5')); OUT=os.environ.get('OUTD','tk6f')
from cadquery import Vector as V
P='/mnt/project-files/dryer24/design/'
i=lambda p:cq.importers.importStep(p).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda r,x,y,z0,z1:cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
Y=lambda r,y0,y1,zc:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,zc),V(0,1,0))
ZB,ZT,Y1,S=695,float(os.environ.get('ZT','842')),560,1.8; LV=ZT-9   # 만수 신호 = 윗면 - 9, 막음 = 윗면 - 6
sec=lambda s,y0,y1,r,zc:B(20.5+s,145-s,y0,y1,ZB+s,ZT-s).cut(Y(r+s,y0-1,y1+1,zc))
out=sec(0,0,50,247.5,530).fuse(sec(0,49,Y1,291.6,538))
inn=sec(S,S,50-S,247.5,530).fuse(sec(S,47,Y1-S,291.6,538))
# 벨트 자리 (y 358~382): 하우징 턱을 넘어 앞으로 빠지도록 y 354 뒤는 모두 r 293.0
RB=293.0
out=out.cut(Y(RB,354,Y1+1,538)); inn=inn.cut(Y(RB+S,354-S,Y1+1,538))
# 구배 0.5도: 접합선 z 792 에서 위아래로 좁아짐 (앞면 위쪽은 앞 손자리 슬라이드라 곧게)
import math, numpy as np; k=math.tan(math.radians(.5)); d1=(792-ZB)*k; d2=(ZT-792)*k
def wed(e):
    a=cq.Workplane('XZ',origin=(0,700,0)).polyline([(20.5+d1+e,ZB-1),(145-e,ZB-1),(145-e,792),(145-d2-e,ZT+1),(20.5+d2+e,ZT+1),(20.5+e,792)]).close().extrude(800).val()
    b=cq.Workplane('YZ').polyline([(d1+e,ZB-1),(Y1-d1-e,ZB-1),(Y1-e,792),(Y1-d2-e,ZT+1),(e,ZT+1),(e,792)]).close().extrude(300).val(); return a.intersect(b)
fb=lambda e: cq.Workplane('YZ').polyline([(50-d1-e,ZB-1),(80,ZB-1),(80,900),(50-e,900),(50-e,792)]).close().extrude(300).val().cut(Y(291.6 if e==0 else 291.6+S,-1,90,538).cut(Y(1,-2,-1.5,538)) if 0 else Y(.1,-9,-8,538))
rear=lambda s_: sec(s_,49 if s_==0 else 47,Y1-s_,291.6,538)
fr=sec(0,0,50,247.5,530).cut(fb(0)); fi=sec(S,S,50-S,247.5,530).cut(fb(S))
out=fr.fuse(rear(0)).intersect(wed(0)); inn=fi.fuse(rear(S)).intersect(wed(S))
out=out.cut(Y(RB,354,Y1+1,538)); inn=inn.cut(Y(RB+S,354-S,Y1+1,538))
# 끝막이 홈: 하우징 앞 턱 (x 31~41, y 58~64, 높이 2.5) 이 여기 걸려 190 mm 뺀 자리에서 섬. 3 mm 들면 빠짐
out=out.cut(B(30,42,52,254,ZB-1,ZB+3)); inn=inn.cut(B(28.2,43.8,50.2,255.8,ZB-1,ZB+4.8))
# 홀 센서 돌기가 지나가는 홈: 왼벽, y 296 부터 뒤끝까지 (옆 슬라이드로 빠짐)
SG=(ZT-24,ZT-10.5); out=out.cut(B(0,24.0,296,600,*SG)); inn=inn.cut(B(0,24.0+1.5,296-S,600,SG[0]-S,ZT+1)); out=out.cut(B(0,24.0,335,600,SG[0],ZT+1))      # 안쪽은 지붕까지 채움 (코어가 아래로 빠짐), y 335 뒤는 바깥 홈을 위까지 틈
gr=B(30,136.5,-1,41,800,900); gr=cq.Workplane().add(gr).edges('|Z and >Y').fillet(6).edges('|Y and <Z').fillet(4).val(); RV=6.; inn=inn.cut(cq.Workplane().add(B(28.2,138.3,0,42.8,798.2,900)).edges('|Z and >Y').fillet(RV+1.8).val())
thk=lambda z:cq.Workplane('XY',origin=(0,0,z)).add(cq.Workplane('XY',origin=(0,0,z)).add(B(28.2-.8,138.3+.8,16,42.8+.8,z,z+1)).edges('|Z and >Y').fillet(RV+2.6).faces('<Z').wires().val()).toPending()
inn=inn.cut(thk(826).extrude(74).val()).cut(thk(826).extrude(-3,taper=math.degrees(math.atan(.8/3))).val())      # 6c: 홈 뒤 두 모서리 둥글게 (위에서 본 R)
# 손잡이 막대: 통 윗판과 한 몸 (y 0~BY, z BZ~ZT). 양 끝은 옆벽까지 이어지고 뿌리는 둥글게 RB_. 손가락은 막대 뒤로 들어감
BY,BZ,RT=(float(q) for q in os.environ.get('BAR','16,824,14').split(','))
bar=cq.Workplane().add(B(20.5,145,0,BY,BZ,ZT)).edges('|X').fillet(2.5).val()
for x,sx in((30,1),(136.5,-1)):      # 뿌리 살: 뒤쪽 (위에서 본 모서리) 과 아래쪽
    bar=bar.fuse(B(min(x,x+sx*RT),max(x,x+sx*RT),BY-3,BY+RT,BZ,ZT).cut(cq.Solid.makeCylinder(RT,99,V(x+sx*RT,BY+RT,790))))
    bar=bar.fuse(B(min(x,x+sx*RT),max(x,x+sx*RT),0,BY,BZ-RT,BZ+3).cut(cq.Solid.makeCylinder(RT,99,V(x+sx*RT,-9,BZ-RT),V(0,1,0))))
if RT>1: inn=inn.cut(B(18,147,-1,BY,BZ,ZT+1)).cut(B(18,30,-1,BY+RT+1.8,BZ,ZT+1)).cut(B(136.5,147,-1,BY+RT+1.8,BZ,ZT+1))
out=out.cut(gr.cut(bar))
inn=inn.fuse(cq.Workplane().add(B(23,27.4,14.7,60,815,836)).edges('>Z and |Y').fillet(2.1).val())      # 6b: 막대 왼쪽 끝 뒤 덩어리 비움. 뒤로도 트여 공기·물이 안 갇힘
inn=inn.cut(cq.Workplane('YZ',origin=(18,0,0)).polyline([(31.7,836),(46,836),(58,841),(58,846),(31.7,846)]).close().extrude(20).val())      # 6c: 비운 자리 천장을 모서리 뒤까지 잇고 비스듬히 끝냄
# 6e: 막대 오른쪽 끝 뒤도 비움, 천장은 왼쪽처럼 y 46 까지 잇고 y 58 까지 비스듬히
inn=inn.fuse(cq.Workplane().add(B(139.1,142.7,14.7,60,815,835)).edges('>Z and |Y').fillet(1.7).val())
inn=inn.cut(cq.Workplane('YZ',origin=(132,0,0)).polyline([(31.7,835),(46,835),(58,841),(58,846),(31.7,846)]).close().extrude(15).val())
# 6e: 게이트 자리 세 곳 (Ø6 깊이 0.4), 얇은 뒤쪽은 안쪽에 Ø12 볼록
for gx,gy in((26,44),(139,46),(42,400)): out=out.cut(C(3,gx,gy,ZT-.4,ZT+1))
inn=inn.cut(cq.Solid.makeCone(6,8,1.2,V(42,400,ZT-2.8)))
out=out.cut(B(0,23.3,297.5,333.5,833.6,837.6))      # 6b: 플로트 테 옆 두꺼운 살 덜기 (센서 홈과 같은 슬라이드)
gas=cq.Workplane().add(B(24,141.5,3.5,BY-3.5,BZ+3.5,ZT-3.5)).edges('|X').fillet(3).edges().fillet(1.2).val(); out=out.cut(gas) if os.environ.get('GAS','1')=='1' else out      # 가스 사출로 비는 속 (살 3.5, 어림 모양)
RG=B(42,122,538,561,806,ZT-2.5); inn=inn.cut(B(40.2,123.8,536.2,561,804.2,ZT+1)); out=out.cut(RG)      # 뒤 손자리
LX,LY=101,390; FX,FY=42,308; T=ZT
# 벽 물결 리브: 안팎이 같이 들어가는 넓은 골 (구석이 없어 솔로 닦임)
DR=.5
def bead(x0,y0,z0,z1,d,w=26):
    p=[(x0-.01,y0-w/2),(x0-.01,y0+w/2),(x0+d,y0+w/2-1.5*d-1),(x0+d,y0-w/2+1.5*d+1)]
    q=cq.Workplane('XY',origin=(0,0,z0)).polyline(p).close().extrude(z1-z0).edges('|Z').edges('>X').fillet(2).val()
    L=12.   # 위아래 끝은 12 mm 에 걸쳐 완만하게 사라짐
    return q.intersect(cq.Workplane('XZ',origin=(0,y0+40,0)).polyline([(x0-.02,z0),(x0+d+.1,z0),(x0+d+.1,z1-L),(x0-.02,z1)]).close().extrude(80).val()).rotate(V(x0,0,792),V(x0,1,792),-DR)
SH=float(os.environ['SH']); YB=[84+SH+58*k for k in range(8)]; YB=[y for y in YB if 63<y<540]
inn=inn.intersect(inn.moved(cq.Location(V(.4,0,0))))
if BD>0:
    for y in YB: out=out.cut(bead(20.5,y,ZB-1,784,3.5)); inn=inn.cut(bead(20.5+2.2,y,ZB-1,784,3.5))
    for x,z0 in((62,ZB-1),(102,ZB-1)):
        def w_(y0,d):      # 뒤벽 골: 비탈을 완만하게 (폭 34, 골 바닥 10), 모서리 R3, 위 끝 14 mm 에 걸쳐 사라짐
            q=cq.Workplane('XY',origin=(0,0,z0)).polyline([(x-17,y0+.01),(x+17,y0+.01),(x+5,y0-d),(x-5,y0-d)]).close().extrude(784-z0).edges('|Z').edges('<Y').fillet(6).val()
            c=cq.Workplane('YZ',origin=(x-20,0,0)).polyline([(y0+.02,z0),(y0-d-.1,z0),(y0-d-.1,770),(y0+.02,784)]).close().extrude(40).val()
            return q.intersect(c).rotate(V(0,y0,792),V(1,y0,792),-DR)
        out=out.cut(w_(Y1,BD)); inn=inn.cut(w_(Y1-S,BD))
# 열판 접합선 z 792: 바깥으로 0.5 (끝 둥글게 R0.5) 두꺼운 띠 (z 787~797, 앞면 y 0 쪽은 유리 띠 때문에 없음)
RIM=.5; o2=out.intersect(B(0,200,0,600,787,797)); mo=lambda x,y: o2.moved(cq.Location(V(x,y,0)))
rim=mo(-RIM,0).fuse(mo(RIM,0)).fuse(mo(0,RIM)).fuse(mo(-RIM,RIM)).fuse(mo(RIM,RIM)).cut(out).cut(B(0,200,-5,560.0,700,900).intersect(B(28,140,-5,40,700,900)))
out=out.fuse(rim.cut(inn))
t=out.cut(inn)
# 드럼 쪽 곡면 벽: 안쪽 세로 갈비 (두께 1.0, 높이 5, 간격 20, 끝 둥글게 0.45)
RH=float(os.environ.get('RH','5'))
if RH>0:
    for y in [64+20*k for k in range(25)]:
        r0=291.6 if y<351 else RB; rb=Y(r0+S+RH,y-.5,y+.5,538).cut(Y(r0+S-.3,y-2,y+2,538)).intersect(B(21,144.5,0,Y1,ZB+1,785)); rb=max(rb.Solids(),key=lambda q:q.Volume())
        try: rb=cq.Workplane().add(rb).edges(cq.selectors.RadiusNthSelector(-1)).fillet(.45).val()
        except Exception: pass
        t=t.fuse(rb.intersect(out))
# 입구 하나 (지름 62): 따르기 + 씻기. 오른쪽 모서리로 홈을 내 두 손으로 잡고 옆으로 돌려 따름
t=t.fuse(C(42,LX,LY,T-6,T).intersect(out)).fuse(B(LX,145,LY-27,LY+27,T-5,T).intersect(out)).fuse(C(34,LX,LY,T-10,T-2))
t=t.cut(C(39,LX,LY,T-4,T+4)).cut(C(31,LX,LY,T-36,T+4)).cut(B(LX,150,LY-24,LY+24,T-3.2,T+4))
t=t.cut(B(LX-33.5,LX+33.5,LY-6.5,LY+6.5,T-20,T-1).intersect(C(33.5,LX,LY,T-36,T+4)))
t=t.fuse(C(22.5,FX,FY,T-5.4,T).intersect(out)).cut(C(16.2,FX,FY,T-40,T+4)).cut(C(19.5,FX,FY,T-2.4,T+4))      # 테 밑 살 3.0
ntc=lambda a,b: B(FX-a/2,FX+a/2,FY,FY+17.2,T-9,T+1).fuse(B(FX-b/2,FX+b/2,FY-18,FY,T-9,T+1).rotate(V(FX,FY,0),V(FX,FY,1),45)).intersect(C(17.2,FX,FY,T-20,T+4))
t=t.cut(ntc(8.5,11.5))      # 걸림 두 개가 0도와 225도 (마주 보지 않음, 폭도 다름): 한 방향으로만 들어감. 옆벽 쪽 180도는 지나지 않음
# --- 플로트 통: 불투명, 옆벽(-x) 쪽은 막고 드럼 쪽(+x)에만 창 2개. 맨손으로 90도 돌려 뺌. 플로트와 자석은 녹여 붙인 바닥으로 갇힘
sct=lambda r0,r1,a0,a1,z0,z1: C(r1,FX,FY,z0,z1).cut(C(r0,FX,FY,z0-1,z1+1)).intersect(cq.Workplane('XY',origin=(FX,FY,z0)).polyline([(0,0)]+[(60*math.cos(math.radians(q)),60*math.sin(math.radians(q))) for q in np.linspace(a0,a1,7)]).close().extrude(z1-z0).val())
for a in((22,78),(-78,-22)): t=t.cut(sct(17.2,24,*a,T-6,T-4.2))      # 창 앞의 목 살을 덜어 물이 플로트 위로도 빠짐
for x0,y0 in((FX+3.2,FY+19.9),(FX-6.2,FY-23.5)): t=t.fuse(cq.Workplane().add(B(x0,x0+3,y0,y0+3.6,T-1,T+2)).edges('|Z').fillet(.6).edges('>Z').fillet(.2).val())      # 6f: 잠금 멈춤 턱 두 개 (높이 2)
_e=[e for e in t.Edges() if e.BoundingBox().zmin>T-.01 and e.BoundingBox().zmax<T+.01 and any(x0-.05<e.Center().x<x0+3.05 and y0-.05<e.Center().y<y0+3.65 for x0,y0 in((FX+3.2,FY+19.9),(FX-6.2,FY-23.5)))]
t=t.fillet(.3,_e); print("뿌리 모서리",len(_e),[(e.geomType(),round(e.Length(),1)) for e in _e])      # 뿌리 R0.3
t=t.fuse(sct(16.35,20,-21.5,-13.5,T-10.4,T-5)).fuse(sct(16.35,20,-25.5,-20,T-10.4,T-4.2))      # 6f: 플로트 통 돌림 멈춤. 잠글 때 (위에서 봐 시계 방향) 는 걸림 하나, 뺄 때는 다른 걸림이 여기 닿음

t=max(t.Solids(),key=lambda q:q.Volume()); print(SH,YB,t.isValid(),round(t.Volume()/1e3,1)); cq.exporters.export(cq.Workplane().add(t),os.environ['SH']+'.step'); cq.exporters.export(cq.Workplane().add(t),os.environ['SH']+'.stl',tolerance=.05,angularTolerance=.1)
