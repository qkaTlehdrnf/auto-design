import cadquery as cq,math
D='/mnt/project-files/dryer24/hp10/out/parts/'
for n in('drum_belt','drum_roller_1','roller_bracket_1','rear_bulkhead','lifter_1','drum_lifter_1'):
    try: b=cq.importers.importStep(D+n+'.step').val().BoundingBox();print(n,[round(v) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]); 
    except Exception as e: print(n,'-')
    if n=='drum_belt': yb=(b.ymin+b.ymax)/2
yf,yr=103,535
# 벨트: T0 268 N 가장 센 쪽, 모터쪽 두 줄 합 = 536 N, 방향 드럼->모터
ux,uz=225,-413;L=math.hypot(ux,uz);ux/=L;uz/=L
for nm,W,B in(('젖은 빨래',(25+9)*9.81,536),('빈 드럼',9*9.81,414)):
    fr=(yb-yf)/(yr-yf);X=B*ux*fr;Z=-B*uz*fr+W*.5
    for a in(35,40,45,50):
        s,c=math.sin(math.radians(a)),math.cos(math.radians(a))
        R=(Z/c+X/s)/2;Lh=(Z/c-X/s)/2
        print(nm,'뒤 롤러각',a,'오른',round(R),'왼',round(Lh),'N  외팔 31mm M8 축 응력',round(R*31*32/math.pi/8**3),'MPa')
