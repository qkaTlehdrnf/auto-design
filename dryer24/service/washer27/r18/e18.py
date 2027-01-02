from sv import *
G=['front_panel','hinge_tap','door_lock']
o={'band_control','ui_carrier','ui_pcb','knob','knob_seat','drawer','drawer_front','kick_flap','kick_latch_1','kick_latch_2','door_gasket','gasket_ring_front','hinge_fixed','finger_guard','guard_sleeve_x2','door_lock','door_lock_roof','earth_nut','hinge_tap','front_panel','door_hook'}|{n for n in S if n.startswith(('scr_front','scr_hfix','scr_tap','scr_lock','scr_earth','scr_ui'))}|{n for n in J if n.startswith(('button_','hinge_')) or J[n]['g']=='D'}|{s for s in S if S[s]['g']=='D'}
for m in G:print('윗판 단 채',m,{d:h for d in((0,0,3),(0,0,6),(0,0,10),(0,-3,10),(0,-6,10),(0,-12,10),(0,-25,10),(0,-60,10)) if (h:=hit(L(m).translate(V(*d)),o,ALL))})
# 문까지 단 채: 문 부품 무게
print('문 무게',round(sum(J[n]['m'] for n in J if J[n]['g']=='D'),1),'앞판',J['front_panel']['m']+J['hinge_tap']['m'])
k={'kick_flap','kick_latch_1','kick_latch_2','kick_shield','scr_shield_1','scr_shield_2'}
# 막이 판을 좁히고 (x17~669) 왼 아래를 따낸 꼴
K=L('kick_shield').intersect(cq.Solid.makeBox(654,60,300,V(16.5,0,0))).cut(cq.Solid.makeBox(52,60,20,V(14,0,20)))
for d in((0,-3,0),(0,-6,0),(0,-12,0),(0,-20,0),(0,-20,8),(0,-30,8)):print('고친 막이',d,hit(K.translate(V(*d)),k|{'hose_overflow','hose_emergency'},ALL))
