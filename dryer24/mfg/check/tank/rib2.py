# 덜 끼운 거리별 마개 열림: 실제 CAD (design/step_tank 의 갈비·마개) 와 평평한 자리를 앞으로 늘린 갈비
import cadquery as cq, math
V=cq.Vector; D='/mnt/project-files/dryer24/design/step_tank/'
val=cq.importers.importStep(D+'tank_inlet_valve.step').val(); r0=cq.importers.importStep(D+'housing_rib.step').val()
XC,YC=80,308
def rib(ext,ang):
    if (ext,ang)==(0,45): return r0  # 디자인 갈비 (45도, z845.7 에서 끝남)
    t=math.tan(math.radians(ang)); h=3.7  # 비탈을 홈 천장까지 이음
    return cq.Workplane('YZ',origin=(XC-1.5,0,0)).polyline([(YC-2.5-ext-h/t,843+h),(YC-2.5-ext,843),(YC+2.5,843),(YC+2.5+h/.8391,843+h)]).close().extrude(3).val()
def lift(r,d,dz):   # dz: 갈비-머리 높이 오차 (+ 면 덜 열림)
    lo,hi=0,3.6; r=r.moved(cq.Location(V(0,d,dz)))
    if r.intersect(val).Volume()<1e-5: return 0
    for _ in range(9):
        q=(lo+hi)/2
        if r.intersect(val.moved(cq.Location(V(0,0,-q)))).Volume()>1e-5: lo=q
        else: hi=q
    return hi
A=lambda l:math.pi*15*l
for ext,ang in((0,45),(0.001,45),(1,45),(1.5,45),(2,40),(2,45)):
    r=rib(ext,ang); print(f'== 앞으로 {ext} mm, 앞 비탈 {ang}도')
    for n,dz,dy in(('보통',0,0),('나쁜 높이',.7,0),('나쁜 높이 + 앞뒤 0.9',.7,.9)):
        print(n,{d:round(A(lift(r,d+dy,dz))) for d in(0,3,4,5,6,7,8)},end=' ')
        lo,hi=0,14
        for _ in range(8):
            q=(lo+hi)/2
            if A(lift(r,q+dy,dz))>=80: lo=q
            else: hi=q
        print('80 mm2 까지',round(lo,1))
    for n,dz,dy in(('보통',0,0),('늦은 쪽 높이',-.7,0),('늦은 쪽 + 앞뒤 0.9',-.7,-.9)):
        lo,hi=4,16
        for _ in range(8):
            q=(lo+hi)/2
            if lift(r,q+dy,dz)>.03: lo=q
            else: hi=q
        print('  닫힘',n,round(hi,1),end=' ')
    print()
print('--- 축이 끼이지 않는 조건: 내리는 힘 V/F 가 안내 마찰 mu(1+2h/g) 보다 커야 함 (h: 안내 위 끝에서 닿는 곳)')
for g,zt in((1.4,839.9),(5.2,839.9),(8,839.9)):
    for ang in(40,45,50):
        T=math.tan(math.radians(ang)); print('안내 길이',g,'비탈',ang,{m:round((1-m*T)/(T+m)/(m*(1+2*(845.7-zt)/g)),2) for m in(.1,.15,.2,.25,.3)})
body=cq.importers.importStep(D+'tank_body.step').val(); ins=cq.importers.importStep(D+'tank_float_insert.step').val()
cup=cq.Solid.makeCylinder(5.3,838.5-826.9,V(XC,YC,826.9)); print('깊은 안내+컵 자리 (Ø10.6, z826.9~838.5) 겹침: 몸체',round(cup.intersect(body).Volume(),2),'플로트 통',round(cup.intersect(ins).Volume(),2),'거리',round(cup.distance(ins),1))
