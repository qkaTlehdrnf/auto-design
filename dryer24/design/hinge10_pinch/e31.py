import sys,os
d=sys.argv[1];os.chdir('/root/work/'+d);sys.path.insert(0,'.');sys.argv=['x','5.6','mid','A','107']
import numpy as np,math
from multiprocessing import Pool
import pg
src=open('probe.py').read().replace("if len(k): m = k[len(k) // 2];","if len(k): ALL.append((w,d,at,np.c_[X[k[:,0]],Y[k[:,1]],Z[k[:,2]]])); m = k[len(k) // 2];")
def job(sh):
    ns={};exec(src,ns);ns['ALL']=[];ns['H']=.5;ns['HZ']=1.0
    ns['run'](pg.M,pg.door,(597.5,-22.),530.+46,107,half=48,dias=(5.6,7,8.6,10,12),reach=40,back=5.6,shift=sh,step=1.0)
    o={}
    for w,dd,at,P in ns['ALL']:
        t=math.radians(at);c,s=math.cos(t),math.sin(t);dx,dy=P[:,0]-597.5,P[:,1]+22
        for q,p in zip(np.c_[c*dx+s*dy-sh[0],-s*dx+c*dy-sh[1],P[:,2]-530],P): o.setdefault((w,dd,int(q[2]//10*10)),[]).append((at,*[round(float(v),1) for v in(p[0]-597.5,p[1]+22,q[0],q[1])]))
    return sh,{k:(len(v),min(x[0] for x in v),max(x[0] for x in v),v[len(v)//2]) for k,v in o.items()}
if __name__=='__main__':
    with Pool(4) as p:
        for sh,o in p.imap(job,[(0,0,0),(0,-.8,-.9),(1.1,.8,-.9),(-1.1,0,-.9)]):
            print(d,sh);[print('   ',k,v) for k,v in sorted(o.items())];sys.stdout.flush()
