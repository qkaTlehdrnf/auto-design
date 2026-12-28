"""물통 5판 (plus + 벨트 자리 + 금형 수정): 벽 물결 리브, 손잡이 막대, 접합선 띠 (QA·마케팅 기준 12-27): 바닥을 올려 넘어짐 방지, 위 +10 뒤 +6, 앞 덩어리 비움, 씻는 뚜껑, 뜨는 판 물 구멍, 뒤 손자리"""
import cadquery as cq,json,os
BD=float(os.environ.get('BD','2.5')); OUT=os.environ.get('OUTD','tk4')
from cadquery import Vector as V
P='/mnt/project-files/dryer24/design/'
i=lambda p:cq.importers.importStep(p).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda r,x,y,z0,z1:cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
Y=lambda r,y0,y1,zc:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,zc),V(0,1,0))
ZB,ZT,Y1,LV,S=695,839,560,828,1.8
sec=lambda s,y0,y1,r,zc:B(20.5+s,145-s,y0,y1,ZB+s,ZT-s).cut(Y(r+s,y0-1,y1+1,zc))
out=sec(0,0,50,247.5,530).fuse(sec(0,49,Y1,291.6,538))
inn=sec(S,S,50-S,247.5,530).fuse(sec(S,47,Y1-S,291.6,538))
# 벨트 자리 (y 358~382): 하우징 턱을 넘어 앞으로 빠지도록 y 354 뒤는 모두 r 293.0
RB=293.0
out=out.cut(Y(RB,354,Y1+1,538)); inn=inn.cut(Y(RB+S,354-S,Y1+1,538))
gr=B(30,139,-1,36,800,900); gr=cq.Workplane().add(gr).edges('|Y and <Z').fillet(4).val(); inn=inn.cut(B(28.2,140.8,0,37.8,798.2,900))
# 손잡이 막대: 통 윗판과 한 몸 (y 0~9.5, z 828.5~839). 손가락은 막대 뒤 9.5~36 으로 들어감
out=out.cut(gr.cut(cq.Workplane().add(B(29,140,0,9.5,828.5,ZT)).edges('|X').fillet(2.5).val()))
RG=B(42,122,538,561,806,ZT-2.5); inn=inn.cut(B(40.2,123.8,536.2,561,804.2,ZT)); out=out.cut(RG)      # 뒤 손자리
LX,LY=101,390; FX,FY=42,308; T=ZT
# 벽 물결 리브: 안팎이 같이 들어가는 넓은 골 (구석이 없어 솔로 닦임)
def bead(x0,y0,z0,z1,d,w=26):
    p=[(x0-.01,y0-w/2),(x0-.01,y0+w/2),(x0+d,y0+w/2-1.5*d-1),(x0+d,y0-w/2+1.5*d+1)]
    q=cq.Workplane('XY',origin=(0,0,z0)).polyline(p).close().extrude(z1-z0).edges('|Z').edges('>X').fillet(2).val()
    L=12.   # 위아래 끝은 12 mm 에 걸쳐 완만하게 사라짐
    return q.intersect(cq.Workplane('XZ',origin=(0,y0+40,0)).polyline([(x0-.02,z0),(x0+d+.1,z0),(x0+d+.1,z1-L),(x0-.02,z1)]).close().extrude(80).val())
YB=[84+58*k for k in range(8)]
if BD>0:
    for y in YB: out=out.cut(bead(20.5,y,ZB-1,784,BD)); inn=inn.cut(bead(20.5+S,y,ZB-1,784,BD))
    for x,z0 in((62,ZB-1),(102,ZB-1)):
        w_=lambda y0,d: cq.Workplane('XY',origin=(0,0,z0)).polyline([(x-12,y0+.01),(x+12,y0+.01),(x+7,y0-d),(x-7,y0-d)]).close().extrude(784-z0).val()
        out=out.cut(w_(Y1,BD)); inn=inn.cut(w_(Y1-S,BD))
# 열판 접합선 z 792: 바깥으로 0.8 두꺼운 띠 (z 787~797, 앞면 y 0 쪽은 유리 띠 때문에 없음)
RIM=.8; o2=out.intersect(B(0,200,0,600,787,797)); mo=lambda x,y: o2.moved(cq.Location(V(x,y,0)))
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
t=t.fuse(C(21,FX,FY,T-5.4,T).intersect(out)).cut(C(16.2,FX,FY,T-36,T+4)).cut(C(18.2,FX,FY,T-2.4,T+4))      # 테 밑 살 3.0
ntc=lambda a,b: B(FX-a/2,FX+a/2,FY,FY+17.6,T-9,T+1).fuse(B(FX-b/2,FX+b/2,FY-17.6,FY,T-9,T+1)).intersect(C(17.6,FX,FY,T-20,T+4))
t=t.cut(ntc(8.5,11.5))      # 걸림 폭 7 과 10: 180도 돌려 끼울 수 없음
ins=C(16,FX,FY,T-31,T-1.2).fuse(C(18,FX,FY,T-1.2,T)).cut(C(14.6,FX,FY,T-29.5,T-2.6)).cut(C(6,FX,FY,T-5,T+2)).cut(C(12,FX,FY,T-.6,T+2)).cut(C(6,FX,FY,T-33,T-29))
for a in range(4): ins=ins.cut(B(-4.5,4.5,8,30,T-29.5,T-9.5).rotate(V(0,0,0),V(0,0,1),45+90*a).moved(cq.Location(V(FX,FY,0))))
ins=ins.fuse(B(FX+12.6,FX+15,FY-1.4,FY+1.4,T-28,T-3).cut(C(12.6,FX,FY,0,900)))      # 방향 키
ins=ins.fuse(B(FX,FX+17.3,FY-3.5,FY+3.5,T-8.2,T-5.6).fuse(B(FX-17.3,FX,FY-5,FY+5,T-8.2,T-5.6)).intersect(C(17.3,FX,FY,0,900).cut(C(15.5,FX,FY,0,900))))      # 끼운 뒤 90도 돌린 자리
oring=C(18,FX,FY,T-2.7,T-1.2).cut(C(16.3,FX,FY,T-4,T))      # 눌리기 전 1.5, 자리 1.2
bot=ins.intersect(B(0,200,200,400,700,T-28)); ins=ins.cut(B(0,200,200,400,700,T-28))
bot=bot.fuse(C(14.5,FX,FY,T-29.5,T-26.5).cut(C(13.4,FX,FY,T-30,T-26)).cut(B(FX+10,FX+16,FY-1.7,FY+1.7,T-30,T-20)))     # 끼우는 바닥
disc=C(13.2,FX,FY,T-29.4,T-21.4).cut(B(FX+12,FX+15,FY-1.9,FY+1.9,T-40,T-10))      # 플로트 8 mm (밀도 0.45): 만수 신호 z 828 (14.8 mm 뜸), z 832 에서 막음 (18.8 mm). 홈이 키를 탐
lid=C(38.6,LX,LY,T-3.8,T-.2).fuse(C(30.6,LX,LY,T-12.8,T-3).cut(C(28.6,LX,LY,T-16,T-3.5)))
lid=lid.fuse(B(LX-5.5,LX+5.5,LY-33,LY+33,T-12.8,T-10.2).intersect(C(33,LX,LY,0,900).cut(C(29.5,LX,LY,0,900))))        # 90도 돌림 걸림
lid=lid.cut(C(37.4,LX,LY,T-4,T-2.6).cut(C(34.4,LX,LY,T-5,T-2))); gas=C(37.3,LX,LY,T-4.4,T-2.6).cut(C(34.5,LX,LY,T-5,T-2))
lid=lid.cut(C(26,LX,LY,T-2,T+4).cut(B(LX-31,LX+31,LY-3.5,LY+3.5,T-6,T+5)))
foot=B(24,48,541,555,ZB-1,ZB+1); t=t.fuse(B(22.3,51,539,558,ZB+1,ZB+2.8).intersect(out)).cut(B(24,48,541,555,ZB-2,ZB+1))
f0=[s for s in i(P+'step_d2_hp10/drawer.step').Solids()]; f0=min(f0,key=lambda s:s.Volume()); front=f0.cut(B(-5,160,-9,9,600,ZB)).cut(t)
f4=lambda q,w:cq.Workplane().add(q).edges('|Y and <Z').fillet(w).val()
ln=f4(B(30.2,138.8,.2,35.8,800.2,827),4).cut(f4(B(31.4,137.6,-1,34.6,801.4,840),2.8)).cut(front).cut(t)
low=B(0,200,0,600,600,LV); w=t.fuse(lid).fuse(ins).fuse(disc).fuse(bot)
water=inn.cut(w).intersect(low); water=max(water.Solids(),key=lambda s:s.Volume())
R=dict(body=t,front=front,lid=lid,float_insert=ins,float_bottom=bot,float_disc=disc,float_gasket=oring,lid_gasket=gas,foot=foot,grip_liner=ln)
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
    rho=dict(body=.905e-6,front=1.1e-6,float_insert=1.05e-6,float_bottom=1.05e-6,lid_gasket=1.1e-6,float_gasket=1.1e-6,foot=1.1e-6,lid=.95e-6,cap=1.1e-6,float_disc=.45e-6,grip_liner=1.05e-6)
    fl=t.fuse(front).intersect(B(-9,200,-9,600,ZB,ZB+.3)); pts=np.array([v.toTuple()[:2] for q in fl.Solids() for v in q.tessellate(.1)[0]]); H=ConvexHull(pts)
    for nm,k in(('가득',1),('반',.5),('빈',0)):
        W=water if k==1 else water.intersect(B(0,200,0,600,600,770)); A=[(s,rho[n]) for n,s in R.items()]+([(W,1e-6)] if k else [])
        M=sum(s.Volume()*r for s,r in A); c=np.array([sum(s.Volume()*r*getattr(s.Center(),q) for s,r in A)/M for q in 'xyz']); d=min(-(H.equations[:,:2]@c[:2]+H.equations[:,2]))
        print(nm,'물 L',round(W.Volume()/1e6*(k>0),2),'kg',round(M,2),'중심',c.round(1),'받침 안쪽',round(d,1),'넘어지는 각',round(np.degrees(np.arctan(d/(c[2]-ZB))),1))
