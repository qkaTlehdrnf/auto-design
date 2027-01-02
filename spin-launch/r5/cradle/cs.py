import json,sys
for f in sys.argv[1:]:
    d=json.load(open('../'+f+'.json'));r=[(v['netmax'],v['pkmax'],k,v['netat'],v['at']) for k,v in d.items() if isinstance(v,dict) and 'netmax' in v]
    a=max(r);b=max(r,key=lambda q:q[1]);print(f,'단면',a[0],a[2],a[3],'| 국부',b[1],b[2],b[4],'| u %.1f'%d['umax'])
    print('   국부>600:',[(q[1],q[2],q[4]) for q in r if q[1]>600])
