import sys,glob,trimesh,probe
from multiprocessing import Pool
DOOR=("door_ring","door_trim","door_lens","door_bowl","door_gasket","door_magnet","hinge_door","hinge_pin","hinge_barrel","pin_plug","plug_lock","latch_hook","door_frame","hinge_glass","glass_","bowl_sleeve","ring_sleeve","hinge_contact","zz")
OUT=("door_seal_soft","door_catch","door_switch","door_hall","front_lip")
M={f[:-4]:trimesh.load(f,force='mesh') for f in glob.glob('*.stl') if not f.startswith(OUT)}
door=[n for n in M if n.startswith(DOOR)]
DI=tuple(float(v) for v in sys.argv[1].split(',')); S=sys.argv[2];V=sys.argv[3];AM=int(sys.argv[4])
def job(a):
    global M
    if V!='A':
        M={k:v for k,v in M.items() if k!='front_panel'}
        import numpy as np
        def H(h,X,Y,Z):
            R,hh=float(V[1:4]),h.copy(); xx,zz=np.meshgrid(X,Z,indexing='ij'); flat=(np.hypot(xx-343,zz-530)>R)|(np.abs(zz-530)>176)
            for j,y in enumerate(Y):
                if y>0: hh[:,j,:]|=flat
            hh[:,Y>5,:]=True
            return hh
        probe.HARD[0]=H
    if V.endswith('b'):
        m=M['door_ring'].copy(); v=m.vertices; k=(np.abs(np.abs(v[:,2]-530)-115)<9)&(v[:,0]>563)&(v[:,1]>-23.8); v[k,1]=-23.8; m.vertices=v; M['door_ring']=m
    K=dict(reach=40,back=5.6,shift=a,step=1.0);ax=((597.5,-22.),530.);out=[]
    for w,d,k,an,at in [x for x in probe.run(M,door,*ax,AM,half=126 if S=='mid' else 250,dias=DI,**K) if x[2]]:
        h=probe.H,probe.HZ;probe.H,probe.HZ=.5,1.0
        F=[x for x in probe.run(M,door,*ax,min(max(an)+5,AM),half=126 if abs(at[2]-530)<80 else 250,dias=(d,),amin=max(min(an)-5,0),**K) if x[0]==w]
        probe.H,probe.HZ=h;out.append((w,d,k,F[0][2],min(an),max(an),[round(v,1) for v in at],F[0][4]))
    return a,out
P=[(0,0,0)] if S=='nom' else [(x,y,-.9) for y in(-.8,0,.8) for x in(-1.1,0,1.1)]+([(0,0,0)] if S=='mid' else [])
if __name__=='__main__':
    print('고정:',[n for n in M if n not in door])
    with Pool(4) as p:
        for a,o in p.imap(job,P): print(a,sum(r[3] for r in o),o,flush=True)
