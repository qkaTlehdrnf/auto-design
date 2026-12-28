import json,sys
W='/home/user/w/r3s/'
for t in sys.argv[1:]:
    r=json.load(open(W+t+'.json')); print('==',t,'F',round(r['total_force_MN'],2),'umax',round(r['umax'],1),'Ti kg',round(sum(v for k,v in r['mass_kg'].items() if k!='platc')),'platc',round(r['mass_kg'].get('platc',0)),'unit kN',[round(2*a) for a in r['unit_force_kN_half']])
    for k,v in r.items():
        if '/' in k and (v['net999']>330 or v['netmax']>450 or v['pk999']>560): print('  ',k,{a:v[a] for a in('net999','netmax','pk999','pkmax','netat','at')})
