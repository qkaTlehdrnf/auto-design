# 견줌: base / ext (문 고리 끝 +3) / gN (막이 겉면을 N mm 뒤로, 높이 ±37, x<592). 굵기 8.6~14, 0~20도
import sys,os
v,sx,sy=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);os.chdir('/root/work/'+('h27e3' if v=='ext' else 'h27s'));sys.path.insert(0,'.');sys.argv=['x','12','mid','A','12']
import pg,probe,numpy as np
from matplotlib.path import Path
probe.H,probe.HZ=.5,1.0
def H(h,X,Y,Z):
    XX,YY=np.meshgrid(X,Y,indexing='ij');q=np.c_[XX.ravel(),YY.ravel()];o=h.copy();m=pg.M['finger_guard'];c=int(round(float(v[1:])/.5));n=0
    for k,z in enumerate(Z):
        if abs(z-530)>37: continue
        s=m.section(plane_origin=(0,0,z+.013),plane_normal=(0,0,1))
        if s is None: continue
        f=np.zeros(len(q),bool)
        for L in s.discrete: f^=Path(L[:,:2]).contains_points(q)
        f=f.reshape(XX.shape);g=np.zeros_like(f);g[:,c:]=f[:,:-c];d=f&~g&(XX<592);n+=d.sum();o[:,:,k]&=~d
    print('깎은 mm3',n*.25);return o
if v[0]=='g': probe.HARD[0]=H
sh=(sx,sy,-.9) if sx or sy else (0,0,0)
print(v,sh,[(w,d,n,min(g),max(g),[round(float(a),1) for a in at]) for w,d,n,g,at in probe.run(pg.M,pg.door,(597.5,-22.),530.,20,half=126,dias=(8.6,10,11,12,13,14),reach=40,back=5.6,shift=sh,step=1.0) if n],flush=True)
