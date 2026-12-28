# 끼우면 열림 마개 + 휘는 손가락: 6f 치수에 맞춘 CAD 와 끼우는 길 검사
import cadquery as cq,numpy as np
V=cq.Vector; D='/mnt/project-files/dryer24/design/step_tank/'; L_=lambda p:cq.importers.importStep(p).val()
B=lambda x0,x1,y0,y1,z0,z1:cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0)); C=lambda r,z0,z1:cq.Solid.makeCylinder(r,z1-z0,V(42,308,z0),V(0,0,1))
SEAT=838.5; HEAD=845.3; R=7.5
ins=L_(D+'cand_6f/tank_float_insert.step').cut(C(R,SEAT-1,850))
# 용수철 받침: 구멍 속 가로 다리 셋 + 축 안내
spider=C(3,SEAT,SEAT+1.4).cut(C(1.35,SEAT-1,850))
for a in (30,150,270): spider=spider.fuse(B(44,42+R+.4,307.4,308.6,SEAT,SEAT+1.4).rotate(V(42,308,0),V(42,308,1),a))
def valve(dz): return C(9,SEAT-1.5-dz,SEAT-dz).fuse(C(1.2,SEAT-dz-.1,HEAD-dz)).fuse(C(2.6,HEAD-1.2-dz,HEAD-dz))
def finger(tip,up=0):
    b=B(38,46,311,339,845.5,846.7); t=cq.Workplane('YZ',origin=(41.2,0,0)).polyline([(307,tip),(309,tip),(309+(846.7-tip)/np.tan(np.pi/6),846.7),(307-(846.7-tip)/np.tan(np.pi/6),846.7)]).close().extrude(1.6).val()
    return b.fuse(t).fuse(B(38,46,303,311,845.5,846.7)).moved(cq.Location(V(0,0,up)))
body=L_(D+'cand_6f/tank_body.step'); top=body.intersect(B(20,146,0,561,841,850)).fuse(ins.intersect(B(0,99,250,350,841,850)))
fl=L_(D+'tank_float_disc.step'); lift=14.8; f=fl.moved(cq.Location(V(0,0,lift))); fc=f.cut(C(10,f.BoundingBox().zmax-4,860)); capb=L_(D+'tank_float_capsule.step').moved(cq.Location(V(0,0,lift)))
iv=lambda a,b:round(a.intersect(b).Volume(),2)
print('플로트 윗면 (신호 때)',round(f.BoundingBox().zmax,2))
for dz in (2.0,2.8,3.3): print('열림',dz,'마개-플로트 (지금)',iv(valve(dz),f),'(판 것)',iv(valve(dz),fc),'마개-플로트 통',iv(valve(dz),ins),'마개-다리',iv(valve(dz),spider),'넓이',round(2*np.pi*R*dz,0))
print('다리-통',iv(spider,ins),'플로트 부피 cc',round(fl.Volume()/1e3,2),round(fc.Volume()/1e3,2),'자석 껍질-판 자리',iv(capb,C(10,f.BoundingBox().zmax-4,860)))
print('구멍 남은 넓이',round(np.pi*R*R-sum(q.Area() for q in spider.fuse(valve(0)).intersect(C(R,SEAT+.6,SEAT+.8)).faces('>Z')) if hasattr(spider,'faces') else 0,0))
# 끼우는 길: 손가락이 통 위를 지날 때 얼마나 올라가야 하는지
P=np.arange(-300,260,1.)
h=valve(0); T=top.fuse(h); prev=None
def ride(tip):
    out=[]
    for d in np.arange(-34,34.1,1.):
        F=finger(tip).intersect(B(41,43,280,340,840,850)).moved(cq.Location(V(0,d,0))); lo,hi=0,4.
        if T.intersect(F).Volume()<1e-4: out.append((d,0));continue
        for _ in range(6):
            m=(lo+hi)/2
            if T.intersect(F.moved(cq.Location(V(0,0,m)))).Volume()>1e-4: lo=m
            else: hi=m
        out.append((d,round(hi,2)))
    return out
for tip in (842.5,):
    r=ride(tip); print('손가락 올라감 (마개 안 눌림, 통 기준 손가락 자리 y-308: mm)',r)
