"""물통 2판 (QA·마케팅 기준 12-27): 바닥을 올려 넘어짐 방지, 위 +10 뒤 +6, 앞 덩어리 비움, 씻는 뚜껑, 뜨는 판 물 구멍, 뒤 손자리"""
import cadquery as cq,json
from cadquery import Vector as V
P='/mnt/project-files/dryer24/design/'
i=lambda p:cq.importers.importStep(p).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
C=lambda r,x,y,z0,z1:cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
Y=lambda r,y0,y1,zc:cq.Solid.makeCylinder(r,y1-y0,V(300,y0,zc),V(0,1,0))
ZB,ZT,Y1,LV,S=695,839,560,828,1.8
sec=lambda s,y0,y1,r,zc:B(20.5+s,145-s,y0,y1,ZB+s,ZT-s).cut(Y(r+s,y0-1,y1+1,zc))
out=sec(0,4.5,50,247.5,530).fuse(sec(0,49,Y1,291.6,538))
inn=sec(S,4.5+S,50-S,247.5,530).fuse(sec(S,47,Y1-S,291.6,538))
gr=B(30,139,0,34,806,900); gr=cq.Workplane().add(gr).edges('|Y and <Z').fillet(4).val(); inn=inn.cut(B(28,141,0,36,804,900)); out=out.cut(gr)
RG=B(42,122,534,560,803,829); inn=inn.cut(B(40,124,532,560,801,831)); out=out.cut(RG)      # 뒤 손자리
LX,LY=92,180; FX,FY=42,308; SX,SY=88,506; T=ZT
t=out.cut(inn)
t=t.fuse(C(45,LX,LY,T-6,T).cut(C(42,LX,LY,T-4,T+4))).fuse(C(38,LX,LY,T-14,T-2)).cut(C(42,LX,LY,T-4,T+4)).cut(C(35,LX,LY,T-36,T+4))     # 씻는 입구 Ø70
t=t.fuse(C(21,SX,SY,T-10,T)).cut(C(15,SX,SY,T-36,T+4)).cut(C(18,SX,SY,T-3,T+4))                # 따르는 곳 Ø30
pad=B(SX-9,SX+9,SY-41,SY-18,T-8,T); t=t.fuse(pad.cut(C(21,SX,SY,T-40,T)))
t=t.cut(C(4.1,SX,SY-34,T-5.5,T+4)).cut(C(4.9,SX,SY-34,T-5.5,T-3.5)).cut(B(SX-3.8,SX+3.8,SY-34,SY-15,T-1.4,T+4))      # 줄: 막힌 자리 + 걸림턱
t=t.cut(C(16.2,FX,FY,T-36,T+4)).cut(C(18.2,FX,FY,T-1.2,T+4)) if FX>=41 else t
# 위에서 끼우는 부품 하나: 플로트 통 + 물 구멍 + 막는 자리
ins=C(16,FX,FY,T-31,T-1.2).fuse(C(18,FX,FY,T-1.2,T)).cut(C(14.6,FX,FY,T-29.5,T-2.6)).cut(C(6,FX,FY,T-5,T+2)).cut(C(12,FX,FY,T-.6,T+2)).cut(C(6,FX,FY,T-33,T-29))
for a in range(4): ins=ins.cut(B(-4.5,4.5,8,30,T-29.5,T-5).rotate(V(0,0,0),V(0,0,1),45+90*a).moved(cq.Location(V(FX,FY,0))))
disc=C(13.8,FX,FY,T-29.4,T-19.4)      # 플로트 10 mm (밀도 0.45): 만수 신호 z 828 (13.9 mm 뜸) 뒤 z 831 에서 (16.8 mm) 뜨면 위 구멍을 막음
lid=C(41.6,LX,LY,T-3.8,T-.2).fuse(C(34.6,LX,LY,T-12,T-3).cut(C(32.6,LX,LY,T-16,T-3.5)))
lid=lid.cut(C(28,LX,LY,T-2,T+4).cut(B(LX-31,LX+31,LY-3.5,LY+3.5,T-6,T+5)))
cap=C(17.6,SX,SY,T-2.8,T-.2).fuse(C(14.4,SX,SY,T-10,T-2.8)).fuse(C(15.3,SX,SY,T-8,T-6.5)).fuse(B(SX-3.5,SX+3.5,SY-34,SY-15,T-1.2,T-.2)).fuse(C(3.9,SX,SY-34,T-5.3,T-.2)).fuse(C(4.6,SX,SY-34,T-5.3,T-3.9))
f0=[s for s in i(P+'step_d2_hp10/drawer.step').Solids()]; f0=min(f0,key=lambda s:s.Volume()); front=f0.cut(B(-5,160,-9,9,600,ZB))
f4=lambda q,w:cq.Workplane().add(q).edges('|Y and <Z').fillet(w).val()
ln=f4(B(30.2,138.8,1.5,33.8,806.2,835.5),4).cut(f4(B(31.4,137.6,0,32.6,807.4,840),2.8)).cut(front).cut(t)
low=B(0,200,0,600,600,LV); w=t.fuse(lid).fuse(cap).fuse(ins).fuse(disc)
water=inn.cut(w).intersect(low); water=max(water.Solids(),key=lambda s:s.Volume())
R=dict(body=t,front=front,lid=lid,cap=cap,float_insert=ins,float_disc=disc,grip_liner=ln)
if __name__=='__main__':
    for n,s in list(R.items())+[('water',water)]:
        q=s.BoundingBox(); print(n,s.isValid(),len(s.Solids()),round(s.Volume()/1e3,1),[round(k,1) for k in(q.xmin,q.xmax,q.ymin,q.ymax,q.zmin,q.zmax)])
        cq.exporters.export(cq.Workplane().add(s),f'tk2/tank_{n}.step'); cq.exporters.export(cq.Workplane().add(s),f'tk2/tank_{n}.stl',tolerance=.03,angularTolerance=.06)
    N=list(R)
    for a in range(len(N)):
        for b in range(a): 
            v=R[N[a]].intersect(R[N[b]]).Volume()
            if v>.05: print('겹침',N[a],N[b],round(v,1))
    import numpy as np
    from scipy.spatial import ConvexHull
    rho=dict(body=.905e-6,front=1.1e-6,float_insert=1.05e-6,lid=.95e-6,cap=1.1e-6,float_disc=.45e-6,grip_liner=1.05e-6)
    fl=t.fuse(front).intersect(B(-9,200,-9,600,ZB,ZB+.3)); pts=np.array([v.toTuple()[:2] for q in fl.Solids() for v in q.tessellate(.1)[0]]); H=ConvexHull(pts)
    for nm,k in(('가득',1),('반',.5),('빈',0)):
        W=water if k==1 else water.intersect(B(0,200,0,600,600,770)); A=[(s,rho[n]) for n,s in R.items()]+([(W,1e-6)] if k else [])
        M=sum(s.Volume()*r for s,r in A); c=np.array([sum(s.Volume()*r*getattr(s.Center(),q) for s,r in A)/M for q in 'xyz']); d=min(-(H.equations[:,:2]@c[:2]+H.equations[:,2]))
        print(nm,'물 L',round(W.Volume()/1e6*(k>0),2),'kg',round(M,2),'중심',c.round(1),'받침 안쪽',round(d,1),'넘어지는 각',round(np.degrees(np.arctan(d/(c[2]-ZB))),1))
