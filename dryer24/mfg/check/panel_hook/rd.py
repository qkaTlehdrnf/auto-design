import sys,re
t=open(sys.argv[1]+'.dat').read().split('displacements')[1:]
r=[]
for b in t:
    v=[float(l.split()[3]) for l in b.splitlines()[1:] if len(l.split())==4]
    if v: r.append((max(map(abs,v)),max(v)))
print(sys.argv[1],[f'누른 점 {r[i][0]:.2f} / 벽 줄 {r[i+1][0]:.2f}' for i in range(0,len(r)-1,2)])
