import sys; sys.argv=['x']
src=open('path.py').read().split("ZB=[")[0]; exec(src)
def shrink(m,e):  # 법선 반대로 e 만큼
    m=m.copy(); m.merge_vertices(); m.vertices-=m.vertex_normals*e; return m
def go(m,obj,dirs,mx,T0=np.eye(4),step=.5):
    out={}
    for nm,v in dirs.items():
        h=None
        for t in np.arange(step,mx,step):
            X=np.eye(4); X[:3,3]=np.array(v)*t; c,k=m.in_collision_single(obj,X@T0,return_names=True)
            if c: h=(round(float(t),1),sorted(k)); break
        out[nm]=h or '빠짐'
    return out
base=fix+['hinge_fixed','finger_guard']
pin=L('hinge_pin').copy(); pin.vertices=(pin.vertices-[525,-22,530])*[.96,.96,.999]+[525,-22,530]
print('핀 (반지름 0.14 줄여):'); 
for a in (0,100):
    print(a,go(mgr(base+door+leaf,a),pin,{'위':(0,0,1),'아래':(0,0,-1)},260,step=1.))
plug1,plug2=L('pin_plug_1'),L('pin_plug_2')
def rest(m,names):
    for n in names: m.add_object(n,L(n))
print('문만 (날개는 남김) 문 좌표에서: 0도 기준, 다른 고정 부품 없이')
m=CM(); rest(m,leaf+['hinge_pin'])
s=2**-.5
for n in door[:-1]+['door_seal_soft']:
    print(' ',n,go(m,shrink(L(n),.12),{'앞':(0,-1,0),'뒤':(0,1,0),'왼쪽':(-1,0,0),'왼뒤':(-s,s,0),'왼앞':(-s,-s,0)},80,step=1.))
print('문+날개+원통 한 덩어리, 핀 뺀 뒤 (문 100도), 바깥으로')
fx=mgr(base+['hinge_washer_1','hinge_washer_2'])
import collections
for a in (90,100):
    T=R(np.radians(a),[0,0,1],[525,-22,0]); best=None
    objs=[shrink(L(n),.15) for n in door+leaf]
    for th in range(180,361,15):
        v=(math.cos(math.radians(th)),math.sin(math.radians(th)),0); w=999;who=None
        for n,o in zip(door+leaf,objs):
            r=go(fx,o,{'d':v},50,T,1.)['d']
            if r!='빠짐' and r[0]<w: w,who=r[0],(n,r[1])
        print(a,'방향',th,'빠짐' if who is None else (w,who))
print('막이', go(mgr(fix),shrink(L('finger_guard'),.1),{'앞':(0,-1,0)},40), '막이를 받침 뒤에:',go(mgr(fix+['hinge_fixed']),shrink(L('finger_guard'),.1),{'앞':(0,-1,0)},40))
print('받침 (막이 있는 채)',go(mgr(fix+['finger_guard']),shrink(L('hinge_fixed'),.1),{'앞':(0,-1,0)},40))
