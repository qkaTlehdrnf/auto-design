import json,sys
for t in sys.argv[1:]:
    d=json.load(open('/home/user/w5/cb/'+t+'.json'));print(t,{k:(round(v['netmax']),round(v['pkmax'])) for k,v in d.items() if isinstance(v,dict) and 'netmax' in v},{k:round(v,1) for k,v in d['mass_kg_model'].items() if k in('C','front','web','dia')})
