"""서비스 2차) 고친 CAD 에서 나머지 부품의 분해 길과 나사 공구 길. python3 check5.py <washer 폴더>"""
import sys,os,time; H_=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(H_,'svc_access.py')).read())
def shift(ns,v):
    for n in ns: M[n].apply_translation(v)
def path(nm,ns,out,steps):
    tot=[0,0,0]; r=[]
    for d,L,st in steps:
        r.append(slide(ns,out,d,L,st)); v=[q*L for q in d]; shift(ns,v); tot=[a+b for a,b in zip(tot,v)]
    shift(ns,[-q for q in tot]); print(nm,round(sum(J[n]['m'] for n in ns),2),'kg',r,flush=True)
DOOR=[n for n in J if J[n]['g']=='D']; K=TB+['kick_plate']; R0=TB+['rear_panel']
TOP=['top_panel']; UI=['band_control','knob','knob_seat','button_power','button_opt_1','button_opt_2','button_opt_3','button_start','key_mat','ui_pcb','ui_carrier']
DR=['drawer_front','drawer_handle','drawer']; DISP=['dispenser_box','dispenser_lid','overflow_trough','hose_overflow']
FP=['front_panel','hinge_fixed','hinge_tap_1','finger_guard_ground','door_lock']
def tl(pre,out,L=250,r=4):
    for s in SC:
        if s.startswith(pre): print('  공구',s,SC[s]['spec'][:22],tool(s,out,r=r,L=L),flush=True)

path('앞판+문 16 들고 앞으로 (윗판·조작부·서랍 뗌)',FP+DOOR,K+['door_gasket']+TOP+UI+DR,[((0,0,1),16,2),((0,-1,0),200,5)])
path('앞판 내리기로 바꾸면 (윗판 둠): 16 내리고 앞으로, 갈고리는 안 봄',['front_panel'],K+['door_gasket','hinge_fixed','hinge_tap_1','finger_guard_ground','door_lock','side_panel_L','side_panel_R']+DOOR,[((0,0,-1),16,2),((0,-1,0),200,5)])
path('급수 밸브: 앞으로 70, 위로',['inlet_valves'],TOP+TB+['hose_inlet'],[((0,-1,0),70,5),((0,0,1),150,5)])
path('수위 센서: 앞으로 25, 위로',['pressure_sensor'],TOP+TB+['hose_level'],[((0,-1,0),25,5),((0,0,1),100,5)])
path('세제함 통: 내리고 (윗판·조작부 뗌)',['dispenser_box','dispenser_lid'],TOP+TB+UI+DR+['hose_inlet','hose_disp','overflow_trough'],[((0,0,1),100,4)])
path('댐퍼 4 핀 b 앞으로',['damper_pin_4b'],R0+['damper_4'],[((0,-1,0),45,3)])
REAR=['tub_rear','bearing_housing','bearing_front','bearing_rear','bearing_spacer','shaft_seal','tub_gasket']+[n for n in J if J[n]['g']=='R']+[n for n in J if n.startswith('motor_sleeve')]
OUT=R0+['damper_2','damper_4','belt','hose_sump','motor','motor_pulley','air_trap','hose_trap','hose_level','rail_rear']+[n for n in J if n.startswith('tub_clip')]+[n for n in J if n.startswith('damper_pin')]
print('뒤 반쪽 5 mm 부터',slide(REAR,OUT,(0,1,0),560,5,start=1)); print('뒤 가로대 둠',slide(REAR,[n for n in OUT if n!='rail_rear'],(0,1,0),560,5,start=1))
tl('scr_pcb_r',R0+TOP)
print('무게',round(sum(J[n]['m'] for n in J if not n.startswith('transport')),1),'발 위 바닥판',bb('base_pan')[0][2])
