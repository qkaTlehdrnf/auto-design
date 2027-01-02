# 세탁기 r14. 쓰기: wq.py sx sy AM 굵기들 [뺄 부품,..]
import sys,os,glob,trimesh
os.chdir('/root/work/w27q');sys.path.insert(0,'.');import probe
sx,sy,AM=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);DI=tuple(map(float,sys.argv[4].split(',')));ex=[];DY=float(sys.argv[5])
M={f[:-4]:trimesh.load(f,force='mesh') for f in glob.glob('*.stl')};M={k:v for k,v in M.items() if k not in ex}
[M[n].apply_translation([0,-DY,0]) for n in M if n.startswith(('door_inner','glass_seal','door_bowl','glass_rest','scr_bowlh'))]
DOOR=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge_door','hinge_barrel','hinge_pin','pin_plug','plug_lock','hinge_glass','ring_sleeve','glass_seal','glass_rest','earth_tab','scr_trim','scr_bowlh')
door=[n for n in M if n.startswith(DOOR)];probe.H,probe.HZ=.5,1.0;sh=(sx,sy,-.9) if sx or sy else (0,0,0)
if 0: print('본체 쪽:',sorted(n for n in M if n not in door))
r=[(w,d,n,min(q),max(q),[round(float(v),1) for v in at]) for w,d,n,q,at in probe.run(M,door,(597.5,-22.),530.,AM,half=126,dias=DI,reach=40,back=5.6,shift=sh,step=1.0) if n]
print('유리 묶음 바깥으로',DY,sh,r,flush=True)
