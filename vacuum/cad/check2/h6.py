import hold5 as h
doc=[('mica_rear','batt_case'),('mica_front','batt_contact'),('mica_bms','bms'),('vent_film','batt_case'),('filter_seal','filter_drawer'),('filter_seal_b','filter_drawer'),('neck_glue','neck'),('neck_glue','head')]+[(f'series_link_{i}',f'cell_{i}') for i in range(1,6)]
g=h.J['parts']; R={p['name']:p for p in g}
for root,grp in (('batt_case','배터리'),('fh_cover','바닥헤드'),('cup','먼지통'),('fan_shroud','모터'),('wand_tube','봉'),('fh_spigot','바닥헤드')):
    print('##',root); o=h.run(doc,root); h.show({n:v for n,v in o.items() if R[n]['grp']==grp and n!='fh_hose'},3)
