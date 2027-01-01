import sys,math
n=sys.argv[1]; cur=None; R=[]
for l in open(n+'.dat'):
    if 'set' in l and 'time' in l: cur=[]; R.append((l.split()[0],l.split('set')[1].split()[0],float(l.split()[-1]),cur)); continue
    try: v=[float(x) for x in l.split() if "_" not in x]
    except: continue
    if v and cur is not None: cur.append(v)
for k,s,t,c in R:
    if k=='displacements': print(f'\n{n} t{t:.0f} 모서리 {min(r[3] for r in c):.2f}~{max(r[3] for r in c):.2f}',end='')
    elif k=="stresses" and c: print(f' {s} %.0f'%max(math.sqrt(.5*((a-b)**2+(b-d)**2+(d-a)**2)+3*(e*e+f*f+g*g)) for _,_,a,b,d,e,f,g in c),end='')
    elif c: print('/%.4f'%max(r[2] for r in c),end='')
print()
