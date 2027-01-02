import sys; sys.argv=['x','/mnt/project-files/washer']; exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'svc_access.py')).read()); import math
def bar(p,ax,L,out,r=4):
    p=np.array(p,float); c=trimesh.creation.cylinder(r,segment=[p,p+np.array(ax,float)*L]); return sorted(mgr([n for n in J if n not in out]).in_collision_single(c,return_names=True)[1])
R0=TB+['rear_panel']
REAR=['tub_rear','bearing_housing','bearing_front','bearing_rear','shaft_seal','motor','motor_pulley']+[n for n in J if J[n]['g']=='R']
D2=['damper_2','damper_4','belt']
r=slide(REAR,R0+D2,(0,1,0),560,5,start=1); print('뒤로 반쪽, 5 mm 부터 (호스·댐퍼 뺌)',r)
print('호스도 남김',slide(REAR,R0+['belt'],(0,1,0),560,5,start=1))
print('이음 나사를 뒤에서 (y 300 부터)')
for s in SC:
    if s.startswith('scr_tub_'):
        p=SC[s]['p']; print(s,'벨트 둠',bar((p[0],297.5,p[2]),(0,1,0),350,R0),'댐퍼·벨트 뺌',bar((p[0],297.5,p[2]),(0,1,0),350,R0+D2))
print('138 대신'); 
for a in range(120,140,2):
    x,z=300+271.5*math.cos(math.radians(a)),440+271.5*math.sin(math.radians(a)); print(a,bar((x,268,z),(0,-1,0),400,TB+['front_panel','cw_top','top_panel','band_control','ui_pcb','ui_carrier','drawer_front','drawer','dispenser_box','dispenser_lid','hose_disp','hose_inlet','door_gasket','door_lock','kick_plate','filter_door']+[n for n in J if n.startswith('door_')]),end=' ')
print()
for s in SC:
    if 'motor' in s: p=SC[s]['p']; print('모터 나사 뒤에서',s,bar((p[0],480,p[2]),(0,1,0),300,R0),'풀리 뺌',bar((p[0],480,p[2]),(0,1,0),300,R0+['pulley','belt']))
MOT_=['motor','motor_pulley']
for lab,out in (('벨트 뺌',['belt']),('벨트·풀리 뺌',['belt','pulley'])):
  for d in ((0,1,0),(0,-1,0)): print('모터 꺼내기',lab,d,slide(MOT_,R0+out,d,200,4,start=1))
print('모터 앞으로 20 뒤 뒤로? 틈: 앞 거리', {d:None for d in ()})
print('축 묶음 앞으로 (작업대)',slide([n for n in J if J[n]['g']=='R' and n!='pulley'],[n for n in J if n not in REAR]+['pulley','motor','motor_pulley'],(0,-1,0),500,5,start=1))
print('앞 베어링',slide(['bearing_front'],[n for n in J if n not in('tub_rear','bearing_housing','bearing_front')],(0,-1,0),60,2,start=1))
print('뒤 베어링',slide(['bearing_rear'],[n for n in J if n not in('tub_rear','bearing_housing','bearing_rear')],(0,1,0),60,2,start=1))
print('히터 앞으로 (앞판 뗌)',slide(['heater'],TB+['front_panel','kick_plate','filter_door','door_lock']+[n for n in J if n.startswith('door_')],(0,-1,0),400,5,start=1))
print({k:round(J[k]['m'],1) for k in ('cw_top','cw_front_L','cw_front_R','shaft','spider')})
# 거름망 구멍과 문 높이
print('거름망 구멍 z 63~103, 문 z',bb('filter_door')[0][2],bb('filter_door')[1][2],'앞판 아래 z',bb('front_panel')[0][2])
print('거름망 봉', bar((500,2.5,83),(0,-1,0),60,['filter_door'],r=18))
print('펌프 아래 바닥판 턱 z46, 펌프 밑 58, 앞판 밑 70, 펌프 위 108')
