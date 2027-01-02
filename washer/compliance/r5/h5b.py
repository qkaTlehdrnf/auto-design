# 거리별 눌림 수, 가장 작은 틈
import sys,os,glob,trimesh,numpy as np
S=sys.argv[1];back=float(sys.argv[2]);pass
src=open('/mnt/project-files/washer27/compliance/r17_probe.py').read().replace('H, HZ, STEP, SPAN = .75','H, HZ, STEP, SPAN = .5').replace("hit[w, d].append((float(at), len(k), [","RR.append((w,d,float(at),np.hypot(X[k[:,0]]-px,Y[k[:,1]]-py),Z[k[:,2]])); hit[w, d].append((float(at), len(k), [")
DI=(8.6,);RR=[];g={'RR':RR};exec(compile(src,'p','exec'),g)
M={os.path.basename(f)[:-4]:trimesh.load(f,force='mesh') for f in glob.glob(S+'/stl/*.stl')}
DOOR=('door_ring','door_trim','door_lens','door_frame','door_bowl','door_inner','hinge_door','hinge_barrel','hinge_pin','pin_plug','plug_lock','hinge_glass','ring_sleeve','glass_','earth_tab','bowl_pad','hinge_bush','hinge_contact','door_hook','scr_trim','scr_bowl','bowl_sleeve')
door=[n for n in M if n.startswith(DOOR)]
for sh in((0,0,0),):
  RR.clear();g['run'](M,door,(525.,-22.),440.,24,half=60,dias=DI,reach=28,back=back,shift=sh,step=2.0)
  for d in DI:
    for w in('닫을 때','열 때'):
      r=[x for x in RR if x[0]==w and x[1]==d]
      a=np.concatenate([x[3] for x in r]) if r else np.array([]);A=np.concatenate([np.full(len(x[3]),x[2]) for x in r]) if r else a
      h,_=np.histogram(a,[0,40,45,50,55,60,70,80,90,101]);print(S[-4:],sh,d,w,dict(zip(('<40','45','50','55','60','70','80','90','100'),h)),'각도 45까지',sorted(set(A[a<45])),flush=True)
