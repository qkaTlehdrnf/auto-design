from check import R,J,CUP
import sys
def setup():
    ns=list(R)
    sw={'먼지컵 (걸쇠 누르고 뒤로 3, 아래로)':(CUP,(0,0,-1),12,8,0),
        '필터 서랍 +Y':(['filter_drawer','pre_filter','filter_seal','filter_seal_b'],(0,1,0),12,8,0),
        '배터리 뒤로':([n for n in ns if R[n]['grp']=='배터리'],(-1,0,0),12,8,0),
        '윗뚜껑 위로(돌린 뒤)':(['top_cap'],(0,0,1),4,4,20),'배기 필터 위로(뚜껑 뺌)':(['hepa'],(0,0,1),8,7,0),
        '망 통 아래로(컵 뺌, 60도 돌림)':(['shroud_core','shroud_mesh'],(0,0,-1),12,8,60)}
    PK=['cone_pack','plug_seal_plug','plug_seal_plate','vf_plate','cone_seal']+[n for n in ns if n.startswith('vf_plug')]; HD_=['head','neck','neck_glue','neck_cover','belt_front','socket_contact','wire_belt_L','wire_belt_R','harness','harness_front','harness_tip','motor_leads','head_seal','tip_seal','shroud_core','shroud_mesh','cup','cup_latch','latch_pin','latch_spring','wand_tube']
    sw['콘 묶음 밑으로 (머리 떼고)']=(PK,(0,0,-1),12,8,0)
    sw['목 앞으로 (접착 전, 봉 없이)']=(['neck'],(1,0,0),12,8,0); sw['배선 띠 왼쪽 옆으로']=(['wire_belt_L'],(0,1,0),22,3,0); sw['배선 띠 오른쪽 옆으로']=(['wire_belt_R'],(0,-1,0),22,3,0)
    BSK=['neck_cover','belt_front','wire_belt_L','wire_belt_R','harness','harness_front','harness_tip']; sw['앞 접점과 전선 끝 (뒤로 10, 2.4 들고 뒤로 32, 수리)']=(['socket_contact','harness_tip'],tuple([(-2.*k,0,0) for k in range(1,6)]+[(-10.1,0,1.2),(-10.1,0,2.45)]+[(-10.-2*k,0,2.45) for k in range(1,12)]),18,1,0); sw['앞 조각 위로 (수리)']=(['neck_cover','belt_front'],(0,0,1),12,3,0)
    skip={'콘 묶음 밑으로 (머리 떼고)':HD_+[n for n in ns if R[n]['grp'] in('바닥헤드','봉','먼지통')],'목 앞으로 (접착 전, 봉 없이)':['neck_glue','neck_cover','belt_front','socket_contact','harness_front','harness_tip']+[n for n in ns if R[n]['grp'] in('바닥헤드','봉')],'앞 접점과 전선 끝 (뒤로 10, 2.4 들고 뒤로 32, 수리)':BSK,'앞 조각 위로 (수리)':['harness','harness_front','harness_tip'],'배선 띠 왼쪽 옆으로':BSK,'배선 띠 오른쪽 옆으로':BSK,'_':['harness','harness_front','harness_tip','rear_L','rear_R','top_cap','neck_cover','belt_front','neck','neck_glue','socket_contact']+[n for n in ns if R[n]['grp'] in('손잡이','전장','배터리')],'배기 필터 위로(뚜껑 뺌)':['top_cap'],'먼지컵 (걸쇠 누르고 뒤로 3, 아래로)':['cup_latch'],'망 통 아래로(컵 뺌, 60도 돌림)':CUP+['tip_seal']}
    PC_=['pcb_conn','pcb_conn_m']; W_=['harness','harness_front','harness_tip','motor_leads','lead_grommet']
    RG=[n for n in ns if (R[n]['grp'] in('손잡이','배터리') or n in PC_+['ctrl_pcb','terminal','led_pipe','mode_button','trig_switch','bridge']) and n not in W_]
    sw['커넥터 앞으로 (손잡이 60 뺀 뒤, 창으로)']=(PC_,(1,0,0),10,2,0); skip['커넥터 앞으로 (손잡이 60 뺀 뒤, 창으로)']=[n for n in ns if n not in RG]
    sw['손잡이 묶음 뒤로 60 (나사 여섯 풀고)']=(RG,(-1,0,0),12,5,0); skip['손잡이 묶음 뒤로 60 (나사 여섯 풀고)']=W_+[n for n in ns if n.startswith('wire_belt')]
    MU=[n for n in ns if R[n]['grp']=='모터' and n!='motor_leads']; sw['모터 묶음 위로 (뚜껑·배기 필터 뺌)']=(MU,(0,0,1),10,8,0); skip['모터 묶음 위로 (뚜껑·배기 필터 뺌)']=['top_cap','hepa']+W_
    sw['충전 마개 뒤로']=(['charge_cap'],(-1,0,0),3,.9,0) 
    AN=sorted({int(s['id'].split('_')[1]) for s in J['screws'] if s['id'].startswith('S1_')})
    return sw,skip
