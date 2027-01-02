"""서비스 검토 (dryer24/service/washer24) 에서 막혔던 분해 길을 고친 CAD 로 다시 잼. python3 svc2.py <svc_access.py 길>"""
import sys; src=sys.argv[1]; sys.argv=['x','/root/w']; exec(open(src).read())
F0=TB+['kick_plate']; G0=F0+['guard_plate_R']
print('1 거름망 마개 앞으로 (아래 덮개만 뗌)',slide(['filter_cap','filter_cap_seal'],F0,(0,-1,0),120),flush=True)
def shift(ns,v):
    for n in ns: M[n].apply_translation(v)
def path(nm,ns,out,steps):
    tot=[0,0,0]
    for d,L,st in steps:
        print(nm,d,L,slide(ns,out,d,L,st),flush=True); v=[q*L for q in d]; shift(ns,v); tot=[a+b for a,b in zip(tot,v)]
    shift(ns,[-q for q in tot])
path('2 펌프 (아래 덮개와 막이 판을 떼고, 앞으로 14 빼서 27 들어 앞으로)',['pump','filter_cap','filter_cap_seal','pump_cover'],G0+['hose_sump','hose_drain','drain_aid','pump_grommet_1','pump_grommet_2'],[((0,-1,0),14,2),((0,0,1),27,3),((0,-1,0),200,4)])
R0=TB+['rear_panel']
for s in SC:
    if s.startswith('scr_tub_') or s.startswith('scr_motor'): print('3 뒤에서 공구',s,tool(s,R0,L=300),flush=True)
REAR=['tub_rear','bearing_housing','bearing_front','bearing_rear','bearing_spacer','shaft_seal','tub_gasket']+[n for n in J if J[n]['g']=='R']+[n for n in J if n.startswith('motor_sleeve')]
OUT=R0+['damper_2','damper_4','belt','hose_sump','motor','motor_pulley','air_trap','hose_trap','hose_level','rail_rear']+[n for n in J if n.startswith('tub_clip')]+[n for n in J if n.startswith('damper_pin')]
print('4 뒤 반쪽 뒤로 (모터 뗌)',sum(J[n]['m'] for n in REAR),'kg',slide(REAR,OUT,(0,1,0),560,5),flush=True)
path('5 모터 (뒤판만 떼고)',['motor','motor_pulley'],R0+['belt'],[((0,-1,0),2,1),((.6,0,-.8),45,3),((0,1,0),300,4)])
print('6 공구: 펌프 나사 (앞에서)',tool('scr_pump_1',G0),'막이 판',[tool(f'scr_guard_{i}',F0) for i in (1,2,3,4)],'세제함',tool('scr_disp_r',TB+['top_panel']))
print('   급수 밸브',[(s,tool(s,TB+['rear_panel','top_panel'])) for s in SC if 'valve' in s or 'inlet' in s])
for g_ in 'LR': path('7 막이 판 '+g_+' 10.5 내려 앞으로',['guard_plate_'+g_],F0+['filter_cap'],[((0,0,-1),10.5,1),((0,-1,0),60,3)])
DO=[n for n in J if J[n]['g']=='D']+['door_gasket','gasket_clamp_front','door_lock','hinge_fixed','finger_guard']
path('8 앞판 + 경첩 상자: 10 내려 앞으로 (문·고무·잠금 뗌; 바닥판 앞벽에 걸친 턱은 아래를 조금 당겨 벗김)',['front_panel','hinge_tap_1','front_rib_bottom','front_rib_top'],F0+DO,[((0,0,-1),10,1),((0,-1,0),60,3)])
