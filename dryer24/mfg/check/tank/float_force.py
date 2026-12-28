# 플로트 부력과 자석이 윗판 (강판) 에 끌리는 힘. 거울 자석 모형 (자석 10x8x6, 위아래 자화), 정적, 마찰 없음
import cadquery as cq,numpy as np,sys
D='/mnt/project-files/dryer24/design/step_tank/'; L=lambda n:cq.importers.importStep(D+n+'.step').val()
f,c,m=L('tank_float_disc'),L('tank_float_capsule'),L('tank_float_magnet'); z0=f.BoundingBox().zmin; mz=m.Center().z; mx=m.Center().x
C=lambda r,a,b:cq.Solid.makeCylinder(r,b-a,cq.Vector(42,308,a))
hull=lambda foam:foam.fuse(c).fuse(m)
def curve(rec):
    foam=f.cut(C(9.6,z0+15-4.4,z0+20)) if rec else f
    W=(foam.Volume()*.36e-3+c.Volume()*.9e-3+m.Volume()*7.5e-3)   # gf
    H=hull(foam); hs=np.arange(0,15.01,.25); vol=np.array([0]+[H.intersect(cq.Solid.makeBox(60,60,h,cq.Vector(12,278,z0))).Volume()/1e3 for h in hs[1:]])
    return W,hs,vol
def Fz(d,Br=1.2):   # 위로 끌리는 힘 gf, d = 자석 가운데에서 강판까지 mm
    mm=Br*4.8e-7/(4e-7*np.pi); return 3*4e-7*np.pi*mm**2/(32*np.pi*(d*1e-3)**4)/9.81e-3
for rec in (0,1):
    W,hs,v=curve(rec); print('판 것' if rec else '지금 6f','무게 g',round(W,2),'다 잠긴 부피 cc',round(v[-1],2),'순 부력 gf',round(v[-1]-W,2),'mN',round((v[-1]-W)*9.81,1))
    for tag,on in(('자석 힘 없음',0),('강판 윗판 849.2',1)):
        out=[]
        for lift in(0,5,10,12,14,14.8,16,17,17.9):
            F=on*Fz(849.2-mz-lift); need=W-F
            out.append((lift,round(F,2),round(z0+lift+np.interp(need,v,hs),1) if need<v[-1] else None))
        print('  ',tag,'(뜬 높이 mm, 위로 당김 gf, 그때 물 높이 z)',out)
d=mx-0.7; print('옆판 당김 mN (옆으로)',round(3*4e-7*np.pi*(1.2*4.8e-7/(4e-7*np.pi))**2/(64*np.pi*(d*1e-3)**4)*1e3,1),'거리',round(d,1),'신호 때 자석 z',round(mz+14.8,1))
