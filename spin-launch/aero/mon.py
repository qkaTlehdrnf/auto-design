import sys,csv,numpy as np
for n in sys.argv[1:]:
    try:
        r=list(csv.reader(open(f'/home/user/w/aero/{n}/history.csv'))); H=[h.strip().strip('"') for h in r[0]]; a=[x for x in r[1:] if len(x)==len(H)]
        for k in np.linspace(0,len(a)-1,6).astype(int): print(n,{c:round(float(a[k][H.index(c)]),4) for c in ('Inner_Iter','rms[Rho]','CD','CL','CMy','CD(body)','CD(base)') if c in H})
    except Exception as e: print(n,e)
