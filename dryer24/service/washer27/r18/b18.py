from sv import *
D=[n for n in J if J[n]['g']=='D']+[s for s in S if S[s]['g']=='D']
def drv(s,off,l=100,r=4):
    q=S[s];p,a=q['p'],q['ax'];c=cq.Solid.makeCylinder(r,l,V(*[p[i]-a[i]*4 for i in range(3)]),V(*[-x for x in a]))
    return hit(c,set(off)|{s},ALL)
top={'top_panel','scr_top_1','scr_top_2','scr_top_3'}
ctl=top|{'band_control','ui_carrier','ui_pcb','knob','knob_seat','drawer','drawer_front','scr_ui_1','scr_ui_2','scr_ui_3','scr_ui_4'}|{n for n in J if n.startswith('button_')}
print('띠 앞으로',[hit(L('band_control').translate(V(0,-d,0)),ctl,ALL) for d in(3,10,30)],'윗판 단 채',[hit(L('band_control').translate(V(0,-d,0)),ctl-top,ALL) for d in(3,10)])
for s in('scr_ui_1','scr_ui_2','scr_ui_3','scr_ui_4'):print(s,drv(s,ctl))
for s in('scr_front_1','scr_front_2','scr_front_3'):print(s,'윗판 뺌',drv(s,ctl),'받침 단 채',drv(s,ctl-{'ui_carrier','ui_pcb'}),'띠만 뺌, 윗판 단 채',drv(s,ctl-top,40))
k={'kick_flap','kick_latch_1','kick_latch_2'}
for s in('scr_front_bL','scr_front_bR'):print(s,drv(s,k),'덮개 단 채',drv(s,set()))
for s in('scr_shield_1','scr_shield_2'):
  for l in(30,60,100):print(s,l,drv(s,k|{'kick_shield'} if 0 else k,l))
k2=k|{'kick_shield','scr_shield_1','scr_shield_2'}
print('막이 판 빼기',[hit(L('kick_shield').translate(V(*d)),k2,ALL) for d in((0,-5,0),(0,-20,0),(0,0,10),(0,-30,0),(0,-30,-10))])
for s in('scr_pump_1','scr_pump_2','scr_pump_3'):
  for l in(25,40,60,100):print(s,l,drv(s,k2,l))
# 펌프 빼기: 조임쇠 풀고 호스 뺌
hs={'hose_sump','hose_drain','hose_emergency','pump','scr_pump_1','scr_pump_2','scr_pump_3'}
P=L('pump');B=P.BoundingBox();print('펌프',[round(v) for v in(B.xmin,B.xmax,B.ymin,B.ymax,B.zmin,B.zmax)])
for d in((0,0,8),(0,-10,8),(0,-40,8),(0,-80,8),(0,-150,8),(0,-250,8)):print(' 펌프',d,'앞판 단 채',hit(P.translate(V(*d)),k2|hs,ALL))
# 기판
for s in('scr_box_1','scr_box_2','scr_box_3','scr_box_4','scr_pcb_1','scr_pcb_2','scr_pcb_3','scr_pcb_4'):print(s,drv(s,top|{'pcb_lid'}))
bx={'pcb_box','pcb_main','pcb_lid'}|{s for s in S if s.startswith(('scr_box','scr_pcb'))}|top
print('기판 위로',[hit(L('pcb_main').translate(V(0,0,z)),bx-{'pcb_box'},ALL) for z in(5,20,40,80,120)])
# 밸브
vv=top|{'inlet_valves','hose_inlet','scr_valve_1','scr_valve_2'}
for s in('scr_valve_1','scr_valve_2'):print(s,drv(s,set()))
for d in((0,-5,0),(0,-15,0),(0,-25,0),(0,-35,0),(0,-35,20),(0,-35,60),(0,-25,40)):print(' 밸브',d,hit(L('inlet_valves').translate(V(*d)),vv,ALL))
# 잠금 나사 (문 연 채)
for s in('scr_lock_1','scr_lock_2'):print(s,drv(s,D))
# 뒤판
rear=[s for s in S if s.startswith('scr_rear')];print('뒤판 나사',len(rear),{s:h for s in rear if (h:=drv(s,set()))})
for s in('scr_shelf_1','scr_shelf_2','scr_shelf_3'):print(s,drv(s,top|{'rear_panel'}|set(rear)))
print([(n,J[n]['proc'][:80]) for n in J if 'level' in n or 'sens' in n or '수위' in J[n]['proc']])
