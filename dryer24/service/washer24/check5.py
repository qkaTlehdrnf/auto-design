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
path('윗판: 뒤로 20, 위로',TOP,TB,[((0,1,0),20,2),((0,0,1),100,5)]); tl('scr_top_',TB)
path('아래 덮개 앞으로 (아래를 당김)',['kick_plate'],TB,[((0,-1,0),50,2)])
tl('scr_front_',K)
path('앞판+문: 위로 20, 앞으로',FP+DOOR,K+['door_gasket'],[((0,0,1),20,2),((0,-1,0),200,5)])
path('앞판+문, 윗판·조작부도 뗌',FP+DOOR,K+['door_gasket']+TOP+UI+DR,[((0,0,1),20,2),((0,-1,0),200,5)])
tl('scr_hinge_',K+DOOR); tl('scr_lock_',K+DOOR); path('문 잠금 뒤로 (앞판 둔 채, 아래로)',['door_lock'],K+DOOR,[((0,1,0),8,1)])
tl('scr_ui_',TOP+TB); path('조작부 앞으로 (윗판 뗌)',UI,TOP+TB,[((0,-1,0),60,3)])
tl('scr_disp',TOP+TB)
tl('scr_pcb_',TOP+TB); path('기판 상자 위로 (윗판 뗌)',['pcb_box','pcb_lid','pcb_main'],TOP+TB,[((0,0,1),150,5)]); path('기판만 위로 (뚜껑 뗌)',['pcb_main'],TOP+TB+['pcb_lid'],[((0,0,1),150,5)])
tl('scr_valve_',R0+TOP); path('급수 밸브 앞-위로 (윗판 뗌)',['inlet_valves'],TOP+TB+['hose_inlet'],[((0,-1,0),45,3),((0,0,1),150,5)])
path('수위 센서 위로 (윗판 뗌)',['pressure_sensor'],TOP+TB+['hose_level'],[((0,0,1),60,4)])
tl('scr_pump_',TB+['kick_plate'],L=15); print('  펌프 나사 아래 바닥까지',[round(SC[s]['p'][2]-2.4,1) for s in SC if s.startswith('scr_pump')])
FA=K+FP+DOOR
path('문 고무 앞으로 (앞판 뗌)',['door_gasket'],FA,[((0,-1,0),80,4)]); path('문 고무, 문만 엶',['door_gasket'],K+DOOR,[((0,-1,0),80,4)])
path('히터 앞으로 (앞판 뗌)',['heater'],FA,[((0,-1,0),350,5)])
for i in (1,2,3,4):
    o=TB+(FA if i in(1,3) else R0)+[f'damper_pin_{i}a',f'damper_pin_{i}b']; y=-1 if i in(1,3) else 1
    for ab in 'ab': path(f'댐퍼 {i} 핀 {ab}',[f'damper_pin_{i}{ab}'],[n for n in o if n!=f'damper_pin_{i}{ab}'],[((0,y,0),45,3)])
    path(f'댐퍼 {i}',[f'damper_{i}'],o,[((0,y,0),200,5)])
tl('scr_cwt',TOP+TB); tl('scr_cwf',FA); tl('scr_rear_',TB); tl('scr_door_',[n for n in J if n not in DOOR]+[])
print('배수 호스 x 모터',bb('hose_drain'),bb('motor'))
