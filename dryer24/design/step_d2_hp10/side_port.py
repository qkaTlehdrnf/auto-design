"""오른 옆판 점검 구멍 (흡입관 틈 재기) 의 눌림 자리와 덮개. python side_port.py → side_port_cover.step, side_port_panel_patch.step
구멍 (y147, z383) 는 01-01 확정. 바뀌면 HY, HZ 만 고칠 것"""
import cadquery as cq,os,math
D=os.path.dirname(os.path.abspath(__file__))+'/'; V=cq.Vector; HY,HZ,PITCH=147.,383.,20.; SZ=HZ-PITCH; C=(HZ+SZ)/2
DEP=3.0; T=.8; X0=600.
def cap(w,l,x0,h,taper=0):      # 세로 캡슐, 바깥에서 안쪽 (-x) 으로
    return cq.Workplane('YZ',origin=(x0,HY,C)).slot2D(l,w,90).extrude(-h,taper=taper).val()
cyl=lambda r,x0,x1,z:cq.Solid.makeCylinder(r,x0-x1,V(x0,HY,z),V(-1,0,0))
# 눌림: 입구 26 x 46, 바닥 20 x 40, 깊이 3, 옆면 45도
A=math.degrees(math.atan(3/3.0)); out=cap(26,46,X0,DEP,A); inn=cap(26,46,X0-T,DEP,A)
plate=cq.Solid.makeBox(T,70,90,V(X0-T,HY-35,C-45)); patch=plate.fuse(inn).cut(out)      # 굽힘 R1.0 은 아래에서
patch=patch.cut(cyl(5,X0,X0-8,HZ)).cut(cyl(2.25,X0,X0-8,SZ)).clean()
nut=cyl(6.5,X0-DEP-T,X0-DEP-T-4.,SZ).cut(cyl(1.65,X0,X0-9,SZ))      # 안쪽 돌기 용접 너트 M4 자리 (둘레 Ø13 까지)
f=X0-DEP; cover=cap(18.2,38.2,f+T,T).cut(cyl(2.25,f+T,f,SZ))
W=4.4      # 혀: 구멍 위 가장자리 뒤에 걸림
cover=cover.fuse(cq.Solid.makeBox(2.2,W,T,V(f-2.1,HY-W/2,HZ+3.6)),cq.Solid.makeBox(T,W,3.0,V(f-2.1,HY-W/2,HZ+3.6))).clean()
head=cyl(4.5,f+T+2.0,f+T,SZ)
def rounded(p):     # 굽힘 R1.0: 겉면 쪽 두 둘레 (입구, 바닥). 뒤쪽 R 은 생산기술 금형에서
    for X in(X0,X0-DEP):
        e=[q for q in p.Edges() if abs(q.BoundingBox().xmax-X)<.02 and abs(q.BoundingBox().xmin-X)<.02 and abs(q.Center().y-HY)<14 and abs(q.Center().z-C)<24 and not(q.geomType()=='CIRCLE' and q.radius()<6)]
        try: r=p.fillet(1.0,e); p=r if r.isValid() else p; print('굽힘 R1.0',X,len(e),r.isValid())
        except Exception as x: print('굽힘 R 못 넣음',X,len(e),[q.geomType() for q in e])
    return p
if __name__=='__main__':
    patch=rounded(patch)
    print('덩어리',len(patch.Solids()),len(cover.Solids()),'겹침',round(patch.intersect(cover).Volume(),3),'틈',round(patch.distance(cover),3))
    print('머리 앞 끝 x',round(head.BoundingBox().xmax,2),'눌림 안쪽 끝 x',round(patch.BoundingBox().xmin,2),'덮개 무게 g',round(cover.Volume()*7.85e-3,1))
    for a in(0,30):
        for d in((0,1),(0,-1),(1,0),(-1,0)):
            r=cq.Solid.makeCylinder(3,120,V(X0+60*math.cos(math.radians(a)),HY+d[0]*0,HZ),V(-1,0,0))
            r=cq.Solid.makeCylinder(3,120,V(f-T/2,HY,HZ)+V(math.cos(math.radians(a)),d[0]*math.sin(math.radians(a)),d[1]*math.sin(math.radians(a)))*60,V(math.cos(math.radians(a)),d[0]*math.sin(math.radians(a)),d[1]*math.sin(math.radians(a)))*-1)
            print('막대 Ø6',a,'도',d,'닿음',round(r.intersect(patch).Volume(),2))
            if a==0: break
    k=nut.BoundingBox(); print('너트 자리가 덮개 안',k.zmin>cover.BoundingBox().zmin and k.ymin>cover.BoundingBox().ymin,'구멍 가장자리까지',round(HZ-5-k.zmax,1),'평평한 바닥 안',k.ylen<18)
    # 끼우기: 덮개 아래를 20도 들고 혀부터
    cq.exporters.export(cq.Workplane().add(cover),D+'side_port_cover.step'); cq.exporters.export(cq.Workplane().add(patch),D+'side_port_panel_patch.step')
    for n,s in(('patch',patch),('cover',cover),('head',head)): cq.exporters.export(cq.Workplane().add(s),os.path.expanduser(f'~/work/sp_{n}.stl'),tolerance=.02,angularTolerance=.05)
