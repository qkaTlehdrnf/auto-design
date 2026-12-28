"""새 경첩: 나사 공구 길과 핀 길, 순서별. 공구 = 비트 Ø(d) 길이 150 + 손잡이 Ø40 길이 120 (머리에서 90 mm 뒤)"""
import trimesh,numpy as np,glob,os,math,itertools
CM=trimesh.collision.CollisionManager; R=trimesh.transformations.rotation_matrix
L=lambda n:trimesh.load(f's/{n}.stl',force='mesh')
door=['door_ring','door_trim','door_lens','door_bowl','door_gasket','door_magnet','latch_hook','door_seal_soft']; leaf=['hinge_door','hinge_barrel_1','hinge_barrel_2']; plug=['pin_plug_1','pin_plug_2']
fix=['body','control_skin','band_control','kick_flap','knob','drawer','band_drawer','display_lens','blank_cover']
def mgr(names,a=0):
    m=CM(); T=R(np.radians(a),[0,0,1],[525,-22,0])
    for n in names: m.add_object(n,L(n),T if n in door+leaf+plug+['hinge_pin'] else np.eye(4))
    return m
def tool(p,v,d,rh=20,reach=90):
    v=np.array(v,float); v/=np.linalg.norm(v); p=np.array(p,float)
    b=trimesh.creation.cylinder(d/2,segment=[p+v*.6,p+v*reach]); h=trimesh.creation.cylinder(rh,segment=[p+v*reach,p+v*(reach+120)]); return b,h
def chk(m,p,v,d,reach=90):
    r=[]
    for k,t in zip(('비트','손잡이'),tool(p,v,d,20,reach)):
        c,n=m.in_collision_single(t,return_names=True)
        if c: r.append((k,sorted(n)))
    return r or '통과'
ZB=[(523,454),(528,485),(528,575),(523,606)]
print('== 받침 나사 4개 앞에서 (머리 y -3.2)')
base=fix+['hinge_fixed','finger_guard']
for nm,s,a in (('경첩 날개·원통 없음',base,0),('날개·원통·핀 있음, 105도',base+leaf+['hinge_pin'],105),('날개 있음 0도 (문 뗌)',base+leaf+['hinge_pin'],0)):
    m=mgr(s,a)
    for d in (8,10): print(nm,'비트',d,[chk(m,(x,-3.3,z),(0,-1,0),d) for x,z in ZB])
print('== 문 나사 4개 (문 뒤에서), 각도별')
SCR=[(300+math.sqrt(212**2-e*e),530+e) for e in(-160,-143,143,160)]
for a in (80,90,95,100,105):
    m=mgr(base+door+leaf+plug+['hinge_pin'],a); T=R(np.radians(a),[0,0,1],[525,-22,0]); v=T[:3,:3]@np.array([0,1,0.])
    for d in (6,8,10):
        print(a,'도 비트',d,[chk(m,(T@np.array([x,-18.6,z,1]))[:3],v,d) for x,z in SCR])
print('== 핀 빼는 길 (위/아래), 마개 빼고, 문 붙은 채 / 뗀 채')
for nm,s in (('문 붙음',base+door+leaf),('문 뗌',base+leaf)):
    for a in (0,100):
        m=mgr(s,a); pin=L('hinge_pin')
        for sg in (1,-1):
            h=None
            for t in np.arange(1,190,1.):
                c,n=m.in_collision_single(pin,R(0,[0,0,1])+np.array([[0]*4,[0]*4,[0,0,0,sg*t],[0]*4]),return_names=True)
                if c: h=(t,sorted(n)); break
            print(nm,a,'위' if sg>0 else '아래',h or '빠짐')
print('== 문 뗄 때: 문이 날개에서 빠지는 길 (100도에서 문 앞쪽으로)')
for a in (90,100):
    m=mgr(base+leaf+['hinge_pin']+plug,a); T=R(np.radians(a),[0,0,1],[525,-22,0]); f=T[:3,:3]@np.array([0,-1,0.])
    hit={}
    for n in door:
        for t in np.arange(.5,60,1.):
            X=np.eye(4); X[:3,3]=f*t; c,k=m.in_collision_single(L(n),X@T,return_names=True)
            if c: hit[n]=(t,sorted(k)); break
    print(a,hit or '빠짐')
print('== 받침+막이 앞으로 빼기'); m=mgr(fix)
for n in ('hinge_fixed','finger_guard'):
    r=None
    for t in np.arange(.5,40,.5):
        X=np.eye(4); X[1,3]=-t; c,k=m.in_collision_single(L(n),X,return_names=True)
        if c: r=(t,sorted(k)); break
    print(n,r or '빠짐')
