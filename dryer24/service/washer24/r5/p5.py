exec(open('sv4.py').read())
off=('rail_strap','top_panel')
print('도막',[(z,hit(L('rail_strap').translate(V(0,0,z)),off)) for z in(1,3,8,20,60)])
for s in('scr_strap_24','scr_strap_38','scr_rail_L30','scr_disp_f','scr_disp_r'):print(s,drv(s,skip=('top_panel',)))
o=('dispenser_box','top_panel','drawer','drawer_front','dispenser_lid','hose_inlet','hose_disp','rail_strap','overflow_tray')
for d in((5,0,0),(9,0,0),(9,0,5),(9,0,20),(9,0,45),(9,0,80),(9,0,105),(9,0,130)):
    h=hit(L('dispenser_box').translate(V(*d)),o)
    if h:print(' 통',d,h)
print({n:J[n]['proc'][:150] for n in J if '막이' in J[n]['proc'] or 'guard' in n or 'baffle' in n})
print([(s['name'],s['spec'],s['p'],s['ax'],s['clamp'],s['into']) for s in S.values() if s['p'][2]<130 and s['p'][1]<60])
for n in('pump','filter_cap','pump_cover','pump_grommet_1','pump_grommet_2','kick_plate','front_panel','base_pan','hose_sump','hose_drain'):
    b=L(n).BoundingBox();print(n,[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
