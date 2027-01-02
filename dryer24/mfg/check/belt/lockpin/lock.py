"""뒤 고리 판 (cradle, 흔들림) 과 기둥 앞벽 (고정) 이 -14.5, 0, +14.5 도에서 함께 덮는 자리와 공구 길"""
import cadquery as cq,glob,os,math
D='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector
L=lambda n:cq.importers.importStep(D+n+'.step').val()
C=L('drum_motor_cradle');P=L('motor_swing_post');M=L('drum_motor')
H=(575,140)
cyl=lambda x,z,r,a,b:cq.Solid.makeCylinder(r,b-a,V(x,a,z),V(0,1,0))
O={}
for f in glob.glob(D+'*.step'):
    n=os.path.basename(f)[:-5]
    if 'scr' in n or n in('drum_shell',): continue
    s=cq.importers.importStep(f).val();b=s.BoundingBox()
    if b.xmax>500 and b.xmin<600 and b.zmax>40 and b.zmin<200 and b.ymax>380 and b.ymin<640: O[n]=s
mov=['drum_motor','motor_swing_plate','drum_motor_cradle','drum_motor_pulley','motor_earth_bracket','motor_earth_spring']
for a in(-14.5,0,14.5):
    for sg in(1,):
        # 양의 각 = 앞에서 보아 반시계 = 모터 아래로. 모터는 경첩 왼쪽.
        rot=lambda s:s.rotate(V(H[0],0,H[1]),V(H[0],1,H[1]),-a*sg)
        c=rot(C);m=c.BoundingBox()
        print('각',a,'모터 중심 z',round(rot(M).Center().z,1))
        ok=[]
        for x in range(524,592,3):
            for z in range(40,170,3):
                if math.hypot(x-H[0],z-H[1])<15: continue
                v=cyl(x,z,5.5,512,515);w=cyl(x,z,5.5,515,518.2)
                if c.intersect(v).Volume()>.97*v.Volume() and P.intersect(w).Volume()>.85*w.Volume():
                    # 길: 앞 (y<512) 과 뒤 (y>518.2)
                    r={}
                    for nm,t in(('앞',cyl(x,z,5,440,511.5)),('뒤',cyl(x,z,5,519,640))):
                        r[nm]=[k for k,s in O.items() if k not in('drum_motor_cradle','motor_swing_post') and t.distance(rot(s) if k in mov else s)<.3]
                    ok.append((x,z,round(math.hypot(x-H[0],z-H[1])),r))
        for q in ok: print('  ',q)
