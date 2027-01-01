"""물통 6판: 구배 0.5도, 홀 센서 홈, 큰 플로트, 높이 ZT (기본 842).  (plus + 벨트 자리 + 금형 수정): 벽 물결 리브, 손잡이 막대, 접합선 띠 (QA·마케팅 기준 12-27): 바닥을 올려 넘어짐 방지, 위 +10 뒤 +6, 앞 덩어리 비움, 씻는 뚜껑, 뜨는 판 물 구멍, 뒤 손자리"""
import cadquery as cq,json,os
BD=float(os.environ.get('BD','2.5')); OUT=os.environ.get('OUTD','tk4')
from cadquery import Vector as V
P='/mnt/project-files/dryer24/design/'
i=lambda p:cq.importers.importStep(p).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda r,x,y,z0,z1:cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
Y=lambda r,y0,y1,zc:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,zc),V(0,1,0))
ZB,ZT,Y1,S=695,float(os.environ.get('ZT','842')),560,1.8; LV=float(os.environ.get('LV',ZT-9))   # 만수 신호 = 윗면 - 9, 막음 = 윗면 - 6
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
# 끝막이 홈: 하우징 앞 턱 (x 33~41, y 58~64, 높이 2.5) 이 여기 걸려 190 mm 뺀 자리에서 섬. 3 mm 들면 빠짐
out=out.cut(B(32,42,52,254,ZB-1,ZB+3)); inn=inn.cut(B(30.2,43.8,50.2,255.8,ZB-1,ZB+4.8))
# 홀 센서 돌기가 지나가는 홈: 왼벽, y 296 부터 뒤끝까지 (옆 슬라이드로 빠짐)
SG=(ZT-32,ZT-10.5); out=out.cut(B(0,24.0,296,600,*SG)); inn=inn.cut(B(0,24.0+1.5,296-S,600,SG[0]-S,ZT+1)); out=out.cut(B(0,24.0,335,600,SG[0],ZT+1))      # 안쪽은 지붕까지 채움 (코어가 아래로 빠짐), y 335 뒤는 바깥 홈을 위까지 틈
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
# 끝까지 끼우면 하우징 뒤벽에 닿아 "톡" 멈추는 두 자리: Ø10, 면 y 561.5 (접합선 띠보다 1.0 뒤), 안쪽 덧살 1.2
SP=[(31,801),(134,801)]
Yc=lambda r,x,z,y0,y1: cq.Solid.makeCylinder(r,y1-y0,V(x,y0,z),V(0,1,0))
for x,z in SP: out=out.fuse(cq.Solid.makeCone(6.5,5,2.0,V(x,559.5,z),V(0,1,0))); inn=inn.cut(cq.Solid.makeCone(6.5,8,1.6,V(x,558.6,z),V(0,-1,0)))
# 벽 물결 리브: 안팎이 같이 들어가는 넓은 골 (구석이 없어 솔로 닦임)
DR=.5
def bead(x0,y0,z0,z1,d,w=26):
    p=[(x0-.01,y0-w/2),(x0-.01,y0+w/2),(x0+d,y0+w/2-1.5*d-1),(x0+d,y0-w/2+1.5*d+1)]
    q=cq.Workplane('XY',origin=(0,0,z0)).polyline(p).close().extrude(z1-z0).edges('|Z').edges('>X').fillet(2).val()
    L=12.   # 위아래 끝은 12 mm 에 걸쳐 완만하게 사라짐
    return q.intersect(cq.Workplane('XZ',origin=(0,y0+40,0)).polyline([(x0-.02,z0),(x0+d+.1,z0),(x0+d+.1,z1-L),(x0-.02,z1)]).close().extrude(80).val()).rotate(V(x0,0,792),V(x0,1,792),-DR)
YB=[105+58*k for k in range(8)]      # 6f: 플로트 통 (y 308) 이 두 골 가운데 오게 (골이 깊어져 3 L 긴 통에 닿으므로)
if BD>0:
    for y in YB: out=out.cut(bead(20.5,y,ZB-1,784,3.5,30)); inn=inn.cut(bead(20.5+S,y,ZB-1,784,3.5,30))      # 6f: 골을 깊게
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
# 6f: 왼벽 살 1.8 → 2.2 (안쪽으로 0.4). 아래 통은 전부, 위 통은 플로트 통 앞 (y 280) 까지. 위아래 코어가 접합선 쪽으로 빠지는 모양 그대로
lay=inn.cut(inn.moved(cq.Location(V(.4,0,0)))).intersect(B(20,28.5,48,550,ZB+2,792).fuse(B(20,28.5,60,280,792,ZT-1.5)))
lay=cq.Compound.makeCompound([q for q in lay.Solids() if q.Volume()>20 and q.BoundingBox().xmin<24]); print('덧살',len(lay.Solids()),round(lay.Volume()/1e3,1)); t=t.fuse(*lay.Solids())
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
SEAT=T-3.5; FB=T-36.4; DS=0.; CB=FB-DS      # 플로트 밑 자리 DS (용수철 안은 버림). CB = 통 바닥 윗면, FB = 플로트가 앉는 높이
# 막는 면, 통 바닥 윗면. 플로트가 14.8 mm 뜨면 신호, 17.9 뜨면 막음
ins=C(16,FX,FY,CB-1.5,T-1.2).fuse(C(19.3,FX,FY,T-1.2,T)).cut(C(14.6,FX,FY,CB,T-2.3)).cut(C(6,FX,FY,CB-4,CB+.5))      # 6f: 천장은 막힘 (안쪽 z 839.7). 물 구멍은 x 80 으로 옮김
ins=ins.cut(C(15,FX,FY,T-1.1,T+1).cut(C(8,FX,FY,T-9,T+2)))      # 손가락 자리와 물 빠지는 홈
ins=ins.fuse(B(FX-3,FX+3,FY-14.5,FY+14.5,T-1.8,T+2.6))
ins=ins.fuse(B(FX-3,FX+3,FY-23,FY+23,T+.3,T+2.6).intersect(C(22.5,FX,FY,T-9,T+9)))      # 6f: 날개 끝을 r 22.5 까지. 잠기면 통 윗면의 작은 턱 두 개에 닿아 멈춤
# 6f: 물 구멍은 통 윗면 (x 80, y 308) 에 따로 (생산기술 안, QA 12-28). 집 천장의 고정 갈비가 접시 마개 축을 2.7 눌러 엶
M_='/mnt/project-files/dryer24/mfg/check/tank/dock/'; cage,val,rib_h=[i(M_+n) for n in('v3_cage.step','v3_valve.step','v3_rib_front1.5.step')]
t=t.fuse(cq.Solid.makeCone(13.8,15.3,1.5,V(80,308,T-3))).cut(C(11.2,80,308,T-9,T+1))      # 테 밑 덧살 (z 839.0 까지)
t=t.cut(C(13.1,80,308,T-1.2,T+1))
# 플로트가 앞뒤 (y) 로 노는 폭을 ±0.8 → ±0.4 로 줄이는 가는 세로 줄 두 개 (폭 1.2, 높이 0.4). 나머지 둘레 틈 0.8 은 그대로
GY=lambda z0,z1: B(FX-.6,FX+.6,FY+14.2,FY+15,z0,z1).fuse(B(FX-.6,FX+.6,FY-15,FY-14.2,z0,z1))
ins=ins.fuse(GY(CB+3.2,T-2.3))
# 손잡이 날개: 잠기면 앞뒤 방향, 덜 돌리면 가로로 서서 하우징 턱에 걸림
for a in((22,78),(-78,-22)): ins=ins.cut(sct(13,30,*a,CB,T-4.2))
ins=ins.fuse(B(FX+10.9,FX+15,FY-1,FY+1,CB+1.5,T-4).intersect(C(15,FX,FY,0,900)))      # 방향 키: 플로트의 평평한 면을 잡음
ins=ins.fuse(B(FX,FX+17.3,FY-3.5,FY+3.5,T-10.2,T-5.6).fuse(B(FX-17.3,FX,FY-5,FY+5,T-10.2,T-5.6).rotate(V(FX,FY,0),V(FX,FY,1),45)).intersect(C(17.0,FX,FY,0,900).cut(C(15.5,FX,FY,0,900))))
ins=ins.cut(C(17,FX,FY,T-2.1,T-1.2).cut(C(15.6,FX,FY,T-3,T)))      # 고리 안 테가 물리는 홈
oring=C(19.0,FX,FY,T-2.7,T-1.2).cut(C(17.4,FX,FY,T-4,T)).fuse(C(17.4,FX,FY,T-2.0,T-1.2).cut(C(15.6,FX,FY,T-4,T)))      # 안 테로 통에 물려 저절로 안 빠짐
bot=ins.intersect(B(0,200,200,400,700,CB+1.5)); ins=ins.cut(B(0,200,200,400,700,CB+1.5))
bot=bot.fuse(C(14.5,FX,FY,CB,CB+3).cut(C(13.9,FX,FY,CB-1,CB+4)).cut(B(FX,FX+16,FY-15,FY+15,CB+1.5,CB+9)))      # 초음파로 녹여 붙임 (못 엶)
mag=B(FX-11.6,FX-3.6,FY-5,FY+5,FB+1.9,FB+6.9)      # 자석 10x8x5, 위아래 자화. 발포 PP 로 사방 1.1 이상 덮음
capb=B(FX-12.5,FX-1.7,FY-5.9,FY+5.9,FB+1.0,FB+7.8).cut(mag)      # 단단한 PP 껍질 0.8, 두 쪽을 초음파로 녹여 붙임
capo=B(FX-12.5,FX-1.7,FY-5.9,FY+5.9,FB+1.0,FB+7.8)
NT=lambda z0,z1: B(FX+10.2,FX+15,FY-1.7,FY+1.7,z0,z1)      # 6f: 방향 홈. 평평한 면을 없애 넓이 +17 %
disc=C(13.8,FX,FY,FB+1.2,FB+18.3).cut(NT(FB,T))      # 6f: 높이 17.1, 밀도 0.39 ±0.03 (QA 확정)
for a in(60,180,300): disc=disc.fuse(C(1.2,FX+11.5*math.cos(math.radians(a)),FY+11.5*math.sin(math.radians(a)),FB+.1,FB+1.3) if a!=180 else C(1.2,FX-.5,FY-10,FB+.1,FB+1.3))
CH=cq.Workplane('XY',origin=(FX-1.7,FY-5.9,FB)).polyline([(0,0),(-1.4,0),(0,1.4)]).close().extrude(9).val(); capb=capb.cut(CH); capo=capo.cut(CH)      # 껍질 한 모서리를 깎아 뒤집어 못 넣음
disc=disc.cut(capo)
# --- "3 L" 긴 플로트 통 (쌓기 키트): 윗부분은 같고 물에 뜨는 몸을 DL 아래로. 막대가 자석을 같은 자리로 올림
DL=float(os.environ.get('DL','57.7')); HB=26.5; DR3=14.6
FL=T-9-DL-DR3-14.8; CL=FL-DS      # FL 뜨는 몸 자리, CL 긴 통 바닥 윗면
D_=lambda z0,z1: C(13.8,FX,FY,z0,z1).cut(NT(z0-1,z1+1))
ex=C(16,FX,FY,CL-1.5,FB+2).cut(C(14.6,FX,FY,CL,FB+3)).cut(C(6,FX,FY,CL-4,CL+.5))
for a in((22,78),(-78,-22)):
    ex=ex.cut(sct(13,30,*a,CL,FL+26)).cut(sct(13,30,*a,FL+30,FB+3))      # 창 사이 가로 살 4 mm
ex=ex.fuse(B(FX+10.9,FX+15,FY-1,FY+1,CL+1.5,FB+2).intersect(C(15,FX,FY,0,900)))
ins3=ins.fuse(ex).cut(C(14.6,FX,FY,CL,FB+2).cut(B(FX+8.2,FX+15,FY-5,FY+5,0,900)))      # 바닥은 본 통처럼 접합 (한 덩어리로 그림)
ins3=ins3.fuse(GY(CL+2,T-2.3))
for a in((22,78),(-78,-22)): ins3=ins3.cut(sct(13,30,*a,FL+30,FB+3))
ins3=ins3.cut(cq.Workplane(cq.Plane((FX-16.2,FY,FL+38),(0,-1,0),(-1,0,0))).text('3 L',12,-.7,fontPath=os.path.expanduser('~/work/KR.otf')).val())      # 새김 0.5
foam3=D_(FL+.1,FL+.1+HB)
pl=D_(FB+8.7,FB+10.7)
stem=C(2.5,FX+1.5,FY,FL+.1+HB,FB+10.7).fuse(pl).fuse(capo).fuse(B(FX-9,FX+1.5,FY-1,FY+1,FB+7,FB+10)).fuse(B(FX-4,FX+1.5,FY-1,FY+1,FB+2,FB+8)).cut(mag)

# 12-29: 뒤 멈춤 면 y 561.5 보다 나온 살 (z 795.7~797) 을 깎음
t=t.cut(B(-5,160,561.5,600,600,900))
# 12-29: 주황 줄 자리. 서랍 띠 옆면 (x 147) 보다 0.7 들어간 x 146.3, y 1.05~4.05, 접합선 (z 792) 위아래로 이음, 빼기 비탈, 아래 끝 45도. 인쇄는 z 797~827
t=t.fuse(cq.Workplane('XZ',origin=(0,4.05,0)).polyline([(143.6,784.4),(146.2,787),(146.3,792),(146.05,828),(143.6,828)]).close().extrude(3).val().cut(inn))
lid=C(38.6,LX,LY,T-3.8,T-.2).fuse(C(30.6,LX,LY,T-12.8,T-3).cut(C(28.6,LX,LY,T-16,T-3.5)))
lid=lid.fuse(B(LX-5.5,LX+5.5,LY-33,LY+33,T-12.8,T-10.2).intersect(C(33,LX,LY,0,900).cut(C(29.5,LX,LY,0,900))))        # 90도 돌림 걸림
lid=lid.cut(C(37.4,LX,LY,T-4,T-2.6).cut(C(34.4,LX,LY,T-5,T-2))); gas=C(37.3,LX,LY,T-4.4,T-2.6).cut(C(34.5,LX,LY,T-5,T-2))
lid=lid.cut(C(26,LX,LY,T-2,T+4).cut(B(LX-31,LX+31,LY-3.5,LY+3.5,T-6,T+5)))
foot=B(24,48,541,555,ZB-1,ZB+1); t=t.fuse(B(22.3,51,539,558,ZB+1,ZB+2.8).intersect(out)).cut(B(24,48,541,555,ZB-2,ZB+1))
f0=[s for s in i(P+'step_d2_hp10/drawer.step').Solids()]; f0=min(f0,key=lambda s:s.Volume()); front=f0.cut(B(-5,160,-9,9,600,ZB)).cut(t)
f4=lambda q,w:cq.Workplane().add(q).edges('|Y and <Z').fillet(w).val()
fv=lambda q,w:cq.Workplane().add(q).edges('|Z and >Y').fillet(w).val()
ln=f4(fv(B(30.2,136.3,.2,40.8,800.2,823.8),RV-.2),4).cut(f4(fv(B(31.4,135.1,-1,39.6,801.4,840),RV-1.4),2.8)).cut(front).cut(t)
low=B(0,200,0,600,600,LV); w=t.fuse(lid).fuse(ins).fuse(disc).fuse(bot).fuse(mag).fuse(capo).fuse(val).fuse(cage)
water=inn.cut(w).intersect(low); water=max(water.Solids(),key=lambda s:s.Volume())
R=dict(housing_rib=rib_h,inlet_cage=cage,body=t,front=front,lid=lid,float_insert=ins,float_bottom=bot,float_disc=disc,float_magnet=mag,inlet_valve=val,float_capsule=capb,float3_insert=ins3,float3_foam=foam3,float3_stem=stem,float_gasket=oring,lid_gasket=gas,foot=foot,grip_liner=ln)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for n,s in list(R.items())+[('water',water)]:
        q=s.BoundingBox(); print(n,s.isValid(),len(s.Solids()),round(s.Volume()/1e3,1),[round(k,1) for k in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
        cq.exporters.export(cq.Workplane().add(s),f'{OUT}/tank_{n}.step'); cq.exporters.export(cq.Workplane().add(s),f'{OUT}/tank_{n}.stl',tolerance=.03,angularTolerance=.06)
    N=list(R)
    for a in range(len(N)):
        for b in range(a): 
            v=R[N[a]].intersect(R[N[b]]).Volume()
            if v>.05: print('겹침',N[a],N[b],round(v,1))
    import numpy as np
    from scipy.spatial import ConvexHull
    rho=dict(housing_rib=0,inlet_cage=.905e-6,body=.905e-6,front=1.1e-6,float_insert=1.05e-6,float_bottom=1.05e-6,lid_gasket=1.1e-6,float_gasket=1.1e-6,foot=1.1e-6,lid=.95e-6,cap=1.1e-6,inlet_valve=1.0e-6,float_disc=.39e-6,float_capsule=.9e-6,float3_insert=0,float3_foam=0,float3_stem=0,float_magnet=7.5e-6,grip_liner=1.05e-6)
    fl=t.fuse(front).intersect(B(-9,200,-9,600,ZB,ZB+.3)); pts=np.array([v.toTuple()[:2] for q in fl.Solids() for v in q.tessellate(.1)[0]]); H=ConvexHull(pts)
    for nm,k in(('가득',1),('반',.5),('빈',0)):
        W=water if k==1 else water.intersect(B(0,200,0,600,600,770)); A=[(s,rho[n]) for n,s in R.items()]+([(W,1e-6)] if k else [])
        M=sum(s.Volume()*r for s,r in A); c=np.array([sum(s.Volume()*r*getattr(s.Center(),q) for s,r in A)/M for q in 'xyz']); d=min(-(H.equations[:,:2]@c[:2]+H.equations[:,2]))
        print(nm,'물 L',round(W.Volume()/1e6*(k>0),2),'kg',round(M,2),'중심',c.round(1),'받침 안쪽',round(d,1),'넘어지는 각',round(np.degrees(np.arctan(d/(c[2]-ZB))),1))
