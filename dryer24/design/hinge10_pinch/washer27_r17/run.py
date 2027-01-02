# 세탁기 r14. 쓰기: wq.py sx sy AM 굵기들 [뺄 부품,..]
import sys,os,glob,trimesh
os.chdir('/root/work/w17e');sys.path.insert(0,'.');import probeo as probe
sx,sy,AM=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);DI=tuple(map(float,sys.argv[4].split(',')));ex=sys.argv[5].split(',') if len(sys.argv)>5 else []
M={f[:-4]:trimesh.load(f,force='mesh') for f in glob.glob('*.stl')};M={k:v for k,v in M.items() if k not in ex}
DOOR=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge_door','hinge_barrel','hinge_pin','pin_plug','plug_lock','hinge_glass','ring_sleeve','glass_seal','glass_rest','earth_tab','scr_trim','scr_bowlh')
door=[n for n in M if n.startswith(DOOR)];probe.H,probe.HZ=.6,1.2;sh=(sx,sy,-.9) if sx or sy else (0,0,0)
if 0: print('본체 쪽:',sorted(n for n in M if n not in door))
r=[(w,d,n,min(q),max(q),[round(float(v),1) for v in at]) for w,d,n,q,at in probe.run(M,door,(597.5,-22.),530.,AM,half=126,dias=DI,reach=40,back=30.,shift=sh,step=1.0) if n]
print('빼고' if ex else '모두',sh,r,flush=True)
import numpy as np
for (w,d),v in probe.OUT.items():
    a=np.concatenate(v);z=np.abs(a[:,2]-530);print(w,d,len(a),'|z| 분포',dict(zip(['0-30','30-60','60-90','90-126'],np.histogram(z,[0,30,60,90,127])[0].tolist())),'각도',sorted(set(a[:,3].tolist())),'x',np.percentile(a[:,0],[2,50,98]).round(1),'y',np.percentile(a[:,1],[2,50,98]).round(1))
