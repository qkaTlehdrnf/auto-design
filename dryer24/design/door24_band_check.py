import bpy,trimesh,numpy as np,math,glob
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
A=sorted(f[:-4] for f in glob.glob('*.stl')); K={n:trimesh.load(n+'.stl') for n in A}
for n in A: print(n,K[n].bounds.round(1).tolist()) if 'FAST' not in n and n.startswith(('door','hinge_d','hinge_g','glass')) else 0
C=np.array([300,0,530.])
still=[n for n in('hinge_fixed','finger_guard','front_panel','door_seal_soft','door_catch','door_switch','blank_cover','door_hall','hinge_tap_1','hinge_tap_2') if n in K]+[n for n in A if 'scr_hinge' in n]
door=[n for n in A if n not in still and not n.startswith(('hinge_bush','hinge_barrel','hinge_pin','ring'))and n!='door_hall']
steel=[n for n in door if n.startswith(('door_band','hinge_door','hinge_glass','FAST'))]
col={'door_band':'r','door_ring':'#555','door_trim':'#b90','door_bowl':'c','door_lens':'b','hinge_door':'m','latch_hook':'k','door_gasket':'y','hinge_glass_pad':'orange'}
fig,ax=plt.subplots(2,4,figsize=(26,12))
for a,d in zip(ax.flat,(0,15,35,46,60,90,150,176)):
    t=np.radians(d);u=np.array([np.cos(t),0,np.sin(t)]);nn=np.array([-np.sin(t),0,np.cos(t)])
    for n in door:
        s=K[n].section(nn,C)
        if s is None: continue
        for e in s.discrete:
            r=(e-C)@u
            if r.max()>100: a.plot(r,e[:,1],color=col.get(n,'g'),lw=1.3)
    a.set_xlim(160,245);a.set_ylim(40,-40);a.set_aspect('equal');a.set_title(str(d));a.grid(alpha=.3)
plt.tight_layout();plt.savefig('sec.png',dpi=65)
T={n:BVHTree.FromPolygons(K[n].vertices.tolist(),K[n].faces.tolist()) for n in A}
op=[n for n in door if n not in('door_lens','door_bowl')]
def shoot(P,D,skip=()):
    b=None
    for n in op:
        h=T[n].ray_cast(Vector(P),Vector(D),260)
        if h[0] is not None and(b is None or h[3]<b[0]): b=(h[3],n,np.array(h[2] if 0 else h[0]))
    return b
def rep(c,P,n0): print('  ',{k:v for k,v in c.items() if k in steel},'/',n0, [(k,'r%.0f~%.0f'%(min(x[1] for x in P if x[0]==k),max(x[1] for x in P if x[0]==k)),sorted({int(round(x[2]/15)*15) for x in P if x[0]==k})[:14]) for k in {x[0] for x in P}])
for el in(0,30,50,65,75):
    c=Counter();P=[];n0=0
    for r in(100,130,150,160,170,180,184.5):
      for a in np.radians(np.arange(0,360,2)):
       for sg in(1,-1):
        u=np.array([np.cos(a),0,np.sin(a)]);d=sg*u*math.sin(math.radians(el))+[0,math.cos(math.radians(el)),0];n0+=1
        b=shoot(C+u*r+[0,-29.2,0],d)
        if b:
            c[b[1]]+=1;q=b[2]-C
            if b[1] in steel:P.append((b[1],np.hypot(q[0],q[2]),math.degrees(math.atan2(q[2],q[0])),q[1]))
    print('앞',el);rep(c,P,n0)
for el in(-60,-30,0,30,60):
    c=Counter();P=[];n0=0
    for r in np.arange(160,245,2.):
      for a in np.radians(np.arange(0,360,1.5)):
        u=np.array([np.cos(a),0,np.sin(a)]);d=u*math.sin(math.radians(el))+[0,-math.cos(math.radians(el)),0];n0+=1
        b=shoot(C+u*r+[0,-14,0]-d*100,d)
        if b:
            c[b[1]]+=1;q=b[2]-C
            if b[1] in steel:P.append((b[1],np.hypot(q[0],q[2]),math.degrees(math.atan2(q[2],q[0])),q[1]))
    print('뒤',el);rep(c,P,n0)
ax_=np.array([525.,-22.])
for ang in(0,1,3,6,10,20,35,50,70,90,105):
    t=math.radians(ang);c,s=math.cos(t),math.sin(t);o=[]
    for n in door:
        v=K[n].vertices.copy();x=v[:,0]-ax_[0];y=v[:,1]-ax_[1];v[:,0]=ax_[0]+c*x-s*y;v[:,1]=ax_[1]+s*x+c*y
        b=BVHTree.FromPolygons(v.tolist(),K[n].faces.tolist())
        for k in still:
            q=len(b.overlap(T[k]))
            if q:o.append((n,k,q))
    print('열림',ang,o,flush=True)
