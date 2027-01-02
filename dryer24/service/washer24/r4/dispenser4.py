from sv4 import *
for n in('scr_rail_L30','scr_strap_24','scr_strap_38','scr_disp_f','scr_disp_r','scr_top_200','scr_lock_418','scr_hinge_352','scr_bowl_1','scr_trim_1','scr_hook_1','scr_hbox','scr_front_78','scr_pump_1'):
    print(n,S[n]['ax'],[round(v,1) for v in S[n]['p']],S[n]['spec'],S[n]['into'])
print('--- 세제함')
for n in('dispenser_box','dispenser_lid','rail_strap','rail_front','hose_disp','hose_inlet','top_panel','drawer','drawer_front','overflow_trough','spring_rail_L','spring_L','ui_carrier','band_control'):
    b=L(n).BoundingBox();print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
for n in('scr_rail_L30','scr_strap_24','scr_strap_38','scr_disp_f','scr_disp_r'):
    print('드라이버',n,drv(n,skip=('top_panel','drawer','drawer_front')))
off=('dispenser_box','top_panel','drawer','drawer_front','dispenser_lid','hose_inlet','hose_disp','rail_strap')
b=L('dispenser_box')
for d in [(x,0,0) for x in(3,6,9)]+[(9,0,z) for z in(1,3,6,10,20,40,60,80,105,130)]:
    h=hit(b.translate(V(*d)),off)
    if h:print('통',d,h)
for d in((0,0,3),(0,0,20)):print('도막',d,hit(L('rail_strap').translate(V(*d)),('rail_strap','top_panel')));print('뚜껑',d,hit(L('dispenser_lid').translate(V(*d)),('dispenser_lid','top_panel','hose_inlet')))
h=L('hose_disp').BoundingBox();print('호스',h.zmin,h.zmax)
for z in(780,800,820,840,870):print('호스 조임쇠 손 길 위에서 z',z,hit(cq.Solid.makeBox(40,40,120,V((h.xmin+h.xmax)/2-20,(h.ymin+h.ymax)/2-20,z)),off))
for dz in(50,105):print('호스가 딸려 오름 늘어남',dz)
