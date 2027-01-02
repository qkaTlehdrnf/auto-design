from sv import *
print('없음',[n for n in ALL if L(n) is None])
# 1 세제함 통: 나사 드라이버 길과 통 길 (1 mm 걸음)
b=L('dispenser_box');off={'dispenser_box','top_panel','drawer','drawer_front','dispenser_lid','hose_inlet','hose_disp','rail_front_end','scr_rail_end_1','scr_rail_end_2','scr_rail_top_L'}
for d in [(x,0,0) for x in(3,6,9)]+[(9,0,z) for z in(1,2,5,10,20,30,40,60,80,100,110)]:
    h=hit(b.translate(V(*d)),off,ALL)
    if h:print('통',d,h)
print('통 길 끝')
for s in('scr_rail_end_1','scr_rail_end_2','scr_rail_top_L'):
    p=S[s]['p'];print(s,hit(cq.Solid.makeCylinder(4,90,V(p[0],p[1],p[2]+4),V(0,0,1)),{'top_panel',s},ALL), '윗판 단 채',hit(cq.Solid.makeCylinder(4,90,V(p[0],p[1],p[2]+4),V(0,0,1)),{s},ALL))
# 윗뚜껑과 급수 호스
for n,dd in(('dispenser_lid',[(0,0,5),(0,0,20)]),('rail_front_end',[(0,0,5),(0,0,30)])):
    print(n,[hit(L(n).translate(V(*d)),{n,'top_panel','hose_inlet','scr_rail_end_1','scr_rail_end_2','scr_rail_top_L'},ALL) for d in dd])
hd=L('hose_disp');print('호스 위 끝',hd.BoundingBox().zmax,'호스만 내리기',hit(hd.translate(V(0,0,-15)),{'hose_disp','dispenser_box'},ALL))
# 호스 조임쇠 (위 z885): 위에서 손 (30x25) 이 닿나
for x0 in(40,90,150,165): print('손 길 x',x0,hit(cq.Solid.makeBox(40,30,110,V(x0,248,885)),{'top_panel','hose_disp','hose_inlet'},ALL))
