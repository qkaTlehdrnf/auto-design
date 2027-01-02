import sys; sys.argv=['x','/mnt/project-files/washer']; exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'svc_access.py')).read())
for n in ('pump','filter_door','kick_plate','front_panel','base_pan','hose_sump','motor','tub_rear','tub_front','pulley','heater'): print(n,bb(n),J[n]['m'])
F0=TB+['kick_plate','filter_door']
print('A 펌프 앞으로, 아래 덮개만',slide(['pump'],F0+['hose_sump','hose_drain'],(0,-1,0),200))
DOOR=[n for n in J if n.startswith('door_') and n not in('door_gasket','door_lock')]
F1=F0+['front_panel','door_lock']+DOOR
print('A2 펌프, 앞판도',slide(['pump'],F1+['hose_sump','hose_drain'],(0,-1,0),200))
F2=F1+['top_panel','band_control','ui_pcb','ui_carrier','drawer_front','drawer','dispenser_box','dispenser_lid','hose_disp','hose_inlet','door_gasket']
for s in SC:
    if s.startswith('scr_tub_') : print('C',s,tool(s,F2,L=400), '| 추도 뗌', tool(s,F2+['cw_front_L','cw_front_R','cw_top'],L=400))
for s in SC:
    if 'motor' in s: print('H 앞에서',s,tool(s,F2,L=500)); print('   짧은 공구 60',tool(s,F2+['rear_panel'],L=60))
R0=TB+['rear_panel']
print('G 풀리 볼트',tool('scr_pulley',R0,r=10)); print('풀리 뒤로',slide(['pulley'],R0+['belt'],(0,1,0),80)); 
REAR=['tub_rear','bearing_housing','bearing_front','bearing_rear','shaft_seal','motor','motor_pulley']+[n for n in J if J[n]['g']=='R']
print('묶음 무게',sum(J[n]['m'] for n in REAR),'드럼 묶음',sum(J[n]['m'] for n in J if J[n]['g']=='R'),'수조 전체',sum(J[n]['m'] for n in J if J[n]['g'] in 'MR'))
D2=['damper_2','damper_4','belt','hose_sump']
print('D 뒤로 반쪽',slide(REAR,R0+D2,(0,1,0),560,5))
nom=[n for n in REAR if not n.startswith('motor')]
print('D2 모터 떼고',slide(nom,R0+D2+['motor','motor_pulley'],(0,1,0),560,5))
