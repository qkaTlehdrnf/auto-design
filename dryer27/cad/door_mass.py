"""Ø540 문 묶음: 부품별 재료·탄성 값·무게, 무게 가운데, 경첩 축에서 먼 팔. 움직이는 쪽과 멈춘 쪽을 나눔 (밀도·E 는 책 값, 공급사 값 아님)"""
import cadquery as cq,json
H="/mnt/project-files/dryer27/cad/parts/"; P=json.load(open("/mnt/project-files/dryer27/cad/parts.json"))
# 이름: (밀도 g/cm3, E MPa)
M=dict(door_ring=(1.12,2200),door_frame=(7.85,206000),hinge_glass_pad=(1.2,6),door_trim=(1.12,2200),door_lens=(2.5,70000),door_bowl=(1.20,2350),door_gasket=(1.15,3),glass_foam=(.3,.5),glass_pads=(.3,.5),glass_tape=(1.0,5),door_magnet=(7.5,160000),latch_hook=(1.37,7500),hinge_door=(7.85,206000),ring_sleeve_x4=(7.85,206000),hinge_barrel_1=(1.14,2500),hinge_barrel_2=(1.14,2500),bowl_sleeve_x6=(7.85,206000),hinge_pin=(7.9,193000),pin_plug_1=(1.41,2700),pin_plug_2=(1.41,2700),plug_lock_screw_top=(7.85,206000),plug_lock_screw_bot=(7.85,206000))
F=dict(hinge_bush_1=(6.5,100000),hinge_bush_2=(6.5,100000),guard_sleeve_x2=(7.85,206000),hinge_contact_x2=(7.9,193000),hinge_fixed=(7.85,206000),hinge_tap_1=(7.85,206000),finger_guard=(1.14,2500),door_seal_soft=(.3,.5),front_panel=(7.85,206000),door_catch=(1.14,2500),front_lip_ring=(7.75,200000),hinge_tap_2=(7.85,206000),blank_cover=(1.05,2200),door_switch=(1.2,0),door_hall=(1.2,0))
def go(D):
    L=[];t=0;c=[0,0,0]
    for n,(r,e) in D.items():
        m=0;q=[0,0,0]
        for v in cq.importers.importStep(H+n+".step").vals():
            for s in v.Solids(): w=s.Volume()*r/1000; k=s.Center(); m+=w; q=[a+w*b for a,b in zip(q,k.toTuple())]
        t+=m;c=[a+b for a,b in zip(c,q)]; L.append(f"| {n} | {(P[n]['material'] or '-')[:34]} | {r} | {e:,} | {m:,.0f} |")
    return L,t,[a/t for a in c]
a,t,c=go(M); b,_,_=go(F); p=P["hinge_pin"]["bb"]; px,py=(p[0]+p[1])/2,(p[2]+p[3])/2
t2=t+4*2.0; left=P["door_trim"]["bb"][0]; hz=(P["hinge_bush_1"]["bb"][4]+P["hinge_bush_1"]["bb"][5])/2,(P["hinge_bush_2"]["bb"][4]+P["hinge_bush_2"]["bb"][5])/2
o=["","## 처짐 해석용 (door_mass.py, 밀도·E 는 책 값)","### 문과 함께 도는 것","| 부품 | 재료 | 밀도 g/cm³ | E MPa | 무게 g |","|---|---|---|---|---|",*a,f"| 나사 scr_hdoor 넷 + 갈고리 나사 둘 | 강 | 7.85 | 206,000 | 약 10 |",f"| **합** | | | | **{t+10:,.0f}** |","","### 멈춘 쪽 (받침)","| 부품 | 재료 | 밀도 | E | 무게 g |","|---|---|---|---|---|",*b,"",
f"- 무게 가운데 (닫힌 문): x {c[0]:.1f}, y {c[1]:.1f}, z {c[2]:.1f}. 경첩 축: x {px:.1f}, y {py:.1f}. 축에서 가운데까지 {px-c[0]:.0f} mm.",
f"- **경첩 축에서 문 가장 먼 끝까지 {px-left:.1f} mm** (테 왼쪽 끝 x{left}). 걸기 시험 (인증 277절): 150 N 이면 {150*(px-left)/1000:.0f} N·m, 220 N 이면 {220*(px-left)/1000:.0f} N·m, 문 무게 몫 {(t+10)*9.81e-3*(px-c[0])/1000:.1f} N·m.",
f"- 부시 가운데 높이 z{hz[0]:.1f} / {hz[1]:.1f}, 사이 {hz[1]-hz[0]:.1f} mm. 경첩 고정 나사 M5 넷: (600.5, 485·575) (590.5, 442·618).",
"- 묶인 자리: 고리~경첩판 = M5 넷 + 강 통 (조임 3.5 N·m, 판 탭 물림 3.0), 핀~문 쪽 눈 = M4 눌림 나사 둘, 고정 팔~앞판~hinge_tap_1 = M5x14 넷. 유리는 glass_tape·foam·pads 로만 고리·테에 붙음 (접착 강성은 모름). 사발은 고리에 나사 여섯으로 고정. 앞판은 둘레를 묶어 함께 넣을 것.","- 실제로 모르는 값: PC/ABS·PA66 의 습도·온도에 따른 E, 테이프 강성, 유리 둘레 실제 눌림."]
print("\n".join(o)); open("/mnt/project-files/dryer27/cad/door_mass.md","w").write("\n".join(o)+"\n")
