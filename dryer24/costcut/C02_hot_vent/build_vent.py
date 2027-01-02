"""원가 깎기 안 C02: 보조 응축기 묶음을 없애고, 더운 방에서만 여는 작은 공기 창 (한 축 두 날개) 을 둠. 본 조립은 읽기만 함.
BASE=본 조립 parts 사본 python3 build_vent.py"""
import cadquery as cq, math, os, json
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('BASE',os.path.join(H,'..','..','hp10','out','parts'))
L=lambda n: cq.importers.importStep(os.path.join(D,n+'.step')).val()
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane().box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0)).val()
def yc(d,y0,y1,x,z): return cq.Workplane("XZ",origin=(x,y0,z)).circle(d/2).extrude(-(y1-y0)).val()
def pipe(pts,do,di):
    def one(d):
        s=None
        for a,b in zip(pts,pts[1:]):
            a=cq.Vector(*a); b=cq.Vector(*b); v=b-a
            c=cq.Solid.makeCylinder(d/2,v.Length,a,v)
            s=c if s is None else s.fuse(c)
        for p in pts[1:-1]: s=s.fuse(cq.Solid.makeSphere(d/2,cq.Vector(*p),cq.Vector(0,0,1),-90,90,360))
        return s
    return one(do).cut(one(di))
SX,SZ=482.0,218.0                      # 축 (y 방향)
# 날개 자리 안 치수: y 34 x z 24. N = 모듈 오른벽 (빨아들이는 쪽, 응축기 뒤), P = 송풍기 출구 확산부 (밀어내는 쪽)
NY=(489.0,523.0); PY=(596.0,630.0); ZI=(206.0,230.0); T=2.0
# ---- 송풍기 집: 오른 비탈 벽에 나가는 구멍 + 바깥 턱 (통이 밀려 들어감)
def wall_x(z): return 363.9+(z-148.0)*(443.0-363.0)/(250.0-148.0)      # 비탈 벽 바깥 (확산부 오른쪽)
frh=L('fan_housing_rear'); flo=L('hp_module_lower'); rp=L('rear_panel')
win=box(330,470,PY[0],PY[1],ZI[0],ZI[1])
frh=frh.cut(win)
# ---- 통 (아래 반 + 위 반, 갈림면 z218; 그림은 한 덩이 두 개)
body=box(455.5,509.0,NY[0]-T,NY[1]+T,ZI[0]-T,ZI[1]+T).cut(box(440,520,NY[0],NY[1],*ZI))              # N 통: 오른쪽 x509 는 캐비닛 안으로 트임
duct=box(395,513.0,PY[0]-T,639.5,ZI[0]-T,ZI[1]+T).cut(box(380,511.0,PY[0],PY[1],*ZI)).cut(box(489,511.0,PY[0],650,*ZI))   # P 통: 왼쪽 비탈 벽에 붙고 오른쪽에서 뒤로 꺾임
# 비탈 벽 바깥면에서 자름 (맞닿음 0.3 + 폼)
cutter=cq.Workplane("XZ",origin=(0,540,0)).polyline([(300,100),(wall_x(100)+0.3*1.27,100),(wall_x(300)+0.3*1.27,300),(300,300)]).close().extrude(-120).val()
duct=duct.cut(cutter)
fl=box(395,470,PY[0]-9,PY[1]+6.5,ZI[0]-6,ZI[1]+6).cut(box(380,520,PY[0],PY[1],*ZI))                    # 비탈 벽에 닿는 테 (나사 둘 자리)
band=cq.Workplane("XZ",origin=(0,540,0)).polyline([(wall_x(100)+0.38,100),(wall_x(100)+3.5,100),(wall_x(300)+3.5,300),(wall_x(300)+0.38,300)]).close().extrude(-120).val()
duct=duct.fuse(fl.intersect(band))
beam=box(474,490,NY[1]+T,PY[0]-T,ZI[0]-T,ZI[0]).fuse(box(474,476,NY[1]+T,PY[0]-T,ZI[0]-T,ZI[0]+8)).fuse(box(488,490,NY[1]+T,PY[0]-T,ZI[0]-T,ZI[0]+8))   # 두 통을 잇는 홈 꼴 다리
nfl=box(455.5,458,NY[0]-9,NY[1]+9,ZI[0]-6,ZI[1]+6).cut(box(440,520,NY[0],NY[1],*ZI))
mot=box(470,494,NY[0]-9,NY[0]-T,ZI[0]-T,ZI[1]+T).cut(yc(9.5,NY[0]-12,NY[0],SX,SZ))                    # 모터 얹는 자리
beam=beam.fuse(box(474,490,NY[1]+T,PY[0]-T,ZI[1],ZI[1]+T))   # 위 반도 한 덩이가 되게
body=body.fuse(duct).fuse(beam).fuse(nfl).fuse(mot)
for y0,y1 in ((NY[0]-T,NY[0]),(NY[1],NY[1]+T),(PY[0]-T,PY[0]),(PY[1],639.5)): body=body.cut(yc(6.4,y0-0.01,min(y1,PY[1]+3)+0.01,SX,SZ))
body=body.cut(box(SX-20,SX+30,PY[1]+3.2,639,0,1)).clean()
lo=body.intersect(box(300,600,400,700,100,SZ)); up=body.intersect(box(300,600,400,700,SZ,300))
# ---- 날개 (한 몸): 닫힘 = 세로 (x = SX 면), 열림 = 90도
def rotor(deg):
    s=yc(6.0,NY[0]-T-6.0,PY[1]+2.6,SX,SZ)
    for a,b in (NY,PY):
        s=s.fuse(box(SX-1.0,SX+1.0,a+0.5,b-0.5,ZI[0]+0.5,ZI[1]-0.5))
    return s.rotate(cq.Vector(SX,0,SZ),cq.Vector(SX,1,SZ),deg)
step=yc(28.0,NY[0]-T-7-19,NY[0]-T-7,SX,SZ)                                                              # 24 V 걸음 모터 Ø28 x 19
ring=box(486,514.0,PY[0]-2,PY[1]+2,0,0.1)
foam=box(486.0,516.0,639.5,645.9,ZI[0]-5,ZI[1]+5).cut(box(489,511.0,630,650,*ZI))                       # 뒤판까지 폼 테 (더운 공기가 안으로 안 돌게)
# ---- 모듈 오른벽 구멍, 뒤판 나가는 틈
flo=flo.cut(box(448,460,NY[0],NY[1],*ZI))
for z in (208.5,216.0,223.5): rp=rp.cut(box(490,510,645,648,z,z+4.0))                                   # 4 x 20 틈 셋 (시험 손가락 안 들어감)
# ---- 환기 팬은 남김 (E31 누설 의심 때 최대로 도는 환기, 41판 펌웨어): 팬 틀을 z198 에서 자르고 뒤판까지 곧은 통 하나로
sh=L('aux_fan_shroud'); fd=sh.cut(box(400,620,540,660,196,260)).fuse(box(429,586.5,sh.BoundingBox().ymin,645.0,195.6,197.6))
fd=fd.fuse(box(429,586.5,594,645.0,48,197.6).cut(box(431,584.5,590,650,50,195.6))).clean()
# ---- 토출관: 보조 응축기 없이 y558 에서 꺾어 바로 응축기로. 클립·고압 스위치 자리 그대로
p0=L('pipe_discharge').BoundingBox(); d0=(p0.xmin+3.175,p0.ymin+3.175); p1=L('pipe_aux_out').BoundingBox(); c0=(p1.xmin+3.175,p1.ymin+3.175)
pts=[(d0[0],d0[1],248.0),(d0[0],d0[1],300.0),(585.0,d0[1],300.0),(585.0,558.0,300.0),(588.0,558.0,268.0),(588.0,c0[1],268.0),(c0[0],c0[1],268.0),(c0[0],c0[1],256.0)]
pd=pipe(pts,6.35,4.75); ln=sum((cq.Vector(*b)-cq.Vector(*a)).Length for a,b in zip(pts,pts[1:]))
P={'vent_body_lower':(lo,'PP-T20 V-0 사출'),'vent_body_upper':(up,'PP-T20 V-0 사출'),'vent_rotor_closed':(rotor(0),'POM 또는 PP + TPE 입술'),'vent_rotor_open':(rotor(90),'열린 자리 (같은 부품)'),
   'vent_step_motor':(step,'표준품 24 V 걸음 모터 (감속 내장)'),'vent_foam':(foam,'난연 PE 폼'),'fan_duct':(fd,'PP-T20 V-0 사출 (팬 틀 + 통 한 몸)'),'pipe_discharge':(pd,'Cu Ø6.35 x 0.8'),'fan_housing_rear':(frh,'본 CAD + 구멍'),'hp_module_lower':(flo,'본 CAD + 구멍'),'rear_panel':(rp,'본 CAD + 틈 셋')}
J={}
for n,(s,m) in P.items():
    cq.exporters.export(cq.Workplane(s),os.path.join(H,'parts',n+'.step')); cq.exporters.export(cq.Workplane(s),os.path.join(H,'parts',n+'.stl'),tolerance=0.1,angularTolerance=0.2)
    b=s.BoundingBox(); J[n]=dict(material=m,volume_cm3=round(s.Volume()/1000,2),solids=len(s.Solids()),bbox=[round(v,1) for v in (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
oldlen=L('pipe_discharge').Volume()/(math.pi/4*(6.35**2-4.75**2)); oldlen2=L('pipe_aux_out').Volume()/(math.pi/4*(6.35**2-4.75**2))
J['_pipe_mm']=dict(new=round(ln),old_discharge=round(oldlen),old_aux_out=round(oldlen2))
J['_removed']=['aux_condenser','aux_fan_shroud','aux_fan_duct_box','aux_duct_foam','pipe_aux_out']
json.dump(J,open(os.path.join(H,'parts_branch.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(J,ensure_ascii=False))
