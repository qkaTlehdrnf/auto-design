import sys
t=open(sys.argv[1]+'.dat').read().split('\n\n'); r=[];cur=None
import re
for l in open(sys.argv[1]+'.dat'):
    if 'displacements' in l: cur=[];r.append(('U',cur))
    elif 'plastic' in l: cur=[];r.append(('P',cur))
    else:
        v=l.split()
        if len(v)>=3 and cur is not None:
            try: cur.append(float(v[3] if r[-1][0]=='U' else v[2]))
            except Exception: pass
print(sys.argv[1],[(k,round(max(map(abs,c)),3) if k=='U' else round(max(c),4)) for k,c in r if c])
