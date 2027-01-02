"""붙드는 것 없는 부품 표 (QA 규칙). 부품마다 나사 (screws.json) 나 아래 표의 방법을 적고, 그 상대와의 거리를 CAD 에서 잼 (나사 없는 것만). 아무 것도 없으면 '없음'. 결과 calc/fixing.md"""
import json,cadquery as cq
J=json.load(open('cad/parts.json')); SC=json.load(open('cad/screws.json')); L=lambda n,c={}: c.setdefault(n,None) or c.__setitem__(n,cq.importers.importStep(f'cad/parts/{n}.step').val()) or c[n]
T={}
for s in SC:
    for n in list(s['clamp'])+[s['into']]: T.setdefault(n,set()).add(s['name'])
M={'door_lock_roof':('잠금에 걸쇠','door_lock'), # 부품: (방법, 상대)
'drum_front':('말아 물림','drum_shell'),'drum_back':('말아 물림','drum_shell'),'tub_gasket':('홈에 눌림','tub_front'),'bearing_housing':('인서트 사출','tub_rear'),'bearing_front':('압입','bearing_housing'),'bearing_rear':('압입','bearing_housing'),'shaft_seal':('압입','bearing_housing'),
'door_gasket':('홈 + 조임 고리 둘','front_panel'),'gasket_ring_front':('스프링','door_gasket'),'gasket_clamp_tub':('스프링','door_gasket'),'hose_gasket':('끼움 + 선 조임쇠','tub_front'),'ntc_water':('고무 마개','tub_front'),'motor_pulley':('압입','motor'),'motor':('귀를 인서트 둘과 M8 로','insert_motor_1'),'belt':('제 장력','motor_pulley'),
**{f'foot_{i}':('M10 잠금 너트','base_pan') for i in(1,2,3,4)},'kick_latch_1':('반의 반 바퀴, 날개가 바닥판 앞 턱 뒤','base_pan'),'kick_latch_2':('반의 반 바퀴, 날개가 바닥판 앞 턱 뒤','base_pan'),'kick_flap':('걸쇠 둘','kick_latch_1'),'front_strip':('클린치','base_pan'),'belt':('제 장력','motor_pulley'),
'hinge_pin':('눌림 나사','pin_plug_1'),'hinge_bush_1':('눈에 압입','hinge_fixed'),'hinge_bush_2':('눈에 압입','hinge_fixed'),'hinge_barrel_1':('끼움','hinge_door'),'hinge_barrel_2':('끼움','hinge_door'),'pin_plug_1':('끼움','hinge_pin'),'pin_plug_2':('끼움','hinge_pin'),'plug_lock_screw_top':('M4 나사산','hinge_door'),'plug_lock_screw_bot':('M4 나사산','hinge_door'),'hinge_contact_x2':('핀에 끼움','hinge_pin'),'hinge_glass_pad':('접착','hinge_door'),'guard_sleeve_x2':('M5 가 지남','finger_guard'),'door_lens':('접착 (건조기 표)','door_trim'),
'door_bowl':('누름 테·채널 사이','glass_seal'),'glass_seal':('눌림','door_inner'),'bowl_sleeve_x6':('나사가 지남','door_ring'),'glass_rest':('통 둘을 벌려 박음','glass_post_x2'),'glass_post_x2':('나사 둘이 지남','hinge_door'),'overflow_trough':('통 밑 레일 + 걸쇠','dispenser_box'),'hose_inlet':('끼움 + 스프링 조임쇠 둘','inlet_valves'),'hose_drain':('펌프 꼭지 조임쇠, 뒤판 구멍 고무 테','pump'),'hose_emergency':('펌프 꼭지 + 조임쇠, 바닥판 C 집게','pump'),'heater_cover':('M5 너트','nut_hcover'),'nut_hcover':('나사산','heater'),'band_control':('뒤 살 넷을 스프링 집게가 묾','band_clip_x4'),'band_clip_x4':('점용접','rail_front'),'pump_grommet_x2':('바닥판 받침 구멍에 끼움','base_pan'),'earth_tab':('점용접 둘','door_inner'),
'hose_disp':('끼움 + 조임쇠','dispenser_box'),'hose_sump':('끼움 + 조임쇠','pump'),'hose_overflow':('끼움','overflow_trough'),'drawer':('통의 레일','dispenser_box'),'drawer_front':('서랍에 걸림','drawer'),'knob':('축에 끼움','knob_seat'),'knob_seat':('띠에 끼움','band_control'),'ui_pcb':('받침에 걸림','ui_carrier'),**{f'button_{k}':('띠와 받침 사이','band_control') for k in('power','start','opt_1','opt_2','opt_3')},'pcb_lid':('걸림','pcb_box'),'dispenser_lid':('통에 걸림','dispenser_box'),
**{f'spring_{i}':('양 끝 고리','spring_rail_R' if i<3 else 'spring_rail_L') for i in(1,2,3,4)},**{f'damper_{i}':('핀 Ø8','base_pan') for i in(1,2,3,4)},**{f'lifter_{i}':('걸쇠 + 나사 1 (나사 안 그림)','drum_shell') for i in(1,2,3)},'heater':('고무 마개 + 가운데 너트 (안 그림)','tub_front')}
A,B_=[],[]
for n in J:
    if n in T: continue
    if J[n]['g']=='T': continue
    m=M.get(n)
    if not m: B_.append(n); continue
    try: d=round(L(n).distance(L(m[1])),2)
    except Exception as e: d=None
    A.append((n,*m,d))
# 몸통까지 이어지는지 (나사와 방법의 상대로 묶음)
par={n:n for n in J}
def r(x):
    while par[x]!=x: x=par[x]
    return x
for s in SC:
    g=[x for x in list(s['clamp'])+[s['into']] if x in J]
    for x in g[1:]: par[r(x)]=r(g[0])
for n,_,o,_d in A: par[r(n)]=r(o)
par[r('door_ring')]=r('door_frame'); par[r('hinge_pin')]=r('hinge_fixed')      # 유리 나사와 강 통이 고리를 지남, 핀은 고정 경첩에
G={}
for n in J: G.setdefault(r(n),[]).append(n)
o=['# 붙드는 것 없는 부품 (r19)','','나사도 없고, 정해 둔 방법도 없는 부품 (CAD 에 아직 안 그림): **%d**'%len(B_),'',', '.join(B_),'','## 나사 없이 붙는 부품: 방법과 상대까지의 거리','| 부품 | 방법 | 상대 | 거리 mm |','|---|---|---|---|']+[f'| {a} | {b} | {c} | {d}{" (떨어짐)" if d is None or d>.6 else ""} |' for a,b,c,d in A]+['','## 나사와 위 방법으로 이어진 묶음 (바닥판 묶음에 안 이어지면 본체에 붙지 않은 것)']+[f'- {len(g)}: '+', '.join(g) for g in sorted(G.values(),key=len,reverse=True)]
open('calc/fixing.md','w').write('\n'.join(o)); print('\n'.join(o))
