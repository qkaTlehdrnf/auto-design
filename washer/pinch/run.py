# 세탁기 r14. 쓰기: wq.py sx sy AM 굵기들 [뺄 부품,..]
import sys,os,glob,trimesh
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(os.environ.get('STL','stl'));sys.path.insert(0,HERE);import probe
sx,sy,AM=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]);DI=tuple(map(float,sys.argv[4].split(',')));ex=sys.argv[5].split(',') if len(sys.argv)>5 else []
M={f[:-4]:trimesh.load(f,force='mesh') for f in glob.glob('*.stl')};M={k:v for k,v in M.items() if k not in ex}
DOOR=('door_ring','door_frame','door_trim','door_lens','door_bowl','door_inner','door_hook','bowl_pad','glass_','hinge_glass_pad','hinge_door','hinge_barrel','hinge_bush','hinge_contact','hinge_pin','pin_plug','ring_sleeve')
door=[n for n in M if n.startswith(DOOR)];probe.H,probe.HZ=.5,1.0;sh=(sx,sy,-.9) if sx or sy else (0,0,0)
if 0: print('본체 쪽:',sorted(n for n in M if n not in door))
r=[(w,d,n,min(q),max(q),[round(float(v),1) for v in at]) for w,d,n,q,at in probe.run(M,door,(525.,-22.),440.,AM,half=126,dias=DI,reach=40,back=17.,shift=sh,step=1.0) if n]
print('빼고' if ex else '모두',sh,r,flush=True)
