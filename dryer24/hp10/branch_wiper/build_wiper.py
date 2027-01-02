# 가지: 보풀 필터 자동 청소 "도는 망 + 보풀 통" 첫 그림 (2027-01-02). 본 조립체 (out/parts) 는 읽기만.
# 보풀은 필터 뒤 망의 드럼 쪽 면 (y79.5) 에 붙음 -> 그 망을 고리로 돌려 앞 통으로 나르고, 앞 줄 오른쪽 끝에서 고무 날로 떼어 냄.
import cadquery as cq, math, json, os
V=cq.Vector; H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get("MAIN_PARTS",H+"/../out/parts/")
def box(x0,x1,y0,y1,z0,z1): return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(r,x,y,z0,z1): return cq.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
def U(*s):
    a=s[0]
    for b in s[1:]: a=a.fuse(b)
    return a
def stad(r,z0,z1): return U(box(XL,XR,YC-r,YC+r,z0,z1),cyl(r,XL,YC,z0,z1),cyl(r,XR,YC,z0,z1))
XL,XR,YC,R=172.0,428.0,61.5,17.0   # 롤러 축, 반지름
ZB0,ZB1=262.0,321.0                # 망 띠 아래·위
N={}; WX=168
# 망 띠: 뒤 줄 바깥 y79.0, 앞 줄 바깥 y44.0
N["mesh_belt"]=(stad(R+.5,ZB0,ZB1).cut(stad(R,ZB0-1,ZB1+1)),"SUS304 평직 철망 (눈 174 µm, 선 0.08 mm, 100 메시, 열린 넓이 47 %) 한 바퀴 620 x 폭 59 mm 고리, 핀 이음 한 곳 (고객이 손으로 교체). 대신할 안: PET 눈 180 µm, 46 %, 도전 실")
N["roller_idle"]=(U(cyl(R-.05,XL,YC,ZB0,ZB1).cut(cyl(R-2,XL,YC,ZB0+2,ZB1-2)),cyl(2,XL,YC,256.5,325.5)),"POM 롤러 (왼쪽, 장력 스프링 자리)")
N["roller_drive"]=(U(cyl(R-.05,XR,YC,ZB0,ZB1).cut(cyl(R-2,XR,YC,ZB0+2,ZB1-2)),cyl(2,XR,YC,256.5,322),cyl(18.3,XR,YC,323,328.5),cyl(4,XR,YC,321,323)),"POM + 고무 롤러 (오른쪽, 톱니바퀴 한 몸)")
for k,x in (("roller_idle",XL),("roller_drive",XR)):   # 롤러도 바람이 지나게 창 8개
    r=N[k][0]
    for a in range(4): r=r.cut(cq.Solid.makeBox(40,8,50,V(x-20,YC-4,267)).rotate(V(x,YC,0),V(x,YC,1),22.5+45*a).cut(cyl(3,x,YC,260,325)))
    o=cyl(14.6,x,YC,261,265).cut(cyl(4,x,YC,261,265))
    for a in range(3): o=o.cut(cq.Solid.makeBox(15,3,6,V(x,YC-1.5,260)).rotate(V(x,YC,0),V(x,YC,1),90+120*a))
    N[k]=(r.cut(o),N[k][1]+", 옆 창 8개, 아래 원판은 살 3개")
# 3판: 왼쪽 롤러에 자석 (망이 걸려 있고 움직일 때만 돎 -> 본 조립체의 lint_hall_sensor 가 셈)
ang=math.degrees(math.atan2(76-YC,149.8-XL))
def rad(s): return s.rotate(V(0,0,0),V(0,0,1),ang).moved(cq.Location(V(XL,YC,297.5)))
def rc(r,a,b): return cq.Solid.makeCylinder(r,b-a,V(a,0,0),V(1,0,0))
mg=rad(rc(2.5,12.4,16.4)); boss=rad(rc(4,11.4,18)).intersect(cyl(R-.05,XL,YC,290,305))
N["roller_idle"]=(N["roller_idle"][0].fuse(boss).cut(mg),"도전 (탄소) POM 롤러, 스테인리스 축, 장력 스프링 자리, 옆 창 8개")
N["idler_magnet"]=(mg,"네오디뮴 자석 Ø5x4 (왼쪽 롤러에 완전히 감쌈)")
# 틀 (3판): 위아래 모두 롤러까지 덮는 고리 꼴, 펠트 줄이 망 가장자리와 롤러 원판에 닿아 새는 틈을 막음
cage=stad(R+1.8,256,261.4).cut(stad(R-2.4,255,262))
for x in (XL,XR): cage=U(cage,box(x-2,x+2,YC-15.5,YC+15.5,256,259.5),cyl(4,x,YC,256,261.4)).cut(cyl(2.1,x,YC,256.4,262))
top=stad(R+1.2,321.6,322.6).cut(cyl(2.2,XL,YC,321,326)).cut(cyl(4.3,XR,YC,321,326))
top=U(top,box(190,404,YC-R+1,YC+R-1,322.5,325))
cage=U(cage,top)
for z0,z1 in ((261.3,265),(318,321.7)):   # 망 안쪽 턱: 망을 0.3 밀어 늘 닿음
    cage=U(cage,box(192,408,77,78.5,z0,z1),box(192,408,44.5,46,z0,z1))
for x in range(200,405,17): cage=U(cage,box(x-.8,x+.8,74.3,78.5,258.5,323))
for x in (200,302,404): cage=U(cage,box(x-.8,x+.8,44.5,50,258.5,323))
N["belt_cage"]=(cage,"PP-GF V-0 틀 (뒤 줄 받침 살 13개, 아래로 바람 통과)")
N["felt_top"]=(stad(R+1.2,321,321.6).cut(cyl(8,XR,YC,320,323)).cut(stad(R-2.4,320,322)),"PET 펠트 줄 (망 위 가장자리·롤러 윗판에 닿음)")
N["felt_bottom"]=(stad(R+1.8,261.4,262).cut(stad(R-2.4,261,263)),"PET 펠트 줄 (망 아래 가장자리·롤러 테에 닿음)")
cage=cage.cut(N["felt_top"][0]).cut(N["felt_bottom"][0]); N["belt_cage"]=(cage,N["belt_cage"][1])
N["cage_seal"]=(stad(R+1.8,255.5,256).cut(stad(R-2.4,255,257)),"EPDM 스펀지 (틀 ~ 하우징 바닥, 눌린 두께 0.5)")
# 하우징: 앞 벽을 y40 까지 내밀고 통 쪽 창
h=cq.importers.importStep(D+"lint_housing.step").val()
h=h.cut(box(152.5,447.5,61,64.01,251,331)).cut(box(149,451,61.4,64.1,251,254.01))
ext=box(150,450,40,64,252,333).cut(box(152.5,447.5,42,64.1,254.5,330.5))
ext=ext.cut(box(152.5,447.5,61.5,64.1,251,256)).cut(box(182,424,39,43,261,324))   # 바람 내려가는 곳, 통 쪽 창
GX,GY=458.0,38.0; r1=18.3; dist=math.hypot(GX-XR,GY-YC); r2=dist-r1
pocket=cyl(r2+2.3,GX,GY,320.5,332).cut(box(430,490,59.6,80,300,340))
pin=U(cyl(r2+.9,GX,GY,322,330.5)).cut(box(430,490,58.9,80,300,340))
h=U(h,ext,pocket).cut(pin).cut(cyl(2.2,GX,GY,319,323))
# 지붕: 드럼 쪽으로 기울인 덮개 (그 위에 보풀이 안 쌓이게)
cap=cq.Workplane("YZ",origin=(152.5,0,0)).polyline([(64,345),(64,342.5),(80.2,330),(81.5,330),(81.5,332)]).close().extrude(295).val()
h=U(h,cap); N["lint_housing"]=(h,"PP (북미 V-0) 하우징, 앞으로 21 mm 내밈 + 톱니 방 + 기운 지붕")
# 새는 길 막기: 하우징 바닥판 (바람 구멍만 엶), 모듈 윗판 구멍을 앞으로 y45 까지 넓힘
fl=box(152.5,447.5,42,86,252,255.5).cut(stad(R-2.4,251,256))
h=h.cut(box(152.5,447.5,42,83,251.9,255.5)).fuse(fl.cut(box(152.5,447.5,83.5,86,252,255.5)))
mu=cq.importers.importStep(D+"hp_module_upper.step").val()
mu=mu.cut(box(152.5,447.5,45,62.01,245,253)).fuse(box(150,450,42,45,246.5,252))
N["hp_module_upper"]=(mu,"PP (본 부품 그대로 + 바람 구멍 앞 가장자리 y62 -> y45)")
# 떼는 날: 앞 줄 오른쪽 끝, 하우징 창 가장자리에 끼움
N["peel_blade"]=(cq.Workplane("XY",origin=(0,0,262)).polyline([(424,40.5),(428,42),(427,43.95),(420,43.95),(421,42.6)]).close().extrude(58).val(),"정전기 분산 TPE·실리콘 날 (망에 가볍게 닿음)")
h=h.cut(stad(19.1,255,329.5)).cut(N['peel_blade'][0]); N['lint_housing']=(h.clean(),N['lint_housing'][1])   # 도는 부품 둘레 1 이상, 날 끼우는 홈
# 통 (4판, 디자인 01-02): 속 모서리 R8, 기울기 3도, 아래 턱 8, 손잡이는 뒤쪽 (y32.5) 으로 옮겨 빼면 눕음, 창은 윗면 왼쪽
def tray(x0,x1,z0,z1,y1,dep,r):   # 열린 면 y1 에서 앞으로 dep
    w=cq.Workplane("XZ",origin=((x0+x1)/2,y1,(z0+z1)/2)).rect(x1-x0,z1-z0).extrude(dep,taper=3).edges("not(<Y or >Y)").fillet(r)
    return w.faces("<Y").edges().fillet(r).val()
outer=tray(160,434,257,329,39,32,9.6); cav=tray(161.6,432.4,258.6,327.4,39,30.4,8)
def block(x0,x1,y0,y1,z0,z1,e=0): return box(x0-e,x1+e,y0-e,y1+e,z0-e,z1+e)
b=outer.cut(cav)
rim=box(160,434,37.4,39,257,329).cut(box(182,424,37,40,261,324)).intersect(outer)   # 좌우 턱 (왼 20, 오른 8) 과 실 닿는 면
lip=cq.Workplane("YZ",origin=(161,0,0)).polyline([(38.9,258),(37.5,258),(32.4,266),(33.8,266.6),(38.9,260)]).close().extrude(272).val().intersect(outer)
RX0,RX1,RY0,RY1,RZ=260,340,10,33,313      # 손가락 자리
rec=block(RX0,RX1,RY0,RY1,RZ,328,1.6).intersect(outer)
b=U(b,rim,lip,rec).cut(box(RX0,RX1,RY0,RY1,RZ,340))
b=U(b,box(254.5,260,30,35,327.5,338),box(340,345.5,30,35,327.5,338),box(254.5,345.5,30,35,333,338))
b=b.cut(cyl(1.2,160.1,20,304,314)).cut(cyl(1.2,433.7,20,304,314))   # 딸깍 홈
inner=cav.cut(rec).cut(lip).Volume()/1e6
N["lint_bin"]=(b,"PP V-0 먹색 통 %.2f L, 손잡이 막대 (#B9B2A8), 윗면 왼쪽 창"%inner)
seal=box(173,433,39,40,257.5,328.5).cut(box(182,424,38,41,261,324))
N["bin_seal"]=(seal,"EPDM 스펀지 테 (눌린 두께 1)")
# 구동: 무브러시 스테핑 기어 모터, 바람길 밖
N["drive_gear"]=(U(cyl(r2-.2,GX,GY,323,328.5),cyl(2,GX,GY,314,323)),"POM 톱니바퀴 (지름은 맞물림 원)")
N["drive_motor"]=(cyl(14,466,GY,295,314),"무브러시 24 V 스테핑 기어 모터 Ø28x19 (바람길 밖)")
# 2판 (2027-01-02): 축 실, 센서 둘 (모두 바람길 밖, 홀 소자)
h=N["lint_housing"][0]
h=h.fuse(cyl(6.5,GX,GY,316,320.6)).cut(cyl(5,GX,GY,315.9,319)).cut(cyl(2.2,GX,GY,318,323)); N["lint_housing"]=(h,N["lint_housing"][1]+", 축 실 자리")
N["shaft_seal"]=(cyl(5,GX,GY,316,319).cut(cyl(2,GX,GY,315,320)),"FKM·실리콘 입술 실 Ø4/Ø10x3 (모터와 톱니 방 사이)")
b=N["lint_bin"][0].fuse(box(160,166.4,28.5,38,288.5,303.5).intersect(outer)); m=box(162.6,164.6,30,37,290,302)
N["lint_bin"]=(b.cut(m),N["lint_bin"][1]); N["bin_magnet"]=(m,"페라이트 자석 2x7x12 (통 왼쪽 벽에 완전히 감쌈)")
N["bin_hall"]=(box(152,158,29,40,289,303),"수지 봉지 홀 스위치: 통 있음 (하우징 앞 벽에 붙음, 자석까지 4)")
# 3판: 들여다보는 작은 창, 망 접지 (망 -> 도전 롤러 -> 축 -> 판 스프링 -> 강판 칸막이)
w=box(WX,WX+40,14,32,327.4,329); lb=N["lint_bin"]; N["lint_bin"]=(lb[0].cut(w),lb[1]); N["bin_window"]=(w,"투명 PC V-0 창 40x18 (윗면 왼쪽)")
g=U(box(138,178,58,65,325.5,325.9),box(138,146,61,61.4,318.8,325.9)).cut(box(138,146,61.4,66,325,326)).cut(box(137,148.3,57,61.05,325,326))
N["ground_strip"]=(g,"스테인리스 판 스프링 0.4 (롤러 축 끝 ~ front_bulkhead, 나사 자리 x138~146)")
h,mt=N["lint_housing"]; N["lint_housing"]=(h.cut(box(149,153,57.8,65.2,325.3,326.1)),mt)
sh=None
for x0 in (186,394):
    q=U(box(x0,x0+20,5.2,41,254.2,256.9),cq.Workplane("YZ",origin=(x0,0,0)).polyline([(5.2,256),(7.0+.25,256),(7.3,258.5),(6.0,266),(5.2,266)]).close().extrude(20).val().cut(tray(159.9,434.1,256.9,329.1,39.1,32.2,9.6)))
    sh=q if sh is None else U(sh,q)
for x0,x1,cx in ((157.2,158.7,159.3),(435,436.5,434.5)):
    sh=U(sh,box(x0,x1,15,41,304.5,313.5),cyl(1,cx,20,305,313))
N["lint_housing"]=(N["lint_housing"][0].fuse(sh.cut(N["lint_bin"][0])),N["lint_housing"][1]+", 통 받침 둘, 딸깍 팔 둘")
RHO=dict(roller_idle=1.45,roller_drive=1.41,idler_magnet=7.5,belt_cage=1.13,felt_top=.2,felt_bottom=.2,cage_seal=.15,lint_housing=1.0,hp_module_upper=1.0,peel_blade=1.15,lint_bin=1.0,bin_seal=.15,drive_gear=1.41,shaft_seal=1.2,bin_magnet=4.9,bin_hall=1.5,bin_window=1.2,ground_strip=7.9)
def mass(k,v): return 13.1 if k=="mesh_belt" else None if k=="drive_motor" else round(v*RHO[k]/1000,1)
out={}
for k,(s,m) in N.items():
    s=s.clean(); cq.exporters.export(cq.Workplane(s),f"{H}/parts/{k}.step"); cq.exporters.export(cq.Workplane(s),f"{H}/parts/{k}.stl",tolerance=.1)
    bb=s.BoundingBox(); out[k]=dict(mat=m,vol_mm3=round(s.Volume()),solids=len(s.Solids()),mass_g=mass(k,s.Volume()),bbox=[round(v,1) for v in (bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)])
json.dump(out,open(H+"/parts_branch.json","w"),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,v["vol_mm3"],v["solids"],v["bbox"])
print("통 속 L",inner)
