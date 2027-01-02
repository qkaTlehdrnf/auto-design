"""원가 깎기 안 C01: 물통 하우징을 앞으로 빼는 상자에서 위로 빼는 쟁반 + 작은 급수 다리로. 본 조립은 읽기만 함.
python3 build_tray.py -> parts/*.step·stl, parts_branch.json"""
import cadquery as cq, math, os, json
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('BASE', os.path.join(H,'..','..','hp10','out','parts'))   # BASE = 본 조립 사본 (01-02 05:23 UTC 판)
L=lambda n: cq.importers.importStep(os.path.join(D,n+'.step')).val()
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane().box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)).val()
def prism_y(pts,y0,y1): return cq.Workplane("XZ",origin=(0,y0,0)).polyline(pts).close().extrude(-(y1-y0)).val()
def prism_x(pts,x0,x1): return cq.Workplane("YZ",origin=(x0,0,0)).polyline(pts).close().extrude(x1-x0).val()
def zc(d,z0,z1,x,y): return cq.Workplane("XY",origin=(x,y,z0)).circle(d/2).extrude(z1-z0).val()
def yc(d,y0,y1,x,z): return cq.Workplane("XZ",origin=(x,y0,z)).circle(d/2).extrude(-(y1-y0)).val()
CX,CZ=300.0,538.0; K=math.tan(math.radians(0.45)); ZT=848.6
def prof(r,xl693,xr785,z0):           # 왼벽·오른 곧은 벽 0.45도 (위로 벌어짐), 드럼 쪽은 호
    xl=lambda z: xl693-(z-693.0)*K; xr=lambda z: xr785+(z-785.0)*K
    p=[(xl(z0),z0)]
    xa=CX-math.sqrt(r*r-(z0-CZ)**2); p.append((xa,z0))
    xe=xr785; ze=CZ+math.sqrt(r*r-(CX-xe)**2)
    for i in range(1,41):
        x=xa+(xe-xa)*i/40; p.append((x,CZ+math.sqrt(r*r-(CX-x)**2)))
    p+=[(xr(ZT+3),ZT+3),(xl(ZT+3),ZT+3)]
    return p
IN=prof(291.2,19.2,147.5,693.0); OUT=prof(289.2,17.2,149.5,691.0)
yr=lambda z,o: o+(z-795.0)*K
rear=lambda o: prism_x([(0,600),(0,900),(yr(900,o),900),(yr(600,o),600)],-5,200)     # 뒤벽 0.45도
tray=prism_y(OUT,62.0,600).intersect(rear(563.5)).cut(prism_y(IN,50.0,600).intersect(rear(561.5)))
# 앞 테와 나사 구멍 둘: 본 CAD 것을 그대로 (지붕 쪽은 위로 트임)
old=L('tank_housing')
fl=old.intersect(box(0,170,60.9,63.0,660,849)).cut(prism_y(IN,50,80))
tray=tray.fuse(fl)
# 앞 테 나사 자리: 옆으로 난 구멍 대신 아래로 트인 홈 (위아래로 빠지게), 클립 너트
tray=tray.cut(box(10.4,13.6,60,64,670,700)).cut(box(123.4,126.6,60,64,700,760))
# 넘침 골 둘·앞 가로 골·출구·끝막이 턱: overflow_groove 모양을 한 몸으로 (모두 위아래로 빠짐)
g=L('overflow_groove')
tray=tray.cut(box(18.5,53.5,58.0,372.0,660,696)).fuse(g)
tray=tray.fuse(prism_y(OUT,62,372).intersect(box(10,18.5,62,372,691,700)))
# 바깥 세로 갈비 (왼벽, 윗판 750 N 좌굴): 7 x 1.2, 간격 약 48; 아래로 갈수록 그대로, 위로 빠짐
for y in (82,130,178,226,274,342,390,438,486,534):
    tray=tray.fuse(prism_x([(y,700),(y,846.5),(y+1.2,846.5),(y+1.2,700)],9.0,17.6).cut(prism_y(IN,y-1,y+3)))
# 센서 다리가 꽂히는 왼벽 홈 (위로 트임, 아래 턱 z811.0 이 센서 높이 기준)
tray=tray.cut(box(10,20.5,302.5,325.5,811.0,860))
# 급수 다리가 내려앉는 뒤벽 홈
tray=tray.cut(box(74.9,113.1,558,566,836.0,860))
# 뒤 혀 둘: 뒤 칸막이 윗 턱 바로 밑 구멍 둘에 꽂힘 = 물통 7 kg 의 뒤쪽을 받음 (본 CAD 는 뒤 받침이 없음). 밑에 갈비 둘씩. 혀 위 벽은 곧게 (위 금형이 빠짐)
TX=((20.0,38.0),(118.0,136.0))
for a,b in TX:
    tray=tray.fuse(box(a,b,562.5,591.0,839.5,843.5))
    for x in (a+3,b-5): tray=tray.fuse(prism_x([(562.5,815),(562.5,840),(583.3,840),(583.3,836)],x,x+2))
    tray=tray.cut(box(a-0.5,b+0.5,563.75,600,843.5,860))
tray=tray.cut(prism_y(IN,64,600).intersect(rear(561.5)).intersect(box(0,200,372,600,693.0,900)))
tray=tray.cut(box(-5,170,50,70,ZT,860)).cut(box(-5,200,50,600,ZT,870)).clean()
# ---- 급수 다리
R=old.intersect(box(75.5,112.2,295.8,571,836,850))           # 본 CAD 의 급수 홈·둘레 턱·마개 갈비·뒤 꼭지 그대로
arm=box(21.0,144.5,293.0,337.0,845.6,847.6).cut(box(75.6,112.1,295.9,340,840,850))
for x0,x1 in ((144.5,149.2),): arm=arm.fuse(box(x0,x1,304.0,324.0,845.6,847.6))       # 벽 위 홈에 앉음
for y0 in (293.0,335.5): 
    for x0,x1 in ((21.0,75.6),(112.1,144.5)): arm=arm.fuse(box(x0,x1,y0,y0+1.5,845.6,848.6))
arm=arm.fuse(box(50,58,293,301,843.2,845.7))                   # 플로트 통 덜 돌림 막이 턱 (앞 끝에서 옮김)
# 딸깍 혀 (바닥 혀 대신): 물통 윗면 반달 골 뒤 가장자리에 걸림. 뿌리 y302, 끝 y336.5, 폭 6, 두께 2.5
arm=arm.cut(box(65.0,73.5,301.5,338,840,850)).fuse(box(66.3,72.3,300.5,336.5,845.1,847.6))
arm=arm.fuse(prism_x([(328.0,845.2),(330.5,841.0),(331.8,841.0),(335.5,845.2)],68.4,72.3))
arm=arm.fuse(box(64,65.0,300,337,845.6,848.6)).fuse(box(73.5,75.6,300,337,845.6,848.6))
# 홀 센서 다리: 위·왼쪽으로 트인 주머니 (센서 자리 x16.2~22.2 그대로), 밑이 왼벽 홈 턱 z811.0 에 앉음
leg=box(16.4,23.0,303.0,325.0,811.05,831.0)            # z831 위는 물통 홈 밖이라 x19.8 안의 기둥 둘만
for y0,y1 in ((303.0,307.0),(321.0,325.0)): leg=leg.fuse(box(16.4,19.8,y0,y1,830,847.6)).fuse(box(16.4,22.0,y0,y1,845.6,847.6))
br=R.fuse(arm).fuse(leg)
br=br.cut(box(0,22.2,307.0,321.0,812.3,860)).clean()      # 센서 주머니는 위까지 트임 (슬라이드 없음)
# 벽 위 홈 (다리 팔이 앉는 자리)
tray=tray.cut(box(0,17.0,50,600,847.5,860))      # 왼벽 바깥 모서리: 옆판 윗 턱과 0.7
tray=tray.cut(box(143,152,303.6,324.4,845.5,860)).cut(box(8,20.6,302.5,325.5,845.0,860)).clean()
def big(s,n):
    S=sorted(s.Solids(),key=lambda q:-q.Volume()); print(n,'solids',[round(q.Volume()) for q in S][:6]); return S[0]
tray=big(tray,'tray'); br=big(br,'bridge')
rb=L('rear_bulkhead')
for a,b in TX: rb=rb.cut(box(a-1,b+1,583,588,838.9,844.1))
rb=rb; rb=big(rb,'rear_bulkhead')
P={'tank_tray':(tray,'PP (북미 PP V-0) 사출, 위로 빼기, 슬라이드 0'),'fill_bridge':(br,'PP 사출, 슬라이드 1 (뒤 급수 꼭지)'),'rear_bulkhead':(rb,'본 CAD + 구멍 20 x 5.2 둘')}
J={}
for n,(s,m) in P.items():
    cq.exporters.export(cq.Workplane(s),os.path.join(H,'parts',n+'.step')); cq.exporters.export(cq.Workplane(s),os.path.join(H,'parts',n+'.stl'),tolerance=0.05,angularTolerance=0.1)
    b=s.BoundingBox(); J[n]=dict(material=m,volume_cm3=round(s.Volume()/1000,2),bbox=[round(v,1) for v in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],valid=s.isValid())
J['_removed']=['tank_housing','overflow_groove']; J['_kept']=['fill_channel_cover (다리에 접합)','overflow_manifold','hose_overflow','hose_fill','tank_full_hall','water_tank']
json.dump(J,open(os.path.join(H,'parts_branch.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(J,ensure_ascii=False,indent=1))
