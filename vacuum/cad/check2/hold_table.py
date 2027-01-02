import json,csv,hold5 as h
P={p['name']:p for p in h.J['parts']}; sc={}
for s in h.J['screws']:
    for k in('head','thread'):
        n=s[k] if s[k]!='rear' else ('rear_R' if s['at'][1]<0 else 'rear_L'); sc.setdefault(n,[]).append(s['id'])
T={}
def t(names,k,w):
    for n in names.split(): assert n in P,n; T[n]=(k,w)
# 나: 접착·누름·함께 사출·납땜처럼 꼴이 아닌 이음이 도면 글에 적힘 / 다: 이음이 안 정해짐 / 라: 붙드는 꼴이 없음
t('neck_glue','나','구조용 접착제 자체 (목과 머리 볼, 걸이 0.6 이 둘째 막이)')
t('filter_seal filter_seal_b','나','서랍에 함께 사출 (v20·v21)'); t('plug_seal_plug plug_seal_plate','나','마개와 판에 함께 사출')
t('mica_rear mica_front','나','접착면 (v14)'); t('mica_bms','나','접착면 (v14), 보호 기판 밑면에')
t('vent_film','나','배터리 상자 윗면에 붙임, 뒤쪽 끝만 세게')
t('series_link_1 series_link_2 series_link_3 series_link_4 series_link_5','나','셀 끝에 점 용접, 끝마다 넷')
t('pcb_conn pcb_conn_m mode_switch','나','제어 기판에 납땜'); t('charge_jack','나','보호 기판에 납땜 (기판은 상자 턱에 갇힘)')
t('charge_cap','가','끈 끝 매듭이 상자 안쪽에 걸림 (당겨 뺄 수 있음)')
t('impeller','나','축에 누름 끼움 + 접착 (mfg v22_joints)'); t('fan_shroud diffuser motor_can','나','서로 누름 끼움 + 접착 (mfg v22_joints); 묶음은 motor_clamp 가 붙듦')
t('stator rotor bearing_f bearing_r wave_washer','나','고정자는 통에 접착, 베어링은 축에 누름, 앞뒤 컵과 물결 와셔가 축 방향을 막음')
t('cup_seal flap_seal tube_seal','나','통·바닥 덮개에 함께 사출')
t('hinge_pin','나','막힌 구멍 + 들어가는 쪽 0.1 턱'); t('latch_pin','나','걸쇠 귀에 누름 끼움')
t('wand_tube wand_upper wand_lower','나','알루미늄 관과 위아래 이음에 접착 (틈 0.15)'); t('wand_wire','나','양 끝 납땜·단자, 관 위 골과 아래 이음의 둥근 홈에 갇힘')
t('fh_drive','나','모터 축에 누름'); t('fh_bearing','나','끝마개 축에 누름'); t('fh_pivot_L fh_pivot_R','나','안쪽 머리 + 목 구멍에 누름'); t('fh_wheel_cap_L fh_wheel_cap_R','나','바퀴에 눌러 끼움 (바퀴는 축 끝 굵은 머리가 따로 붙듦)')
t('fh_neck_seal','나','목 고리 끝에 함께 사출')
t('bridge led_pipe mode_button','가','윗 덮개 걸이 혀 둘이 손잡이 윗면 밑에 0.85 걸림. 관과 단추는 덮개 집게와 턱에')
GL=[('wand_tube','wand_upper'),('wand_tube','wand_lower')]; o=h.run(GL); oi={'모터':h.run([],'fan_shroud'),'배터리':h.run([],'batt_case'),'먼지통':h.run([],'cup')}; rows=[]
for n in P:
    bl=sorted({q for d in h.D for q in h.H[n][d]},key=lambda q:-sum(q in h.H[n][d] for d in h.D))[:3]; op=[d for d in h.D if o[n][d] is None and (P[n]['grp'] not in oi or n in('batt_case','batt_front','cup','flap') or oi[P[n]['grp']][n][d] is None)]
    if n in T: k,w=T[n]
    else:
        assert not op,(n,op); k='가'; w=('나사 '+', '.join(sc[n][:4])+(' 등' if len(sc[n])>4 else '')) if n in sc else '이웃 꼴에 갇힘: '+', '.join(bl)
    rows.append([n,P[n]['grp'],k,w,', '.join(sc.get(n,[])),len(op) if n!='fh_hose' else '따로 봄',', '.join(bl)])
with open('hold_table.csv','w',encoding='utf-8-sig',newline='') as f: w=csv.writer(f); w.writerow(['부품','묶음','판정','무엇이 붙드나','나사','안 막힌 방향 수 (26 가운데)','둘레 이웃']); w.writerows(rows)
import collections; c=collections.Counter(r[2] for r in rows); print(c,sum(c.values())); print([r[0] for r in rows if r[2]=='가' and r[5] not in(0,)])
