src=open('path2.py').read().split("base=fix")[0]; exec(src)
import sys
base=fix+['hinge_fixed','finger_guard']; W=['hinge_washer_1','hinge_washer_2']
def pinS():
    p=L('hinge_pin'); c=np.array([525,-22,530]); p.vertices=(p.vertices-c)*[.96,.96,.999]+c; return p
for a in (0,30,45,100): print('핀 길, 문',a,go(mgr(base+door+leaf+W,a),pinS(),{'위':(0,0,1),'아래':(0,0,-1)},320,step=1.),flush=True)
for n in plug: print('마개',n,go(mgr(base+door+leaf,30),shrink(L(n),.1),{'위':(0,0,1),'아래':(0,0,-1)},100,step=1.),flush=True)
ZB=[(523,454),(528,485),(528,575),(523,606)]
m=mgr(base+W)
for d in(8,9.6): print('M5 비트',d,[chk(m,(x,-3.3,z),(0,-1,0),d) for x,z in ZB],flush=True)
fx=mgr(base+W); N=['hinge_door','door_trim','hinge_barrel_1','hinge_barrel_2','door_ring','door_lens','door_seal_soft']; O={n:shrink(L(n),.15) for n in N}
for a in (0,10,20,30,40,50,60,75,90,100):
    T=R(np.radians(a),[0,0,1],[525,-22,0]); best=(0,)
    for th in range(180,375,5):
        v=np.array((math.cos(math.radians(th)),math.sin(math.radians(th)),0)); w=60;who=None
        for n in N:
            for t in np.arange(1,w,2.):
                X=np.eye(4); X[:3,3]=v*t; c,k=fx.in_collision_single(O[n],X@T,return_names=True)
                if c: w,who=t,(n,sorted(k)); break
            if w<=1: break
        if w>best[0]: best=(w,th,who)
        if w==60: break
    print('문',a,best,flush=True)
