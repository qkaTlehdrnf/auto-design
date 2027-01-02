from sv import *
D=[n for n in J if J[n]['g']=='D']+[s for s in S if S[s]['g']=='D']
print('없음',[n for n in ALL if L(n) is None])
def drv(s,off,l=100,r=4):
    q=S[s];p,a=q['p'],q['ax'];c=cq.Solid.makeCylinder(r,l,V(*[p[i]-a[i]*4 for i in range(3)]),V(*[-x for x in a]))
    return hit(c,set(off)|{s},ALL)
top={'top_panel','scr_top_1','scr_top_2','scr_top_3'}
T=L('top_panel');print('윗판',T.BoundingBox().ymin,T.BoundingBox().ymax,T.BoundingBox().zmin,T.BoundingBox().zmax)
for d in((0,0,3),(0,5,0),(0,10,0),(0,15,0),(0,20,0),(0,10,3),(0,15,5),(0,20,10),(0,20,60)):print(' 윗판',d,hit(T.translate(V(*d)),top,ALL))
for s in('scr_top_1','scr_top_2','scr_top_3'):print(s,drv(s,top))
print('--세제함')
dis=top|{'drawer','drawer_front'}
for s in('scr_rail_end_1','scr_rail_end_2','scr_rail_top_L','scr_disp','scr_disp_r'):print(s,drv(s,dis),'뚜껑 단 채' )
for s in('scr_disp_r',):print(s,'뚜껑·급수 호스 뺌',drv(s,dis|{'dispenser_lid','hose_inlet'}))
off=dis|{'rail_front_end','scr_rail_end_1','scr_rail_end_2','scr_rail_top_L','scr_disp','scr_disp_r'}
e=L('rail_front_end')
for d in((0,0,3),(6,0,0),(12.5,0,0),(12.5,0,1),(12.5,0,5),(12.5,0,20),(12.5,0,60),(14,0,1),(14,0,3)):print(' 가로대 끝',d,hit(e.translate(V(*d)),off,ALL))
print('뚜껑 위로',[hit(L('dispenser_lid').translate(V(0,0,z)),off|{'dispenser_lid','hose_inlet'},ALL) for z in(3,10,40)])
b=L('dispenser_box');o2=off|{'dispenser_box','dispenser_lid','hose_inlet','hose_disp','overflow_trough'}
for d in[(5,0,0),(9,0,0)]+[(9,0,z) for z in(3,10,20,45,70,100,115,140)]:
    h=hit(b.translate(V(*d)),o2,ALL)
    if h:print(' 통',d,h)
tr=L('overflow_trough')
print('넘침 받이 함께',[hit(tr.translate(V(9*(z>0),0,z)),o2|{'hose_overflow'},ALL) for z in(0,10,60,115)])
hd=L('hose_disp');B=hd.BoundingBox();print('호스',[round(v) for v in(B.xmin,B.xmax,B.ymin,B.ymax,B.zmin,B.zmax)])
for x0,y0 in((110,248),(150,248),(60,248)):print('뒤에서 손',x0,hit(cq.Solid.makeBox(40,45,130,V(x0,y0,850)),o2,ALL))
