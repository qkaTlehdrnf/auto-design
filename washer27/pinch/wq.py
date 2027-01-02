import sys,os,glob,trimesh; sys.path.insert(0,'/root/pq'); import probe
sx,sy,AM=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]); DI=tuple(map(float,sys.argv[4].split(','))); BK=float(sys.argv[5]); H=float(sys.argv[6])
M={os.path.basename(f)[:-4]:trimesh.load(f,force='mesh') for f in glob.glob('/root/pq/stl/*.stl')}
DOOR=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge_door','hinge_barrel','hinge_pin','pin_plug','plug_lock','hinge_glass','ring_sleeve','glass_','earth_tab','scr_trim','scr_bowl','bowl_sleeve')
door=[n for n in M if n.startswith(DOOR)]; probe.H,probe.HZ=H,2*H; sh=(sx,sy,-.9) if sx or sy else (0,0,0)
for w,d,n,q,at in probe.run(M,door,(597.5,-22.),530.,AM,half=126,dias=DI,reach=40,back=BK,shift=sh,step=1.0 if H<.7 else 2.0):
    if n: print(sh,w,d,n,min(q),max(q),[round(float(v),1) for v in at],flush=True)
print('끝',sh)
