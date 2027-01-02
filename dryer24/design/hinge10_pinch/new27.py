import sys,os
sx,sy,AM=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);DI=tuple(map(float,sys.argv[4].split(',')));os.chdir('/root/work/h27n');sys.path.insert(0,'.');sys.argv=['x','12','mid','A','12']
import pg,probe
sh=(sx,sy,-.9) if sx or sy else (0,0,0);probe.H,probe.HZ=.5,1.0
print('05:0x 판 + 막이 s2n1b',sh,AM,[(w,d,n,min(g),max(g),[round(float(a),1) for a in at]) for w,d,n,g,at in probe.run(pg.M,pg.door,(597.5,-22.),530.,AM,half=126,dias=DI,reach=40,back=5.6,shift=sh,step=1.0) if n],flush=True)
