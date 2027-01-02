import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from hinge3_mesh import *;import glob
src,xlo,out=sys.argv[1],float(sys.argv[2]),sys.argv[3];D={}
for f in sorted(glob.glob(src+'/*.step')):
    n=os.path.basename(f)[:-5]
    try:p,b,m=pts(f,xlo)
    except Exception as e:print(n,'ERR',e);continue
    p=np.unique(np.round(p/.25).astype(int),axis=0)*.25 if len(p) else p
    print(n,len(p),b,flush=True)
    if len(p):D[n]=(p,m)
pickle.dump(D,open(out,'wb'))
