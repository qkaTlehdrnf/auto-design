import sys; src=open('path2.py').read().split("base=fix")[0]; exec(src)
base=fix+['hinge_fixed','finger_guard']
def pen(a,b):   # 닿는 자리
    m=CM(); m.add_object('a',a); c,d=m.in_collision_single(b,return_data=True); p=np.array([x.point for x in d]); return c,(p.min(0).round(1),p.max(0).round(1)) if c else None
r,l=L('door_ring'),L('hinge_door')
for t in (0,.2,.5,1):
    q=r.copy(); q.apply_translation([0,t,0]); print('테(고리)를 뒤로',t,'날개와 닿는 자리',pen(l,q))
print('원통만',pen(L('hinge_barrel_1'),(lambda q:(q.apply_translation([0,1,0]),q)[1])(r.copy())))
pin=L('hinge_pin'); pin.apply_translation([0,0,-18]); print('핀이 금속 테와 닿는 자리',pen(L('door_trim'),pin))
print('위·아래 끝까지 금속 테를 뺀 상태의 핀 길',go(mgr([n for n in base]+[n for n in door if n!='door_trim']+leaf,100),(lambda p:(setattr(p,'vertices',(p.vertices-[525,-22,530])*[.96,.96,.999]+[525,-22,530]),p)[1])(L('hinge_pin')),{'위':(0,0,1),'아래':(0,0,-1)},260,step=2.))
fx=mgr(['body','hinge_fixed','finger_guard']); N=['hinge_door','door_trim','hinge_barrel_1','hinge_barrel_2','door_ring','door_lens']; O={n:shrink(L(n),.15) for n in N}
for a in range(10,106,10):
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
    print('문',a,'도 가장 멀리',best,flush=True)
