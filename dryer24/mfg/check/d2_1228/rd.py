import sys
r=[];c=None
for l in open(sys.argv[1]+'.dat'):
    if 'displacements' in l: c=[];r.append((l.split('set')[1].split()[0],c))
    elif 'plastic' in l: c=[];r.append(('PEEQ',c))
    else:
        v=l.split()
        if len(v)>=3 and c is not None:
            try:c.append(float(v[2 if r[-1][0]=='PEEQ' else 3]))
            except: pass
print(sys.argv[1],[(k,round(min(c),3),round(max(c),3)) for k,c in r if c])
