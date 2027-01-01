import sys,math
n=sys.argv[1]; R=[]; cur=None
for l in open(n+'.dat'):
    if 'set' in l and 'time' in l: cur=[]; R.append((l.split()[0],l.split('set')[1].split()[0],cur)); continue
    v=l.split()
    if cur is not None and v:
        try: cur.append([float(x) for x in v])
        except: pass
o=[]
for k,s,c in R:
    if not c: continue
    if k=='displacements':
        if s=='ND': d=c[1][3]-c[0][3]; o.append(f'문끝 {abs(d)/172*485:.2f}')
        else: o.append(f'{s} {min(r[3] for r in c):.2f}~{max(r[3] for r in c):.2f}')
    elif k=='stresses': o.append(s+' %.0f'%max(math.sqrt(.5*((a-b)**2+(b-d)**2+(d-a)**2)+3*(e*e+f*f+g*g)) for _,_,a,b,d,e,f,g in c))
    elif len(c[0])==3: o.append(s+' ep %.4f'%max(r[2] for r in c))
print(n,' | '.join(o))
