import cadquery as cq,glob,os
p='/mnt/project-files/dryer24/hp10/out/parts/';V=cq.Vector;L=lambda f:cq.importers.importStep(f).val()
s=L('plinth_filter_cassette_mfg.step');N=['front_panel','hp_module_lower','hp_module_upper','lint_housing','module_seal_gasket','ts_R_gasket','evaporator','front_bulkhead','base_pan']
S={n:L(p+n+'.step') for n in N if os.path.exists(p+n+'.step')}
for dy in(0,-10,-40,-80,-125):
    t=s.translate(V(0,dy,0));print(dy,[(n,round(t.distance(q),2)) for n,q in S.items() if n!='evaporator' and t.distance(q)<2.5])
r=L(p+'plinth_cassette_seal.step').translate(V(0,24.5,0))
print('실을 y124.5~130.5 로',[(n,round(r.intersect(q).Volume(),1)) for n,q in S.items() if n!='evaporator' and r.distance(q)<1e-6])
sp=L(p+'plinth_sponge.step');print('스펀지와 겹침',round(s.intersect(sp).Volume(),1))
