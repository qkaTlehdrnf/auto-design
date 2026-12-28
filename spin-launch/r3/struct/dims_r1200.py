import json,sys,os
S='/mnt/project-files/spin-launch/r3/struct/'; W='/home/user/w/r3s/'; L=lambda t:json.load(open(W+t+'.json'))
TI=('back','band','blk','dia','front','lug','web','fil'); ti=lambda t:sum(L(t)['mass_kg_model'].get(m,0) for m in TI)
cold=1211*ti(sys.argv[1])/ti('c5f'); warm=sum(L('wGu')['mass_kg'].values())
m=dict(warm_cradle_Ti=round(warm),cradle_end_ribs=33,cold_case_Ti=round(cold),conductor=2063,links_pins_clevises=347,brake_straps_bumpers_insulation=172,cryostat_vessel_est=223,drive_plates_wheels=173,slipper_pads_est=0)
sl=sum(m.values()); mv=sl+5170; F=mv*3675/1e6
mass=dict(items_kg=m,sled_kg=sl,moving_kg=mv,needed_pull_MN=round(F,1),mean_MN_per_m=round(F/8,2),note='받침 띠(미끄럼 패드) 무게는 넣지 않음. 저온 상자 무게는 끝 0.9 m 모델의 무게 비로 r3 값을 줄인 어림. 도체와 링크는 r3 그대로')
json.dump(mass,open(W+'mass_r1200.json','w'),ensure_ascii=False)
d=json.load(open(S+'dims_r3.json')); d['status']='r3 final, 2026-12-24, 반지름 1,200 m, 2,100 m/s, 375 g 설계점. 개념 수준'; d['rev']='r1200-1'
d['design_point']=dict(ring_radius_m=1200,speed_m_s=2100,accel_m_s2=3675,gap_mm=65,current_MA_needed_est=1.9)
d['sled'].update(Y_range=[-5650,2350],why='끝 1 m에서 짧은 회로 3개 분량만큼 줄어든 힘의 중심에 무게중심을 맞춤')
d['coil_circuits']=dict(total=12,full_length=9,short=3,short_circuit='앞끝(발사 진행 쪽)에서 1 m 짧음. 그 구간 힘 28% 감소로 봄(전류의 1.144제곱)',gap_taper_mm='앞끝 약 +3.5, 뒤끝 약 -3.5 (평균 65)')
c=d['cold_box']; c['front_plate']['X']=[-912,-905]; c['back_plate']['X']=[-814,-807.8]; c['corner_radius']['note']='끝 돌림까지 반지름 24를 넣은 3D로 확인'
c['webs'].update(web2_Z=[120,126.2],web3_Z=[593.8,600]); c['end_turn'].update(outer_band=dict(t=19,inner_R=330,outer_R=349),inner_band=dict(t=6.2,outer_R=240)); c['link_pad_width_Y']=44
w=d['warm_cradle']; w['back_plate']['X']=[-614,-610]; w['strap'].update(t=2.7,doubler=dict(t=3.3,sled_Y=[-4700,-1800],outside=True))
w['ribs'].update(t=10,ring_rib_radial=38); w['ribs']['inner_flange']=dict(X=[-430,-425],Z=[0,330],width_Y=40)
w['ribs']['knee_radius']=dict(R=80,at='안쪽 판 끝(X -425, Z 330)과 경사변이 만나는 오목 모서리. 직각이면 받침 접촉에서 882 MPa로 실패');w['rear_extension']['neck_runout']='고리 리브가 다리 리브로 이어지는 목(X -90)에서 80 mm에 걸쳐 반지름 약 200 mm로 얇아짐(정확한 값은 안쪽 판 치수에 따름)'; w['mass_kg']=round(warm)
d['catch_slipper']=dict(where='리브 어깨의 경사면, |Z| 548..698 두 줄, 길이 8 m',load_dir='-X',load_MN=13,replaces='X 434..474 앞코 위치(실패)',rail='받침 레일 면을 어깨 높이로 옮겨야 함. 터널 단면과 스위치 쪽 확인 필요')
d['mass']=mass
json.dump(d,open(S+'dims_r3_final.json','w'),indent=1,ensure_ascii=False); print(mass)
