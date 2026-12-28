import json,sys
for t in sys.argv[1:]:
    d=json.load(open('/home/user/w/r3s/%s.json'%t)); a=[(v['netmax'],v['pkmax'],k,v['netat'],v['at']) for k,v in d.items() if isinstance(v,dict) and 'netmax' in v]
    print(t,'umax',round(d['umax'],1),'kg',{k:round(v) for k,v in d['mass_kg'].items()})
    for q in sorted(a,reverse=True)[:6]: print('   ',q)
