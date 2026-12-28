import json,sys
for t in sys.argv[1:]:
    o=json.load(open(t+'.json')); print(t,'n',o['nodes'],'s',round(o['mag_scale'],3),'off',round(o['force_centre_offset_mm']),'u',round(o['umax'],1),'kg/m',round(sum(o['kg_per_m'].values())),{k:round(v) for k,v in o['kg_per_m'].items()},'coil',round(o['coil_net99']),round(o['coil_max']),round(o['sec']))
    for m in('plate','rib','strap'): q=o[m]; print('  ',m,*[round(q[k]) for k in('net999','netmax','pk999','pkmax')],q['at'],q['netat'])
