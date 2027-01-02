"""27인치 히트펌프 건조기 CAD (2027-01-01).
24인치 hp10/out/parts/*.step 을 읽어 (1) 그대로 옮기거나 (2) 단면이 일정한 자리에서 잘라 늘이고 (3) 드럼·앞면·판금·덕트·코일·호스는 새로 그린다.
좌표는 24인치와 같음 (X 폭 0~686, Y 앞판 0 -> 뒤, Z 바닥 0). 원본은 고치지 않는다.
python3 build27.py  -> parts/*.step, parts.json, fasteners.json"""
import sys,os,json,math,ast,re,glob
HP="/mnt/project-files/dryer24/hp10"; sys.path.insert(0,HP); sys.dont_write_bytecode=True
import cadquery as cq
from cadquery import Vector as V
from lib import box,ycyl,ytube,union,cyl_axis
from core import pipe,zcyl,ztube,xcyl,xtube,Sheet
from beltpath import loop
from shapely.geometry import Polygon,Point,box as sbox
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"parts"); SRC=HP+"/out/parts/"
W,D,H=686.,783.,990.; CX,CZ,R=343.,581.,321.; DOOR_Z=530.
DY0,DY1=95.,701.; MOT=(611.,125.); IDL=(591.,284.3); BY=(457.6,481.); HM=(661.,140.);   # 벨트 자리 10PJ 폭 23.4 (페라이트 모터 2.65 A 면 494 N 이상; 네오디뮴 2.55 A 면 9PJ 폭 21.1 도 됨; 앞쪽으로만 넓힘, 24인치는 5PJ)
FX,FZ=253.,148.
LINT=(178.,508.); RISER=(328.,497.,724.,779.); KD=270/240.   # 문 고리 Ø480 -> 540, 구멍 427.5 (2027-01-01 18:49 UTC, 27인치 세탁기와 같은 고리·테·유리·경첩)
MOD_X=(178.,513.)
# ---------------------------------------------------------------- 옮김·늘임 표
# 송풍기 목 42 -> 66, 세움관 139 -> 163 (perf/fan/fan27.py: 공기 길 저항을 줄여 송풍 입력 160 W 안으로)
G=(0.,[(300.,86.)]); YG=(0.,[(355.,106.),(455.,30.)]); YM=(0.,[(285.,19.2),(355.,86.8)]); ZG=(0.,[(640.,140.)])
XM=(28.,[(300.,30.)]); XC=(58.,[(470.,28.)]); O=(0.,[]); N=None
def T(a): return (float(a),[])
RULE=[ # (정규식, x, y, z)
 (r"ebox.*|main_pcb|pcb_.*|ipm_.*|bus_test.*|serial.*|service_cap|e50_(plunger|guide|spring|hall_cup)|hold_power_cord_ebox_1|harness_hv_sleeve",O,O,O),
 (r"hp_module_.*|module_seal_gasket|cond_rear_divider|sump_cover|plinth_.*|filter2_.*|evap_guard|evap_top_foam|evap_drain_wick|hold_overflow.*|overflow_probe|ts_R_gasket|flap_magnet.*|evap_side_foam_1|evg_nut.*",XM,YM,O),
 (r"condensate_pump",T(28),T(19.2),O),
 (r"base_weldnut_141_25|base_weldnut_145_270",T(28),O,O),(r"base_weldnut_464_500|pal_clinch_m4_464.*",T(58),YG,O),
 (r"hp_pallet|capillary_tube|pipe_suction|pipe_liquid",XC,YG,O),
 (r"ntc_(cond_out|evap_in|suction).*|evap_in_stub|capillary_foam",T(58),O,O),
 (r"pipe_aux_out",XC,(19.2,[(355.,86.8),(455.,30.)]),O),
 (r"pal_weldnut_462_44",T(58),O,O),(r"base_doubler_cmp",XC,O,O),
 (r"capillary_cap|cap_.*|filter_drier|drier_clip.*|compressor.*|cmp_.*|comp_.*|base_doubler_cmp|pal_.*|lp_switch|ntc_discharge|dis_pclip_1|hold_cmp.*",T(86),O,O),
 (r"fan_inlet_gasket",T(28),T(106),O),(r"fan_housing_front",(28.,[(325.,24.)]),T(106),O),(r"fan_impeller.*",T(28),(106.,[(575.,30.)]),O),(r"fan_housing_rear",(28.,[(325.,24.)]),(106.,[(575.,30.)]),O),(r"fan_motor_inner",T(28),T(136),O),
 (r"lint_housing|lint_filter",XM,O,O),(r"lint_hall_sensor|lint_filter_magnet",T(28),O,O),(r"moisture_bars|hold_moisture.*",T(43),O,O),
 (r"ntc_air_out|ntc_fire|thermal_fuse",T(58),O,O),(r"fire_sense_conn|hold_fire.*",T(118),O,T(49)),(r"bulkhead_grommet_fs",T(86),O,O),
 (r"tank_.*|overflow_(groove|funnel)|water_tank|band_drawer|fill_channel_cover|siphon_vent",O,O,T(140)),(r"drain_port.*|drain_loop.*|rb_grommet_T",O,T(136),T(140)),
 (r"base_weldnut_post_527_572",T(86),T(136),O),(r"base_weldnut_post_.*",T(86),T(124),O),   # 24인치 18:4x: 기둥 너트가 바닥판 밑으로
 (r"tie_weldnut.*|bearing_.*|drum_spider|drum_hub|circlip.*",T(43),T(136),T(43)),
 (r"drum_hall_(carrier|sensor|conn)|drum_hall_ma.*_1",T(73.4),T(136),T(73.4)),(r"drum_hall_ma.*_2",T(12.6),T(136),T(12.6)),
 (r"rear_bulkhead_leg|rb_corner_doubler|rb_standoff_[12]",O,T(136),O),(r"rb_standoff_3",T(86),T(136),O),
 (r"rear_panel_stiffener",T(43),T(136),(0.,[(300.,43.),(640.,97.)])),(r"ntc_air_in|ntc_grommet",T(28),T(136),O),
 (r"cord_drip_hood",O,T(136),O),(r"hold_power_cord_rear.*",O,T(136),O),(r"power_cord",O,YG,O),
 (r"(drum_roller|roller_spacer_.)_1",T(15.4),O,T(10.1)),(r"(drum_roller|roller_spacer_.)_2",T(70.6),O,T(10.1)),(r"rbr_gus_weldnut_1.*",O,O,T(10.1)),(r"rbr_gus_weldnut_2.*",T(86),O,T(10.1)),
 (r"side_panel_L",O,YG,ZG),(r"side_panel_R",T(86),YG,ZG),(r"gap_.*",T(86),O,O),
 (r"top_panel",G,YG,T(140)),(r"top_lock.*",O,O,T(140)),(r"top_slide_hook|top_hook_felt",T(86),O,T(140)),(r"top_corner_foam_L",O,T(136),T(140)),(r"top_corner_foam_R",T(86),T(136),T(140)),
 (r"ui_carrier_fr|controller_pcb|key_mat|knob.*|button_.*|fire_buzzer|e50_(spk|spe).*",T(43),O,T(140)),
 (r"band_control_homelip|control_skin|skin_tape",(0.,[(200.,43.),(592.,43.)]),O,T(140)),(r"home_lip",O,O,T(140)),
 (r"kick_flap",G,O,O),(r"harness_drive_cover",G,O,O),(r"hvc_weldnut_200",O,O,O),(r"hvc_weldnut_400|harness_drive_clip.*|harness_drive_sleeve2",T(86),O,O),
 (r"harness_ui",(0.,[(200.,43.)]),O,ZG),(r"harness_drive",G,YG,O),(r"harness_sensor",G,YG,ZG),
 (r"leveling_foot_1|weldnut_M10_1",T(5),T(5),O),(r"leveling_foot_2|weldnut_M10_2",T(81),T(5),O),(r"leveling_foot_3|weldnut_M10_3",T(5),T(150),O),(r"leveling_foot_4|weldnut_M10_4",T(81),T(150),O),
 (r"label_rating|ntc_amb.*",T(86),O,O),(r"label_copy",T(43),O,T(15)),(r"label_manual",O,O,O),(r"label_w021_rear",T(86),T(136),O),
 (r"hinge_tap_1",(72.5,[(560.,13.5)]),O,O),(r"hinge_tap_2",(0.,[(40.,13.5)]),O,O),
 (r"hinge_.*|finger_guard|door_seal_soft|pin_plug.*|plug_lock.*|latch_plug|sensor_plug",T(72.5),O,O),(r"door_(catch|hall|switch|magnet)|hold_door.*|latch_hook|blank_cover",T(14.4),O,O),
 (r"defl_pulley|defl_pulley_bracket|drum_motor_pulley",T(86),(93.,[(368.,6.),(370.,7.)]),O),
 (r"drum_motor",T(86),(99.,[(370.,7.),(455.,18.)]),O),(r"drum_motor_cradle|motor_earth.*|motor_post_link|motor_swing_washer|post_weldnut_577_505|post_weldnut_527_540|post_weldnut_578_550",T(86),(0.,[(355.,106.),(455.,18.)]),O),
 (r"motor_swing_(post|pin_rear|wire_guard|spring_legs)",T(86),(0.,[(355.,106.),(455.,18.),(551.,12.)]),O),
 (r"drive_bracket|drum_motor.*|motor_.*|defl_.*|post_.*|spine_edge.*|aux_.*|hp_switch.*|dis_pclip_2|harness_drive_sleeve3|harness_drive_pclip|base_doubler_drv|pipe_discharge",T(86),YG,O),
]
REDRAW="""motor_swing_spring_legs label_manual control_skin skin_tape drawer_skin label_copy base_pan rear_bulkhead front_bulkhead front_panel rear_panel rear_duct rear_duct_foam drum_shell drum_front_ring drum_rear_head drum_lifters_x3 rear_felt_foam rear_felt_seal
front_felt_foam front_felt_seal front_lip_ring lint_bridge_spring lint_felt_bridge drum_belt motor_swing_spring evaporator condenser cond_top_foam roller_bracket_1 roller_bracket_2 door_ring door_frame hinge_glass_pad hinge_door ring_sleeve_x4 door_trim door_lens glass_foam glass_pads glass_tape door_bowl door_gasket
hose_pump_out hose_overflow hose_fill siphon_return hose_clip_1 hose_clip_2 hose_clip_3 hose_clip_4 hose_clip_5 hose_clip_6 hose_overflow_clip_1 hose_overflow_clip_2 hose_overflow_clip_3 hose_overflow_pipe hose_overflow_bot""".split()
def rule(n):
    for r,x,y,z in RULE:
        if re.fullmatch(r,n): return x,y,z
    return None
def sh(m,v): return v+m[0]+sum(d for p,d in m[1] if v>=p)
def mp(n,p):
    r=rule(n); return [sh(r[i],p[i]) for i in range(3)]
def stretch(shape,ax,m):
    """축 ax 를 표 m 대로: 평면에 걸친 몸은 잘라서 단면을 밀어 늘임"""
    B=2000.; out=[]
    for s in shape.Solids() or [shape]:
        parts=[s]
        for p,d in sorted(m[1],reverse=True):
            nw=[]
            for q in parts:
                b=q.BoundingBox(); lo,hi=[(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)][ax]
                v=[0,0,0]; v[ax]=d
                if lo>=p-1e-6: nw.append(q.translate(V(*v)))
                elif hi<=p+1e-6: nw.append(q)
                else:
                    a=[-B,-B,-B]; c=[B,B,B]; c[ax]=p; L=q.intersect(box(a[0],c[0],a[1],c[1],a[2],c[2]))
                    a=[-B,-B,-B]; c=[B,B,B]; a[ax]=p; U=q.intersect(box(a[0],c[0],a[1],c[1],a[2],c[2])).translate(V(*v))
                    mid=[]
                    for f in L.Faces():
                        fb=f.BoundingBox(); k=[(fb.xmin,fb.xmax),(fb.ymin,fb.ymax),(fb.zmin,fb.zmax)][ax]
                        if abs(k[0]-p)<1e-4 and abs(k[1]-p)<1e-4: mid.append(cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),V(*v)))
                    g=L.fuse(U,*mid,tol=1e-3)
                    nw+= g.Solids()
            parts=nw
        v=[0,0,0]; v[ax]=m[0]; out+=[x.translate(V(*v)) for x in parts]
    return out[0] if len(out)==1 else cq.Compound.makeCompound(out)
def load(n):
    z=HERE+"/base24/"+n+".step"; vs=cq.importers.importStep(z if os.path.exists(z) else SRC+n+".step").vals(); return vs[0] if len(vs)==1 else cq.Compound.makeCompound(vs)
def conv(n):
    s=load(n); r=rule(n)
    for a in range(3):
        if r[a][0] or r[a][1]: s=stretch(s,a,r[a])
    return s
def scale_xz(s,k,c0,c1):
    """문 링·유리·볼: 24인치 문 가운데 c0 을 기준으로 XZ 만 k 배, 가운데를 c1 로"""
    return s.transformGeometry(cq.Matrix([[k,0,0,c1[0]-k*c0[0]],[0,1,0,0],[0,0,k,c1[1]-k*c0[1]],[0,0,0,1]]))
# ---------------------------------------------------------------- 나사 (24인치 표를 옮김)
def ringpt(p,da):  # 드럼 둘레 점을 새 반지름으로
    a=math.atan2(p[2]-538.,p[0]-300.); return [p[0]+43+43*math.cos(a),p[1],p[2]+43+43*math.sin(a)]
def fast():
    F=json.load(open(HP+"/out/fasteners.json")); out=[]
    for f in F:
        f=dict(f); n=f["name"]; p=f["p"]; ref=None
        if n=="scr_hbox_m3": continue   # 24인치가 같은 나사를 받음 -> 아래 scr_tap_box 로 한 번만
        if n.startswith("scr_lift"): q=ringpt(p,0); q[1]=p[1]+(136 if p[1]>330 else 0)
        elif n.startswith("bolt_roller") or re.match(r"scr_rbr_[12]_",n): i=n.split("_")[2]; q=mp("drum_roller_"+i,p)
        elif n.startswith("scr_rbr_gus_1"): q=[p[0],p[1],p[2]+10.1]
        elif n.startswith("scr_rbr_gus_2"): q=[p[0]+86,p[1],p[2]+10.1]
        elif n.startswith("scr_duct"): q=ringpt(p,0) if int(n[-1]) not in(4,) else [p[0],p[1],p[2]]; q[1]+=136
        elif n.startswith("scr_bhr") or n.startswith("bolt_bh"): q=[p[0]+43,p[1]+136,p[2]+43]
        elif n.startswith("scr_fanmot"): q=[p[0]+28,p[1]+136,p[2]]
        elif n.startswith("scr_fanc"): q=[p[0]+28,p[1]+106,p[2]]
        elif n in("scr_hinge_528_485","scr_hinge_528_575"): f["spec"]+=" 4.5 ±0.4 N·m"; q=[600.5,0.,float(n[-3:])]
        elif n in("scr_hinge_523_454","scr_hinge_523_606"): f["spec"]+=" 4.5 ±0.4 N·m, 머리는 막이의 강 통 위"; q=[590.5,p[1],442. if n.endswith("454") else 618.]
        elif n.startswith("scr_tng_77_"): q=[95.5,p[1],442. if n.endswith("454") else 618.]
        elif n=="scr_fan_170": q=[p[0]+28,p[1]+136,p[2]]
        elif n.startswith("scr_rp_base"): q=[p[0]+43,p[1]+136,p[2]]
        elif n.startswith("scr_rbleg"): q=[p[0],p[1]+136,p[2]]
        elif n.startswith("scr_latch_hook"): q=[101.5,-12.8,p[2]]; f.update(L=14,thread_into="door_frame",spec="M4x14 T15 (22 가 들어가면 유리를 침 → 홈 다르게), 0.6 ±0.1 N·m, 나일론 패치 (강판 테의 M4 버링 탭에)",clamps=["latch_hook","door_ring"])
        elif re.match(r"scr_s[LR]_base_|scr_[rf]bh_|scr_rp_[LR]",n): ref="side_panel_L" if "L" in n.split("_")[1] or "L" in n.split("_")[2] else "side_panel_R"
        elif n.startswith("earth_fp"): q=list(p)
        else:
            for c in [f.get("thread_into")]+list(f.get("clamps") or []):
                if c and c not in REDRAW and rule(c): ref=c; break
        if ref: q=mp(ref,p)
        f["p"]=[round(v,3) for v in q]; out.append(f)
    return out
FS=[f for f in fast() if not f["name"].startswith(("scr_hdoor","scr_trim","scr_bowl"))]+[dict(name=f"scr_hdoor_{i+1}",spec="M5x8 T25 검은 머리, 3.5 ±0.4 N·m + 고정제 (생산기술 review_0101b, 디자인 hinge_post: 강 통 위에 머리, 경첩판 탭 물림 3.0)",module="M7",step=26,kind="screw",d=5,L=8.0,p=[round(CX+238.5*math.cos(math.radians(a)),3),-20.0,round(DOOR_Z+238.5*math.sin(math.radians(a)),3)],axis=[0.,-1.,0.],thread_into="hinge_door",clamps=["ring_sleeve_x4"]) for i,a in enumerate((-46,-40,40,46))]
_pol=lambda rr,a,y:[round(CX+rr*math.cos(math.radians(a)),3),y,round(DOOR_Z+rr*math.sin(math.radians(a)),3)]
FRAME=True   # 문 강판 테 + 늘린 경첩판 (QA 문 걸기, 인증 283절)
BOWL=True   # 디자인 bowl_fix/in27 둘째 판 (2027-01-01 20:42 UTC)
# 사발 나사 여섯 (디자인 bowl_fix), 테 나사 열둘. 테 나사 머리는 고리 기둥 뒷면 y-21.6 에 앉음 (생산기술 evap_0102): 9.5 면 끝 y-31.1, 구멍 밑까지 1.3, 물림 4.9
FS+=[dict(name=f"scr_bowl_{a}",spec="M4x22 T20 검은 평머리 (지름 8, 높이 2.5 이하) 0.6 ±0.1 N·m, 나일론 패치 (액체 고정제 금지) (사발과 고리를 강판 테의 M4 버링 탭에)",module="M7",step=26,kind="screw",d=4,L=22.,p=_pol(235.5,a,-5.),axis=[0.,-1.,0.],thread_into="door_frame",clamps=["door_bowl","door_ring"]) for a in(60,105,150,-150,-105,-60) if BOWL]
FS+=[dict(name=f"scr_trim_{a}",spec="ST2.9x9.5 T8 (고리 기둥 뒷면에서 테 기둥으로; 13 을 넣으면 겉면을 밂 → 머리 홈을 사발 T10 과 다르게)",module="M7",step=26,kind="screw",d=2.9,L=9.5,p=_pol(259.,a,-21.6),axis=[0.,-1.,0.],thread_into="door_trim",clamps=["door_ring"]) for a in(-165,-135,-105,-75,-45,-26,26,45,75,105,135,165)]
FS+=[dict(name="scr_tap_box",spec="M3x8 T10 낮은 머리 (Ø5.5, 높이 1.9 이하) 0.8 ±0.1 N·m: 보강 상자를 앞판에 따로 잡음 (가조임, 경첩 안쪽 M5 둘 뒤 본조임, 막이 달기 전)",module="M7",step=22,kind="screw",d=3,L=8.,p=[581.5,5.,575.],axis=[0.,1.,0.],thread_into="hinge_tap_1",clamps=["front_panel"])]
def punch(n,s,grow=0.5,only=None):
    for f in FS:
        a=V(*f["axis"]); p=V(*f["p"]); c=n in (f.get("clamps") or [])
        if c or f.get("thread_into")==n:
            dd=f["d"]+grow if c else f["d"]*0.86
            s=s.cut(cyl_axis(dd,(p-a*4).toTuple(),(p+a*(f["L"]+2)).toTuple()))
    return s
# ---------------------------------------------------------------- 새로 그리는 부품
def prism(poly,y0,y1):
    w=cq.Workplane("XZ",origin=(0,y0,0)).polyline(list(poly.exterior.coords)[:-1]).close().extrude(-(y1-y0)).val()
    for i in poly.interiors: w=w.cut(cq.Workplane("XZ",origin=(0,y0-1,0)).polyline(list(i.coords)[:-1]).close().extrude(-(y1-y0+2)).val())
    return w
TH_OUT=sbox(16.,691.+140,149.5,847.5+140)   # 물통 하우징 바깥 (24인치 모양 그대로 옮김)
def coils():
    src=open(HP+"/build2.py").read(); ns=dict(globals()); P={}
    from core import V as _V
    for m in ("lib","core"): exec(f"from {m} import *",ns)
    want={"coil_layout","make_coil","torus_bend"}
    for nd in ast.parse(src).body:
        if isinstance(nd,ast.FunctionDef) and nd.name in want: exec(ast.get_source_segment(src,nd).replace("if (i + 1) % per == 0:","if (i + 1) in c.get('skip',()):").replace("(yA - 0.5, 209.4)","(yA - 0.5, 208.4)"),ns)   # 208.4: 생산기술 evap_0102, 찬 관판과 뜨거운 관판 사이 1.2 -> 2.2
    lay0=ns["coil_layout"]   # 증발기 34관: 가운데 줄만 12관인 엇갈린 배열 11/12/11, 회로 셋 12/10/12 (법률 EP3617392B1: 응축기/증발기 관 부피비 35/34 = 1.03)
    def lay(c,*a):
        if "cnt" not in c: return lay0(c,*a)
        py=c["depth"]/c["rows"]; ys=[c["y0"]+py*(i+.5) for i in range(c["rows"])]; q=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"evap_circuit.json")))   # evap_circuit.py 가 찾은 순서 (높이로 셋)
        seq=[(ys[r],145+c["pitch_z"]*(j-(c["cnt"][r]-1)/2)) for r,j in q["아래"][::-1]+q["가운데"]+q["위"]]
        return ys,None,seq,py
    ns["coil_layout"]=lay
    tb0=ns["torus_bend"]
    def tb(a,b,nrm,Do,Di):   # 왼쪽 25 mm 머리핀은 2.5 mm 더 나와 굽힘 (생산기술 evap_tooling_0101b), 오른쪽 이음 관은 살 0.3
        if not ns.get("EVB"): return tb0(a,b,nrm,Do,Di)
        if nrm[0]>0: return tb0(a,b,nrm,Do,4.4)
        if abs(abs(a[2]-b[2])-25)>.1: return tb0(a,b,nrm,Do,Di)
        L=2.5; return cq.Compound.makeCompound([tb0((a[0]-L,)+tuple(a[1:]),(b[0]-L,)+tuple(b[1:]),nrm,Do,Di)]+[ns["xtube"](Do,Di,u[0]-L,u[0],u[1],u[2]) for u in(a,b)])
    ns["torus_bend"]=tb
    ns.update(PARTS=P,add=lambda n,s,*a,**k:P.__setitem__(n,dict(shape=s)),COIL_X=(197.7,493.3),TS_X=((200.7,201.9),(490.,490.8)),FIN_X=(202.5,488.5),COIL_Z=(70.,220.),MOD=dict(floor=36.,z1=245.))
    EV=dict(y0=150.,rows=3,cnt=(11,12,11),depth=58.6,pitch_z=12.5,fin=2.54,Do=5.,Di=4.6,circuits=3,skip=(12,22)); CO=dict(y0=220.,rows=5,ntube=7,depth=96.,pitch_z=150/7,fin=1.5,Do=5.,Di=4.6)   # 핀 1.81 -> 1.5: 미국 시험 77 -> 72분 (perf/run9b.py)
    S=501.
    up=lambda x,dy:(lambda y,z:[(x,y,z)]+([(x,y+dy,z)] if dy else [])+[(x,y+dy,256)]); T=511.; ns["EVB"]=True; ns["COIL_X"]=(200.2,493.3)
    ns["make_coil"]("evaporator",EV,"","",False,False,[(0,up(S,-16.8)),(11,up(T,0)),(12,up(T,-9.77)),(21,up(T,0)),(22,up(S,0)),(33,up(T,9.77))]); ns["EVB"]=False; ns["COIL_X"]=(197.7,493.3)   # 0 21 33 나감 (앞 줄), 11 12 22 들어옴 (뒤 줄)
    ns["make_coil"]("condenser",CO,"","",True,True,[(0,lambda y,z:[(S,y,z),(S,y,256)]),(34,lambda y,z:[(S,y,z),(S,y,256)])])
    return P
ROLL=[(123.8,319.8),(562.2,319.8)]
HP4=[(CX+238.5*math.cos(math.radians(d)),DOOR_Z+238.5*math.sin(math.radians(d))) for d in(-46,-40,40,46)]   # 경첩판 나사 넷 (디자인 hinge_post 를 Ø540 으로: 자리만 늘리고 기둥·통·나사는 그대로)
def rev(pts): return cq.Workplane("XY").polyline([(KD*a,b) for a,b in pts]).close().revolve(360,(0,0,0),(0,1,0)).val().translate(V(CX,0,DOOR_Z))
def redraw(n):
    if n=="ring_sleeve_x4": return cq.Compound.makeCompound([ytube(8,5.3,-25,-20,x,z) for x,z in HP4])
    if n=="hinge_door":   # 활 모양 판은 고리 따라 늘리고, 배럴 쪽 (z465~595) 은 24인치 크기 그대로 옮김
        q=load(n); q=q.fuse(*[ycyl(4.3,-28,-25,x,530+s*d).intersect(box(440,700,-30,-20,0,999)) for x,d in((439.1,160),(456.5,143)) for s in(-1,1)])
        q=q.fuse(*[ycyl(4.3,-28,-25,300+(x-CX)/KD,530+(z-DOOR_Z)/KD) for x,z in HP4])   # 24인치 새 판 (19:0x) 의 구멍도 메움
        a=scale_xz(q,KD,(300,530),(CX,DOOR_Z)).intersect(box(0,588,-28.01,-24.99,0,999)); b=q.translate(V(72.5,0,0)).intersect(box(0,999,-40,0,464.9,595.1)); s=a.fuse(b).clean()
        for x,z in HP4: s=s.cut(ycyl(4.2,-29,-24,x,z))
        return s
    if n=="base_pan":
        s=box(.8,W-.8,.8,D-.8,20,21.2)
        s=s.fuse(box(.8,2,.8,D-.8,20,50),box(W-2,W-.8,.8,D-.8,20,50),box(.8,W-.8,D-2,D-.8,20,50),box(.8,W-.8,.8,2,20,32.5),box(30,90,4.2,5.4,20,60),box(W-90,W-30,4.2,5.4,20,60))
        for y in(80,320,702):   # 옆 나사 눌림 자리 (24인치와 같은 꼴)
            s=s.cut(xcyl(13.6,0,2.1,y,30)).cut(xcyl(13.6,W-2.1,W,y,30)).fuse(xtube(18,13.6,1.9,3.4,y,30),xcyl(18,3.3,4.5,y,30),xtube(18,13.6,W-3.4,W-1.9,y,30),xcyl(18,W-4.5,W-3.3,y,30))
        for x,y,d in((563.1,163.1,14.5),(669.8,149,14.5),(587.8,51.2,14.5),(522,250,9),(522,60,9)): s=s.cut(zcyl(d,19,22,x,y))
        s=s.cut(ycyl(1,-9,-8,0,0))
        for x,y in((45,45),(641,45),(45,750),(641,750)): s=s.cut(zcyl(10.5,15,25,x,y))
        for x in (210,343,476): s=s.fuse(box(x-6,x+6,380,640,17,20).cut(box(x-4.8,x+4.8,381,639,18.2,21)))   # 아래로 비드
        s=s.cut(box(.7,2.1,.7,14.5,33,51),box(W-2.1,W-.7,.7,14.5,33,51))
        return punch(n,s.clean())
    if n=="front_bulkhead":
        s=box(3.8,W-3.8,59.8,61,255,900)
        s=s.fuse(box(3.8,5,41,61,255,900),box(W-5,W-3.8,41,61,255,900),box(165,W-3.8,41,61,898.8,900),box(3.8,160,41,61,255,256.2),box(526,W-3.8,41,61,255,256.2))
        s=s.cut(ycyl(380*KD,58,62,CX,DOOR_Z)).cut(box(LINT[0]-2-15,LINT[1]+2+15,58,62,254,372)).cut(ycyl(20,58,62,626,380))
        th=prism(TH_OUT.buffer(2,join_style=2).difference(Point(CX-43,CZ+97).buffer(287,256)),40,62)
        return punch(n,s.cut(th).clean())
    if n=="front_panel":
        # 좌우 세로 모서리 R8 (24인치와 같음; 01-02 11시 전 판은 각져서 조작부 띠의 둥근 끝 앞에 얇은 조각이 남아 띠가 안 빠졌음)
        s=box(8,W-8,0,.8,19,982).fuse(box(0,.8,8,13,19,982),box(W-.8,W,8,13,19,982),ztube(16,14.4,19,982,8,8).intersect(box(0,8,0,8,19,982)),ztube(16,14.4,19,982,W-8,8).intersect(box(W-8,W,0,8,19,982)))
        s=s.cut(box(-1,W+1,-1,3.2,33.5,252.5)).fuse(box(18.5,90,3.2,4,32.7,253.3),box(W-90,W-18.5,3.2,4,32.7,253.3),box(18.5,90,0,4,32.7,33.5),box(W-90,W-18.5,0,4,32.7,33.5),box(18.5,90,0,4,252.5,253.3),box(W-90,W-18.5,0,4,252.5,253.3)).cut(ycyl(380*KD,-1,2,CX,DOOR_Z)).cut(box(273,623,-1,2,917.6,962)).cut(box(18,147.5,-1,2,960,985)).fuse(ytube(380*KD+1.6,380*KD,.8,4.8,CX,DOOR_Z))
        s=s.cut(prism(sbox(18,833,147.5,970).difference(Point(CX,DOOR_Z).buffer(262,256)),-1,2)).cut(box(588,640,-1,5,62,94))
        for x,d in((60,20),(86,12)): s=s.cut(ycyl(d,-1,5,x,95))
        s=s.cut(ycyl(12,-1,2,127,596)).fuse(ycyl(8,0,4.6,73,95))
        return punch(n,s.clean())
    if n=="rear_bulkhead":
        s=box(3.8,W-3.8,720.8,722,255,988)
        s=s.fuse(box(3.8,5,702,722,255,988),box(W-5,W-3.8,702,722,320,988),box(3.8,W-3.8,702,722,986.8,988))
        s=s.cut(box(546,W,700,723,254,318)).cut(ycyl(42,700,723,CX,CZ)).cut(ycyl(22,700,723,45,940)).cut(ycyl(13,700,723,170,980)).cut(ycyl(21,700,723,CX+293*.7071+30.4,CZ+293*.7071+30.4))
        for a in range(0,360,30): s=s.cut(ycyl(62,700,723,CX+222*math.cos(math.radians(a)),CZ+222*math.sin(math.radians(a))))   # 공기 구멍 Ø62 x12 (풍량 1.26배)
        ribs=[box(30,W-30,718.3,720.8,962,972),box(40,540,718.3,720.8,257,265),box(20,30,718.3,720.8,280,960),box(W-30,W-20,718.3,720.8,340,960),box(530,538,718.3,720.8,268,338),box(530,650,718.3,720.8,330,338),
              ytube(540,530,718.3,720.8,CX,CZ),ytube(360,350,718.3,720.8,CX,CZ)]
        for a in range(15,360,60): ribs.append(box(CX+112,CX+270,718.3,720.8,CZ-4,CZ+4).rotate(V(CX,0,CZ),V(CX,1,CZ),a))
        for r in ribs: s=s.fuse(r)
        return punch(n,s.clean())
    if n=="rear_panel":
        s=box(0,W,D-.8,D,20,969)
        for i in range(8): s=s.cut(box(566,661,D-2,D+1,60+18*i,70+18*i))
        s=s.cut(ycyl(60,D-2,D+1,CX,CZ)).cut(ycyl(14,D-2,D+1,40,60)).cut(ycyl(20.5,D-2,D+1,100,940)).cut(ycyl(16.5,D-2,D+1,45,940))
        for r,k in((0,1),(16,6),(32,12)):
            for j in range(k): a=2*math.pi*j/k; s=s.cut(ycyl(8,D-2,D+1,FX+r*math.cos(a),FZ+r*math.sin(a)))
        return punch(n,s)
    x0,x1,y0,y1=RISER
    if n=="rear_duct":
        o=union(ytube(2*R-34,115.5,y0,y1,CX,CZ),box(x0,x1,y0,y1,253,373),ytube(2*R+4,2*R-46,722,y0,CX,CZ))
        i=union(ytube(2*R-40,121.5,721,y1-3,CX,CZ),box(x0+3,x1-3,y0+3,y1-3,250,373.5))
        d=o.cut(i).cut(ycyl(12,763,786,448,420))
        for k in range(2): xv=x0+3+(x1-x0-6)*(k+1)/3; d=d.fuse(box(xv-.75,xv+.75,y0+3,y1-3,262,300))
        return punch(n,d.clean())
    if n=="rear_duct_foam":
        f=ytube(2*R-22,2*R-32,y0+2,y1-2,CX,CZ).cut(box(x0-6,x1+6,y0,y1,0,CZ))
        f=f.fuse(box(x0-6,x0-1,y0+2,y1-2,256,CZ),box(x1+1,x1+6,y0+2,y1-2,256,CZ)).cut(ycyl(2*R-32,y0,y1,CX,CZ))
        return f.fuse(ytube(2*R-34,140,y1,y1+3,CX,CZ),box(x0,x1,y1,y1+3,256,CZ)).cut(ycyl(140,y1,y1+4,CX,CZ)).clean()
    if n=="control_skin": return union(box(149,685.7,-3,-1,835,916.5),box(149,151,-1,0,835,916.5),box(683.7,685.7,-1,0,835,916.5))   # 24인치의 문 둘레 둥근 선은 문과 140 mm 떨어져 곧은 띠로
    if n=="skin_tape": return box(152,683,-1,0,838,913)
    if n=="drawer_skin":   # 왼쪽 모서리 R8 (디자인 01-02 11:44): 겉은 중심 (8, 5) 반지름 8 로 조작부 띠와 같은 선, 안쪽은 앞판 둥근 면과 1.0 틈
        z0,z1=835,916.5
        c=box(2.2,8,-3,4,z0,z1).intersect(cq.Solid.makeCylinder(8,z1-z0,V(8,5,z0))).cut(cq.Solid.makeCylinder(9,z1-z0,V(8,8,z0)))
        return union(box(8,147,-3,-1,z0,z1),c,box(20,145,-1,0,845,905))   # 물통 앞 흰 덮개 (물통과 같이 빠짐)
    if n=="label_manual": return box(367.5,385.5,-3.05,-3.,970.,988.)   # 0790 기호는 검은 띠에 직접 인쇄, 다이얼 오른쪽 위 (디자인 09:38)
    if n=="label_copy":   # 사본 라벨: 가스켓 (반지름 230.6) 과 고리 (267) 사이, 문을 열면 보임
        a=[math.radians(-132+84*i/60) for i in range(61)]; return prism(Polygon([(CX+260*math.cos(q),DOOR_Z+260*math.sin(q)) for q in a]+[(CX+238*math.cos(q),DOOR_Z+238*math.sin(q)) for q in a[::-1]]),-.2,0)   # 디자인 09:29: 문 구멍 아래, 위는 북미 경고 자리
    if n=="drum_shell": return punch(n,ytube(2*R,2*R-1.2,DY0+1,DY1,CX,CZ))
    if n=="drum_front_ring": return union(ytube(2*R-1.2,2*R-30,DY0,DY0+1,CX,CZ),ytube(2*R-1.2,2*R-3.2,DY0+1,DY0+15,CX,CZ))
    if n=="drum_rear_head":
        h=union(ycyl(2*R-1.2,DY1-1.5,DY1,CX,CZ),ytube(2*R-1.2,2*R-4.2,DY1-14,DY1-1.5,CX,CZ)); pt=[]
        for rr in (150,165,180,195,210,225,240,255,268):
            k=int(2*math.pi*rr/10); pt+=[(CX+rr*math.cos(2*math.pi*i/k),CZ+rr*math.sin(2*math.pi*i/k)) for i in range(k)]
        return h.cut(cq.Workplane("XZ",origin=(0,DY1+1,0)).pushPoints(pt).circle(3).extrude(3).val())
    if n=="drum_lifters_x3":
        L=None
        for a in(90,210,330):
            p=cq.Workplane("XZ",origin=(0,DY0+20,0)).polyline([(-21,0),(21,0),(7,52),(-7,52)]).close().extrude(-(DY1-DY0-40)).val()
            c=cq.Workplane("XZ",origin=(0,DY0+22.5,0)).polyline([(-18.4,-1),(18.4,-1),(5.6,49.5),(-5.6,49.5)]).close().extrude(-(DY1-DY0-45)).val(); p=p.cut(c)
            for y in(205,611): p=p.fuse(cq.Workplane("XY",origin=(0,y,0)).circle(5).extrude(30).val())
            for y in(DY0+135,DY0+300,DY0+470): p=p.fuse(box(-18,18,y-1,y+1,0,49))
            l=p.translate(V(0,0,-(R-.6))).rotate(V(0,0,0),V(0,-1,0),a-270).translate(V(CX,0,CZ)); L=l if L is None else L.fuse(l)
        return punch(n,L.cut(ytube(900,2*R-1.2,0,800,CX,CZ)))
    if n=="rear_felt_foam": return ytube(2*R-16,2*R-46,711.2,718.2,CX,CZ)
    if n=="rear_felt_seal": return ytube(2*R-16,2*R-46,701.5,711.2,CX,CZ)
    LA=(163.,523.)
    if n=="front_felt_foam": return ytube(2*R-10,2*R-40,61,68,CX,CZ).cut(box(LA[0]-2,LA[1]+2,60,96,250,420))
    if n=="front_felt_seal": return ytube(2*R-10,2*R-40,68,94.5,CX,CZ).cut(box(LA[0],LA[1],60,96,250,420))
    if n=="lint_bridge_spring": return ytube(2*R-11,2*R-36,85.5,91,CX,CZ).intersect(box(LINT[0]+3,LINT[1]-3,80,92,250,420)).cut(conv("lint_housing"))
    if n=="lint_felt_bridge": return ytube(2*R-10,2*R-37,91,94.5,CX,CZ).intersect(box(LINT[0],LINT[1],90,96,250,420))
    if n=="front_lip_ring": a=380*KD; return union(ytube(a,a-4,40,59.8,CX,DOOR_Z),ytube(a+12,a,58.8,59.8,CX,DOOR_Z))
    if n.startswith("roller_bracket"):
        i=int(n[-1])-1; x,z=ROLL[i]; sg=-1 if i==0 else 1; er=(sg*math.sin(math.radians(40)),-math.cos(math.radians(40))); et=(-er[1],er[0])
        rt=lambda r,t:(CX+er[0]*r+et[0]*t,CZ+er[1]*r+et[1]*t); lim=sbox(0,257.5,W,990)
        cu=sbox(LINT[0]-18,0,LINT[1]+18,990)
        wl=Polygon([rt(R+6,-44),rt(R+80,-44),rt(R+80,44),rt(R+6,44)]).intersection(lim).difference(cu).union(sbox(5.8,266,100,345) if i==0 else sbox(W-100,266,W-5.8,345))
        wr=Polygon([rt(R+6,-26),rt(R+80,-26),rt(R+80,26),rt(R+6,26)]).intersection(lim).difference(cu); wb=Polygon([rt(R+78,-26),rt(R+80,-26),rt(R+80,26),rt(R+78,26)]).intersection(lim).difference(cu)
        g=box(3.8,5.8,61,95,266,345) if i==0 else box(W-5.8,W-3.8,61,95,266,345)
        wl=wl if wl.geom_type=="Polygon" else max(wl.geoms,key=lambda q:q.area)
        return punch(n,union(prism(wl,61,63),prism(wr,112,114),prism(wb,63,112),g).cut(xcyl(7,0,W,80,295.1)).cut(xcyl(7,0,W,80,328.1)))
    if n=="drum_belt":
        tb=4.; p,L,w=loop([((CX,CZ),R+tb/2+.15),(IDL,-(25+tb/2+.15)),(MOT,10+tb/2+.15)],n_arc=240); json.dump(dict(len=L,wrap=w),open(HERE+"/belt.json","w"))
        return prism(Polygon(p).exterior.buffer(tb/2,join_style=2),*BY)
    if n=="motor_swing_spring_legs":   # 다리도 Ø7.0 (꺾는 안쪽 R 10 이상은 도면)
        return cq.Compound.makeCompound([zcyl(7,HM[1]-40,HM[1]-19.9,HM[0]+16.5,714.1),xcyl(7,HM[0]-45,HM[0]-20,649.5,HM[1]+16.5)])
    if n=="motor_swing_spring": return ytube(40,26,646,717.6,*HM)   # Ø7 선 9바퀴, 률 26 N·m/rad (shaft27.py; 옛 Ø8 은 감긴 길이 81 로 자리 74 에 안 들어감)
    if n in("evaporator","condenser"): return coils()[n]["shape"]
    if n=="cond_top_foam": return box(202.5,488.5,220,316,220,246.5)
    if n.startswith("door_") or n.startswith("glass_"): return scale_xz(load(n),KD,(300,530),(CX,DOOR_Z))
    if n=="hose_pump_out": return pipe([(153,359.2,105),(153,359.2,135),(60,359.2,137),(60,751,141),(12,751,142),(12,751,952),(12,744,952),(60,744,952),(60,744,978),(100,744,978),(100,744,940),(100,750,940)],8,5)
    # 넘침 호스: 곧은 데는 PP 관 (실리콘이면 배불러 드럼에 쓸림), 위아래 굽은 데만 모양 잡은 실리콘. 안지름 12 그대로, 낮은 곳 없이 섬프로 (인증 307-3, 생산기술 2027-01-02 06:39)
    if n=="hose_overflow": return pipe([(26.5,78,790),(26.5,78,772),(9.2,405,761),(9.2,435,745),(9.2,435,725)],15,12,12).fuse(ztube(16.4,14,789.5,802,26.5,78)).fuse(ztube(16.4,14,713,725.5,9.2,435))
    if n=="hose_overflow_pipe": return ztube(14,12,205,725,9.2,435)
    if n=="hose_overflow_bot": return pipe([(9.2,435,205),(9.2,435,108),(9.2,390,106),(147,390,98),(147,390,88)],15,12).fuse(ztube(16.4,14,204.5,217,9.2,435))
    if n.startswith("hose_overflow_clip_"): z={1:690,2:450,3:219}[int(n[-1])]; return union(ztube(17.6,14.1,z,z+8,9.2,435),box(.9,2.,431,439,z,z+8)).cut(ztube(14.1,.01,z-1,z+9,9.2,435)).intersect(box(.9,40,400,470,0,999))   # 드럼이 가장 넓은 높이 581 을 비킴
    if n=="hose_fill": return pipe([(45,766,940),(45,576,940),(45,576,982.5),(88.5,576,982.5),(88.5,570.5,982.5)],8,5)
    if n=="siphon_return": return pipe([(12,751,976),(12,751,982),(5,751,982),(5,736,982),(5,736,310),(28,736,310),(28,736,240),(28,435,240),(17,435,240)],6,4)
    if n.startswith("hose_clip_"):
        k=int(n[-1]); 
        if k<3: y=474 if k==1 else 730; zc=138.2 if k==1 else 140.8; return union(ytube(12,8.4,y-4,y+4,60,zc),box(57,63,y-4,y+4,21.2,zc-5))
        z={3:330,4:520,5:740,6:936}[k]; return union(ztube(12,8.4,z,z+8,12,751),box(10,14,722,745.2,z,z+8))
    raise KeyError(n)
# 부품끼리 자리 따내기: 대상 -> [(깎는 부품, 방법)]  bb = 겉 상자 + 0.5, 몸 = 그 모양대로
CUT={"front_panel":[("service_cap","몸"),("band_control_homelip","몸")],
 "cond_top_foam":[("hp_module_upper","몸")],"capillary_foam":[("capillary_tube","몸")],"door_trim":[("hinge_barrel_1","몸"),("hinge_barrel_2","몸")],"door_ring":[("door_magnet","몸"),("hinge_door","틈")],
 "kick_flap":[("flap_magnet_1","몸"),("flap_magnet_2","몸")]}
def post(n,s):
    for o,how in CUT.get(n,[]):
        q=redraw(o) if o in REDRAW else conv(o)
        if how=="bb": b=q.BoundingBox(); q=box(b.xmin-.5,b.xmax+.5,b.ymin-.5,b.ymax+.5,b.zmin-.5,b.zmax+.5)
        if how=="틈": q=cq.Compound.makeCompound([k.translate(V(dx,dy,dz)) for k in q.Solids() for dx in(-.3,.3) for dy in(-.3,.3) for dz in(-.5,.5)])   # 둘레 0.3
        for k in q.Solids(): s=s.cut(k)
    if n=="door_ring":   # 경첩판 기둥 Ø12.4 넷 (생산기술: 벽과 틈 2 mm 넘게): 옛 구멍은 벽 단면으로 메움
        wall=rev([(207,-10.5),(207.5,-10.5),(221,-18.02),(221,-17.4),(209,-8),(207,-8)]); lim=rev([(195,-8.9),(207.2,-8.9),(209.6,-9.4),(221.5,-17.9),(221.5,5),(195,5)])
        for x,d in((439.1,160),(456.5,143)):
            for sg in(-1,1): s=s.fuse(wall.intersect(ycyl(11,-20,-5,CX+KD*(x-300),DOOR_Z+sg*KD*d)))
        for x,z in HP4: s=s.cut(ycyl(16.6,-26,-8,x,z).cut(lim)).fuse(wall.intersect(ycyl(11.2,-20,-5,x,z)))   # 24인치 고리에 든 기둥이 늘어난 것 (Ø14 -> 15.75) 을 지우고 벽을 메움
        for x,z in HP4: s=s.fuse(ycyl(12.4,-25,-8,x,z).cut(lim))
        for x,z in HP4: s=s.cut(ycyl(8.0,-26,-19,x,z)).cut(ycyl(9.6,-20,0,x,z))
        s=max(s.clean().Solids(),key=lambda q:q.Volume())
    if n=="door_ring":   # 갈고리 나사 기둥을 나사 자리에 맞춰 다시 채우고 구멍
        for z in(521,539): s=s.fuse(ycyl(7.6,-24,-13,97.4,z))
        for k in conv('latch_hook').Solids(): s=s.cut(k)
        s=punch(n,s)
    if n=="front_panel": w=lambda R,a,b:cq.Workplane("YZ",origin=(a,0,0)).center(3.,830.).circle(R).extrude(b-a).val(); q=box(18,147.5,0,3.8,830,833); s=s.cut(box(18,147.5,-1,2,830,834)).fuse(w(3.,18,147.5).cut(w(2.2,17,149)).intersect(box(18,147.5,0,3,830,833)),box(18,147.5,3,3.8,832.2,833))   # 물통 구멍 아래 끝을 안으로 말아 물받이 앞 벽 (y3.9) 에 맞춤
    if n=="front_panel": import hinge10 as hg; s=hg.recess(s)
    if n=="front_panel": s=max(s.Solids(),key=lambda q:q.Volume())
    if n=="e50_spk_tub": s=s.cut(box(380,506,-1,1,914,917.7))   # 앞판이 띠 아래까지 올라온 만큼
    # 생산기술 evap_0102 (고친 안): 25 mm 머리핀 다섯 (x182.7) 앞 왼 벽은 바깥 x178 그대로, 안쪽만 1.3 파서 살 1.7 (틈 3.0), 위 테두리까지 엶. 바깥으로 2 내는 안은 폭 337 이라 거둠
    if n=="hp_module_lower": s=s.cut(box(179.7,181.01,149.5,211,36,246)).clean()
    if n=="hp_module_upper": s=s.cut(box(175,515,453.5,463.01,249.5,262)).clean()   # 벨트 홈을 앞으로 9.5 넓힘 (넓은 벨트 y457.6 부터, 홈 y453.5~489)
    if n=="drum_motor": s=s.fuse(ycyl(12,457,484,*MOT),ycyl(17,483.3,491.6,*MOT)).clean()   # 축 Ø10 은 늘 도는 굽힘 118~139 MPa (shaft27.py) 라 Ø12, 목 Ø17
    if n=="drum_motor_pulley": s=s.cut(ycyl(12,450,490,*MOT))
    if n=="defl_pulley_bracket":   # 받침 판 3.0 -> 4.5; 축 (생산기술 09:27): 앞 끝 y462, 멈춤 고리 홈 Ø11.5 y464.2~465.3, 베어링 뒤 어깨 Ø16 y473.3~
        s=s.fuse(s.intersect(box(540,660,485.2,488,250,320)).translate(V(0,-1.5,0))).fuse(ycyl(16,473.3,484,*IDL)).cut(ycyl(20,450,462,*IDL)).cut(ytube(20,11.5,464.2,465.3,*IDL)).clean()
    if n=="defl_pulley": s=s.fuse(ycyl(30,457,482,*IDL)).cut(ycyl(26,456,483,*IDL)).cut(ycyl(28,465.3,473.3,*IDL)).clean()   # 베어링을 넣고 사출: 앞뒤 안턱 Ø26, 벨트 가운데 y469.3
    if n=="lint_housing":   # 온도 머리 받침 둘을 앞벽에 (인증 339·생산기술 11절): 화재 Ø6.7 x470, 출구 + 퓨즈 홈 14.4 x 6.8 x480.8~495.2, z257.5. 기둥 넷은 바깥 (받침 둘, 벽 커넥터 둘). 필터 밑 멈춤 턱은 24인치 것 (x165~185, 440~460, z262)
        s=s.fuse(*[ycyl(8,51.5,62,x,271) for x in(470,488)],*[ycyl(7,54.6,62,x,266.7) for x in(460,502.7)])
        s=s.cut(*[ycyl(3.3,51,60.5,x,271) for x in(470,488)],*[ycyl(2.5,54,60.5,x,266.7) for x in(460,502.7)],sloty(61,65,0),ycyl(6.7,61,65,470,257.5),box(455,461,59,61.5,259,262.6)).fuse(*[ycyl(2.4,60.2,62,x,256.5) for x in(460,502.7)]).clean()   # 벽 커넥터가 돌지 않게 하는 꼭지 둘
    if n in("ui_carrier_fr","key_mat"):   # 27인치 세탁기와 같은 부품: 세탁기 앞 가로대 기둥에 M3 넷 (건조기에서는 빈 구멍). 키 매트는 나사 머리 자리만 비움
        for x,z in((272,924),(272,972),(624,924),(624.3,972)): s=s.cut(ycyl(3.4 if n=="ui_carrier_fr" else 7.,-1,20,x,z))
        s=s.clean()
    if n=="motor_swing_wire_guard": s=s.cut(box(640.,640.51,655.01,720.5,118,162))   # 코일 Ø40 과 틈 0.5 -> 1.0 (벽 1.0)
    if n=="motor_swing_plate":   # QA 09:21: 떨림이 19.9 Hz 를 넘을 때 다는 무게 추의 M4 탭 셋. 자리 x573~588 z75~175, x588~640 z73~93, y458~484 는 비워 둘 것
        for x,z in((580.5,88),(580.5,135),(630,83)): s=s.cut(ycyl(3.3,480,490,x,z))
    if n=="evap_side_foam_1": s=s.fuse(box(179.7,181.01,202.8,208.3,36,245)).clean()
    if n=="ts_R_gasket": s=s.fuse(box(490,490.8,208.4,209.45,37,244))
    if n=="evaporator":   # 왼 관판 위 앞 모서리 C2
        w=cq.Workplane("YZ",origin=(199,0,0)).polyline([(149,221.9),(149,225),(152.1,225)]).close().extrude(4).val()
        s=cq.Compound.makeCompound([k.cut(w) if abs(k.BoundingBox().xmin-200.7)<.05 and k.BoundingBox().xmax<202.1 else k for k in s.Solids()])
    if n=="base_doubler_cmp": s=s.cut(zcyl(24,10,25,641,45))
    return s
MAT27=dict(label_manual="ISO 7000-0790 기호 18 x 18, 검은 띠에 흰색 직접 인쇄 (라벨 아님)",fire_sense_header="벽 커넥터 2핀 빨강 V-0, 빼는 힘 2~4 N (새것, 70 도 500시간 뒤), 서랍식 금도금 (±0.5 떠 있음), 끊기는 거리 2.0~4.0 (가운데 3.0), 걸쇠 없음",out_sense_header="벽 커넥터 4핀 흰색 V-0, 빼는 힘 4~8 N (새것, 70 도 500시간 뒤), 서랍식 금도금 (퓨즈-접지-퓨즈-NTC), 끊기는 거리 2.0~4.0 (가운데 3.0), 걸쇠 없음",band_clip_x4="SUS301 0.4 스프링 집게 넷, 앞판 뒤에 점용접, 띠는 곧게 당겨 뺌",fire_header_screw="PT 3x8",out_header_screw="PT 3x8",fire_sense_holder="PBT-GF30 V-0 (열변형 150 도 이상), 묶음: 화재 NTC 혼자 (NTCLE203E3103SB0, 턱 Ø6.5), V-0 실리콘으로 굳힘. 코는 필터 집 벽 안쪽 면보다 튀어나오지 않음 (인증 341절)",out_sense_holder="PBT-GF30 V-0 (열변형 150 도 이상), 묶음: 117 도 퓨즈 (턱 Ø6.5 한쪽 깎음) + 드럼 출구 NTC (NTCLE100E3152GB0, 턱 Ø7.5), V-0 실리콘으로 굳힘. 코는 필터 집 벽 안쪽 면보다 튀어나오지 않음 (인증 341절)",fire_sense_screw="PT 4x10 머리 Ø8 (0.9 N·m, 시험 뒤 푸는 토크 0.3 이상)",out_sense_screw="PT 4x10 머리 Ø8 (0.9 N·m, 시험 뒤 푸는 토크 0.3 이상)",fire_sense_foam="HF-1 닫힌 구멍 폼 1.5 를 1.0 으로 눌림",out_sense_foam="HF-1 닫힌 구멍 폼 1.5 를 1.0 으로 눌림",motor_swing_spring_legs="스프링과 한 몸, Ø7.0, 꺾는 안쪽 R 10 이상",motor_swing_spring="비틀림 스프링 Ø7.0, 바깥 40, 9바퀴, 률 26 N·m/rad, 돌림힘 +13/0/-13도 27.0/32.9/38.8 N·m (전수 ±8 %). 실리콘 크롬 오일 템퍼선 (ASTM A401), 세기 1,750 MPa 이상 보증 (로트 성적서). 아연 전기 도금 금지, 길들이기 전수. 시험: 상온 -13도 가운데 ±2.1도 20만 번 2 % 이하, 80 도 168시간 4 % 이하, 이어서 합 6 % 이하",defl_bearing="6001-2Z, 풀리에 넣고 사출",defl_ring="멈춤 고리 DIN 471-12x1",label_copy="PET 라벨 0.2 (UL 969), 문 구멍 아래 ±42도",defl_pulley_bracket="SPCC 냉연 강판 4.5 + 축 Ø12 용접 + 클린치 너트 M5 둘 (S-M5-2)",drum_motor_pulley="Al 10PJ 유효 Ø20, 안 Ø12 압입",drain_seal="PC 필름 V-0 또는 VTM-0 (점착제 포함) 0.25 Ø13, 아크릴 점착 (안 쓰는 물 구멍을 앞판 뒤에서 막음; 문 방향 바꿈 묶음과 보수 앞판에 두 장씩, 보강 상자를 달기 전에 붙임)",ebox_lid_window="투명 PC 필름 V-0 0.25, 아크릴 점착 (버스 전압 표시등 창)",ebox_lid_bush="EPDM 50도 V-0 갈라진 부싱 (선 Ø6, 구멍 Ø8.5)",drum_belt="EPDM 폴리V 10PJ 대전 방지 (ISO 1813), Ø20 풀리에서 허용 500 N 이상 (페라이트 모터 2.65 A, QA 2027-01-02 확정)",cover_clip_x4="STS301 강한 급 0.2 접은 스프링 클립, 덮개 살에 눌러 끼움 (넷 같은 부품)",cover_foam_x2="회색 무른 닫힌 구멍 폼 3.5 +-0.3 (틈 2.5 로 눌림, 25 % 눌림에 25 kPa 이하), 아크릴 점착 (실리콘 금지), 덮개 공급사가 붙여 옴",hose_overflow="실리콘 모양 잡아 굳힌 위 토막 Ø15/12, 관에 끼우는 끝 안지름 13.4 ±0.15 (PP 관 Ø14 에 조임 0.6)",hose_overflow_pipe="PP 관 Ø14/12 x520 (곧은 데)",hose_overflow_bot="실리콘 모양 잡아 굳힌 아래 토막 Ø15/12, 관에 끼우는 끝 안지름 13.4 ±0.15 (PP 관 Ø14 에 조임 0.6)",bowl_sleeve_x6="강 통 아연 도금 Ø6.5/4.5 x15.45 (조임 힘을 수지 대신 받음, 세탁기와 공통)",hinge_fixed="형강 절단·가공 (550 MPa 급) + 도금, 눈은 바깥 18",hinge_pin="STS304 냉간 인발 Ø10 h7 x192 (항복 500 MPa 이상 성적서), 눌림 나사 둘레 홈 폭 5 깊이 0.5 벽 30도 (±89.5), 끝 2 mm 는 Ø9.0 으로 비스듬히, 겉은 맨 쇠 (접지 길), 양 끝 M4 깊이 8",hinge_bush_1="기름 밴 소결 청동 Ø10/12 턱 Ø14 x1.25, 전체 15.25",hinge_bush_2="기름 밴 소결 청동 Ø10/12 턱 Ø14 x1.25, 전체 15.25",
 guard_sleeve_x2="강 통 아연 도금 Ø8/5.3 x3.1 (막이 안; 나사가 쇠를 누르고 막이는 0.1 만 눌림)",hinge_contact_x2="STS301 강한 급 0.15 x 폭 5.5, 물결 다섯의 C 꼴 접점 고리 (고정 눈 안 ±61~67, Ø12 턱과 부시가 가둠): 접지 길",hinge_door="강판 3.0 420급 + 이음매 없는 강관 18/10 x12 둘 용접, 용접 뒤 전착, 한 번에 리머",plug_lock_screw_top="M4 눌림 나사 길이 6.5 (핀 홈에 걸림, 1.5 N·m, 나일론 패치, 맨 금속)",plug_lock_screw_bot="M4 눌림 나사 길이 6.5 (핀 홈에 걸림, 1.5 N·m, 나일론 패치, 맨 금속)",pin_plug_1="POM 흰색 Ø12 x5.6, M3 관통 (빼는 나사산)",pin_plug_2="POM 흰색 Ø12 x5.6, M3 관통 (빼는 나사산)")
RE24=json.load(open(HP+"/out/parts.json"))
def sloty(y0,y1,g):   # x480.8~495.2, z254.1~260.9 둥근 끝 홈 (g 만큼 작게)
    h=3.4-g; return box(484.2,491.8,y0,y1,257.5-h,257.5+h).fuse(ycyl(2*h,y0,y1,484.2,257.5),ycyl(2*h,y0,y1,491.8,257.5)).clean()
SENS=dict(ntc_fire=470.,thermal_fuse=484.5,ntc_air_out=491.5)
def out_holder():
    """출구 NTC + 117 °C 퓨즈 받침 (V-0): 몸 깊이 11, 위 귀에 앞에서 나사 하나, 오른 날개에 벽 커넥터로 꽂히는 핀 넷"""
    s=box(477.7,498.,49.5,60.5,253.5,263).fuse(sloty(60,63.9,.15),box(483,493,49.5,51.5,263,276),box(497.9,507.5,49.5,53.5,254,262))
    s=s.cut(ycyl(4.3,49,52,488,271),*[ycyl(5.15,49,64,x,257.5) for x in(484.5,491.5)],ycyl(6.7,49,52,484.5,257.5),ycyl(6.7,49,52,491.5,257.5))
    return s.fuse(*[ycyl(1,53,58,499.8+2*k,257.5) for k in range(4)])
def fire_holder():
    """화재 NTC 혼자 받침 (V-0): 코 Ø6.5, 위 귀에 앞에서 나사 하나, 왼 날개에 핀 둘"""
    s=box(464.5,476.4,49.5,60.5,253.5,263).fuse(ycyl(6.5,60,63.9,470,257.5),box(465,475,49.5,51.5,263,276),box(456,464.6,49.5,53.5,254,262))
    return s.cut(ycyl(4.3,49,52,470,271),ycyl(5.15,49,64,470,257.5),ycyl(6.7,49,52,470,257.5)).fuse(ycyl(1,53,58,458.75,258.5),ycyl(1,53,58,461.25,258.5))
def header(x0,x1,c,zc): return lambda: box(x0,x1,53.6,61.48,254,263).fuse(box(x0,x1,52,54.5,262.,270.2)).cut(box(x0+1.2,x1-1.2,53,58.6,zc-1.6,zc+1.6),ycyl(3.4,51,55,c,266.7),ycyl(2.8,59.9,62,c,256.5)).clean()
def psc(d,L,hd,hh,y,x,z): return lambda: ycyl(d,y,y+L,x,z).fuse(ycyl(hd,y-hh,y,x,z))
def fire_foam(): return box(464.5,476.4,60.52,61.48,253.5,263).cut(ycyl(7.1,60,62,470,257.5))
def out_foam(): return box(477.7,498,60.52,61.48,253.5,263).cut(sloty(60,62,-.2)).cut(box(497.95,499,60,62,253,264))
SPLIT={"fire_sense_holder":fire_holder,"out_sense_holder":out_holder,"fire_sense_foam":fire_foam,"out_sense_foam":out_foam,"fire_sense_screw":psc(3.9,10,8,2.6,49.5,470,271),"out_sense_screw":psc(3.9,10,8,2.6,49.5,488,271),
 "fire_sense_header":header(456,464,460,258.5),"out_sense_header":header(498.05,507.5,502.7,257.5),"fire_header_screw":psc(2.9,8,5.6,2.,52,460,266.7),"out_header_screw":psc(2.9,8,5.6,2.,52,502.7,266.7)}
def sensor(n): return ycyl(5,54,78,SENS[n],257.5)
def post_veil():
    """문 고리 뒤 나사 기둥 (반지름 259) 이 옆에서 점으로 보이지 않게 바깥을 잇는 얇은 테 (디자인 01-02): 살 0.8, 경첩 쪽 +-40도는 비움, 끝은 50 -> 40도에 걸쳐 y-19.8 -> -23.2 로 낮춤"""
    c,s_=math.cos(math.radians(40)),math.sin(math.radians(40))
    r=ytube(526.8,525.2,-26.5,-19.8,CX,530).cut(cq.Workplane("XZ",origin=(0,10,0)).polyline([(CX,530),(CX+500*c,530+500*s_),(CX+500*c,530-500*s_)]).close().extrude(60).val())
    q=math.sqrt(.5); h=263*math.sin(math.radians(5))
    for g in(1,-1):
        w=cq.Workplane(cq.Plane(origin=(CX+250*q,0,530+g*250*q),xDir=(-q,0,g*q),normal=(q,0,g*q)))
        r=r.cut(w.polyline([(h,g*19.8),(-h-6,g*(23.2+.45)),(-h-6,g*5),(h,g*5)]).close().extrude(20).val())
    return r
RIBS=((172,922),(655,922),(217,974),(655,974))
def band_clip():
    """스프링 강판 0.4 집게 넷: U 꼴로 살을 묾, 앞판 뒤에 붙는 혀 (아래 둘은 위로, 위 둘은 아래로)"""
    o=[]
    for x,z in RIBS:
        u=1 if z<950 else -1; a=lambda p,q:(min(z+u*p,z+u*q),max(z+u*p,z+u*q))
        o.append(union(box(x-5,x+5,.8,1.2,*a(.4,7.)),box(x-5,x+5,.8,9.8,*a(.4,.8)),box(x-5,x+5,1.6,9.8,*a(-.8,-.4)),box(x-5,x+5,9.4,9.8,z-.8,z+.8)))
    return cq.Compound.makeCompound(o)
def lid_window(): return box(96.5,111.5,222.,234.,152.,152.25)   # 버스 전압 표시등 창 Ø8 (104, 228) 을 덮음, 둘레 Ø4 측정 구멍은 안 가림
def lid_bush():
    """저압 센서 선 (굵기 6) 구멍 Ø8.5 의 갈라진 고무 부싱: 선에 끼운 뒤 구멍에 밀어 넣음"""
    s=union(ztube(8.4,6.,149.8,153.2,60,280),ztube(12.,6.,149.3,150.9,60,280),ztube(12.,6.,152.1,153.7,60,280)).cut(box(50,60,279.8,280.2,149,154))
    return s
def one(n):
    try:
        s=sensor(n) if n in SENS else None if n in("door_frame","hinge_glass_pad","hinge_contact_x2","guard_sleeve_x2","bowl_sleeve_x6","cover_foam_x2","cover_clip_x4","ebox_lid_window","ebox_lid_bush","drain_seal","defl_bearing","defl_ring","fire_sense_holder","fire_sense_screw","fire_sense_foam","out_sense_holder","out_sense_screw","out_sense_foam","fire_sense_header","out_sense_header","fire_header_screw","out_header_screw","band_clip_x4") else redraw(n) if n in REDRAW else conv(n)
        if n=="siphon_vent": s=s.translate(V(0,136,0))
        s=post(n,s) if s else s
        if BOWL and n in("door_bowl","door_ring"): s=cq.importers.importStep(HERE+f"/from_design/{n}.step").val()   # 디자인 bowl_fix/in27 (내 door540 고리 위에 만든 것): 고리를 다시 그리면 그쪽 make.py 27 도 다시 돌릴 것
        if FRAME and n in("door_frame","hinge_glass_pad","hinge_door","latch_hook","door_ring","door_bowl"):   # 문 강판 보강 (door_frame.py)
            import door_frame as df
            s=df.frame() if n=="door_frame" else df.pad(df.plate(redraw("hinge_door"))) if n=="hinge_glass_pad" else df.plate(s) if n=="hinge_door" else cq.importers.importStep(HERE+"/base24/latch_hook27.step").val() if n=="latch_hook" else df.bowl(s) if n=="door_bowl" else df.ring(s,cq.importers.importStep(HERE+"/base24/latch_hook27.step").val())
        import hinge10 as hg   # 경첩 Ø10 꼴
        HG={"bowl_sleeve_x6":lambda:cq.Compound.makeCompound([ytube(6.5,4.5,-23.4,-8.,x,z) for x,z in __import__("door_frame").BOWL]),"hinge_fixed":hg.fixed,"hinge_pin":hg.pin,"hinge_contact_x2":hg.contacts,"hinge_bush_1":lambda:hg.bushes()[1],"hinge_bush_2":lambda:hg.bushes()[0],"hinge_barrel_1":lambda:hg.barrels()[0],"hinge_barrel_2":lambda:hg.barrels()[1],
            "cover_foam_x2":hg.foam,"cover_clip_x4":hg.cclips,"ebox_lid_window":lid_window,"ebox_lid_bush":lid_bush,**SPLIT,"band_clip_x4":band_clip,"defl_bearing":lambda:ytube(28,12,465.3,473.3,*IDL),"defl_ring":lambda:ytube(17,11.6,464.25,465.25,*IDL).cut(box(588.5,593.5,464,466,284,300)),"drain_seal":lambda:__import__("hinge10").yc(13.,5.8,6.05,599.,505.25),"pin_plug_1":lambda:hg.plugs()[0],"pin_plug_2":lambda:hg.plugs()[1],"guard_sleeve_x2":hg.gsleeves,"plug_lock_screw_bot":lambda:hg.sets()[0],"plug_lock_screw_top":lambda:hg.sets()[1]}
        if n in HG: s=HG[n]()
        # 24인치에는 뚫려 있는데 새로 그리거나 늘이며 빠졌던 작은 자리 셋 (2027-01-02 08:0x, 20 mm3 아래라 검사에 묻혀 있던 것)
        if n=="base_pan":   # 앞 모서리 둘을 앞판 R8 안쪽 (R7.1) 에 맞춰 둥글게, 세운 벽 1.2 를 모서리까지 이음
            for xc,a_,b_ in((8,0,8),(W-8,W-8,W)):
                k=box(a_,b_,0,8,16,61); s=s.cut(k.cut(ztube(14.2,.01,15,62,xc,8))).fuse(ztube(14.2,11.8,20,33,xc,8).intersect(k))
            s=s.clean()
        if n=="base_pan": s=s.cut(box(250.8,255.2,731.8,736.2,15,24)).cut(box(315.8,320.2,731.8,736.2,15,24))   # 송풍 뒤 하우징 발 둘
        if n=="front_bulkhead": s=s.cut(box(9.5,14.5,58,62,837.5,842.5)).cut(box(122.5,127.5,58,62,897.5,901))   # 물통 하우징 앞 걸이 둘
        if n=="sump_cover": s=s.cut(box(170.4,173.6,374.,377.8,81.5,84.5))   # 펌프 걸이
        if n=="finger_guard": s=hg.guard(s)
        if n=="finger_guard": s=cq.importers.importStep(HERE+"/from_design/finger_guard27_s2n1d.step").val()   # 디자인이 다듬은 꼴 그대로 (2027-01-02 05:49): hg.guard 꼴에서 가운데 높이 +-29.5 를 낮추고 뒤를 팜. 나머지 높이는 hg.guard 와 같음을 확인
        if n=="hinge_tap_1": s=hg.tap(s)
        # 조작부 띠 걸쇠: 띠 뒤 살 0.8 x 12 x 9 넷 (세탁기와 같은 띠), 앞판 홈을 지나 앞판 뒤에 점용접한 스프링 강판 집게가 묾. 윗판은 옆으로 밀어 떼므로 윗판 턱 (z982.2) 은 안 건드림
        if n=="band_control_homelip": s=s.fuse(*[box(x-6,x+6,-.2,9,z-.4,z+.4) for x,z in RIBS])
        if n=="front_panel": s=s.cut(*[box(x-7,x+7,-1,2,z-1.4,z+1.4) for x,z in RIBS])
        if n=="door_ring": s=s.fuse(post_veil())   # clean() 은 이 꼴에서 안 끝남
        if n=="door_seal_soft": s=s.cut(cq.Solid.makeBox(40,9,1060,V(530,0,0)).cut(hg.inner(1)))   # 오목 안쪽 끝의 비탈 위에 앉음
        if n=="hinge_tap_2": s=hg.clip(s)
        if n=="blank_cover": s=hg.cover(s)
        if n=="door_catch":   # 바닥을 앞으로 2도 기울임 (인증 318-3) + 앞 벽 꼭지 바깥 Ø6.2 안 Ø4.5 앞으로 1.5 (생산기술: 집과 앞판 사이로 새지 않게). 반대쪽 문용은 꼭지가 위에 있는 짝 부품 (금형 조각 갈아 끼움)
            w=cq.Workplane("YZ",origin=(56,0,0)).polyline([(8.9,502.5),(27.1,502.5),(27.1,503.64),(8.9,503.)]).close().extrude(61.8).val().intersect(box(54.4,119.4,5.9,27.1,500,560))
            s=s.fuse(w,hg.yc(6.2,4.4,6.5,*hg.DRAIN)).cut(hg.yc(4.5,4,10,*hg.DRAIN)).clean()
        if n=="front_panel": s=s.cut(hg.yc(7,4,7,*hg.DRAIN))   # 문을 반대로 달 때의 짝은 아래 줄
        if n=="front_panel": s=s.cut(hg.yc(7,4,7,W-hg.DRAIN[0],hg.DRAIN[1]))   # QA 강도는 door540m 결과 전까지 확인 전 (09:14 값은 Ø6 모형), 안 쓰는 쪽은 뒤에서 drain_seal 로 막음
        if n=="hinge_door": s=hg.eyes(s)
        if n=="glass_foam": [s:=s.cut(m) for m in hg.pm(lambda: hg.pxz(hg.earp(.5),-32.,-24.))]   # 경첩판 혀 자리
        if n=="door_trim": s=hg.door_gap(s.cut(hg.barrels()[0]).cut(hg.barrels()[1])).cut(hg.trimend()).cut(hg.trimcore())
        if n=="door_trim":   # 늘리면서 2.7 로 커진 나사 구멍을 2.4 로 되돌림
            for a in(-165,-135,-105,-75,-45,-26,26,45,75,105,135,165): x,_,z=_pol(259.,a,0); s=s.fuse(ytube(3.2,2.4,-32.4,-26.2,x,z))
        if not s.isValid(): s=s.fix()
        cq.exporters.export(cq.Workplane(obj=s),OUT+f"/{n}.step")
        b=s.BoundingBox(); return n,dict(bb=[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)],vol_cm3=round(sum(q.Volume() for q in s.Solids())/1e3,2),solids=len(s.Solids()),valid=s.isValid())
    except Exception as e: return n,dict(err=repr(e)[:200])
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    DROP={"control_skin","skin_tape","door_band","guard_sleeve_1","guard_sleeve_2","hinge_contact_1","hinge_contact_2","wash_grommet","wash_grommet_plug"}|{n for n in RE24 if n.startswith(("ring_sleeve_","hose_overflow_bend_","hose_overflow_pipe_"))}   # 디자인 19:36 UTC: 문 위 흰 덧판 줄을 없앰. 덧판 뒤 앞판은 막힌 판이라 오른쪽은 앞판 한 장으로
    names=sys.argv[1:] or sorted(set(RE24)-DROP)+["drawer_skin","ring_sleeve_x4"]+["door_frame","hinge_glass_pad"]*FRAME+["cover_foam_x2","cover_clip_x4","ebox_lid_window","ebox_lid_bush","drain_seal","defl_bearing","defl_ring","fire_sense_holder","fire_sense_screw","fire_sense_foam","out_sense_holder","out_sense_screw","out_sense_foam","fire_sense_header","out_sense_header","fire_header_screw","out_header_screw","band_clip_x4","hinge_contact_x2","guard_sleeve_x2","bowl_sleeve_x6","hose_overflow","hose_overflow_pipe","hose_overflow_bot"]; un=[n for n in names if n not in REDRAW and n not in("hinge_contact_x2","guard_sleeve_x2","bowl_sleeve_x6","cover_foam_x2","cover_clip_x4","ebox_lid_window","ebox_lid_bush","drain_seal","defl_bearing","defl_ring","fire_sense_holder","fire_sense_screw","fire_sense_foam","out_sense_holder","out_sense_screw","out_sense_foam","fire_sense_header","out_sense_header","fire_header_screw","out_header_screw","band_clip_x4") and not rule(n)]; print("표에 없는 부품",un)
    pj=HERE+"/parts.json"; R_=json.load(open(pj)) if sys.argv[1:] and os.path.exists(pj) else {}
    with ProcessPoolExecutor(4) as ex:
        for n,r in ex.map(one,[n for n in names if n not in un],chunksize=3 if len(names)>40 else 1):
            kind="새로 그림" if n in REDRAW or n in MAT27 else ("그대로 옮김" if not any(m[1] for m in rule(n)) else "늘임")
            o=RE24.get(n) or dict(material="강 통 아연 도금" if n=="ring_sleeve_x4" else "강판 1.6 (340 MPa 급) 무광 검정 전착, 경첩판에 레이저 겹침 용접" if n=="door_frame" else "EPDM 70도 1.0 검정, 접착" if n=="hinge_glass_pad" else "PC/ABS 흰색",module="M7" if n in("ring_sleeve_x4","door_frame","hinge_glass_pad","hinge_contact_x2","guard_sleeve_x2","bowl_sleeve_x6","cover_foam_x2","cover_clip_x4","ebox_lid_window","ebox_lid_bush","drain_seal","defl_bearing","defl_ring","fire_sense_holder","fire_sense_screw","fire_sense_foam","out_sense_holder","out_sense_screw","out_sense_foam","fire_sense_header","out_sense_header","fire_header_screw","out_header_screw","band_clip_x4") else "M6",kind="custom",volume_cm3=None); R_[n]=dict(r,how=kind,material=o.get("material"),module=o.get("module"),kind=o.get("kind"),vol24=o.get("volume_cm3")); R_[n].update(material=MAT27.get(n,R_[n]["material"]))
            if "err" in r or not r.get("valid"): print(n,r)
    R_["fan_impeller_FC170x80"]["name27"]="fan_impeller_FC170x105"   # 도면·주문 이름 (생산기술: 24인치와 섞이지 않게). 파일 이름은 24인치 짝 맞춤용으로 그대로
    NA=" / 북미판 PP V-0 (무할로겐, 가장 얇은 살 성적), 그 밖 HB40"; V0="PP V-0 무할로겐, 모든 시장 한 품번 (>PP-FR<)"   # 난연 (인증 319절, 2027-01-02 08:27; 품번 나누기는 구매 module_cost.json NA_V0_fire_containment)
    for n_,m_ in dict(door_catch="PA66 V-0 (인증 318-3절)",rear_duct="PP-T20 내열"+NA,fan_housing_front="PP-T20"+NA,fan_housing_rear="PP-T20"+NA,lint_housing=V0,lint_filter=V0+" + STS304 #80 망",plinth_filter_cassette=V0,tank_housing=V0,overflow_groove=V0+", 물통 집과 같은 수지",overflow_funnel=V0+", 물통 집과 같은 수지",door_switch="선 몰딩 IP67, 누르면 닫힘, 5 V 1 mA 급 (Omron D2HW-BR 계열 또는 같은 조건; 몸통 꼴은 24인치 걸쇠 집과 함께 바꿀 것)",door_hall="TLE4964 기판 + 선 끝 10 mm 까지 에폭시·우레탄 굳힘 V-0 (실리콘 금지, 센서 면 0.3 이하)").items():
        if n_ in R_: R_[n_]["material"]=m_
    json.dump(R_,open(pj,"w"),ensure_ascii=False,indent=0); json.dump(FS,open(HERE+"/fasteners.json","w"),ensure_ascii=False,indent=0)
    from collections import Counter; print(len(R_),Counter(v["how"] for v in R_.values()),open(HERE+"/belt.json").read() if os.path.exists(HERE+"/belt.json") else "")
