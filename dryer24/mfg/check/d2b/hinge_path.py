# 단면 2D 확인: 받침의 고리(모든 z 단면 합)가 본체 홈을 지나는지. 홈 폭을 바꿔 가며
import trimesh,numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from shapely import affinity,prepared
import heapq
def secs(n,zs):
    m=trimesh.load(f'step_d2/{n}.stl',force='mesh'); o=[]
    for z in zs:
        s=m.section(plane_origin=(0,0,z+.013),plane_normal=(0,0,1))
        if s: o+=[Polygon(l[:,:2]).buffer(0) for l in s.discrete if len(l)>3]
    return unary_union(o)
hf=secs('hinge_fixed',(484,490,496,501,505,515,530,545,557,560,570,577)).buffer(-.03).simplify(.02)
def run(x0,x1,hf,S=.25,A=1.,goal=40):
    b=unary_union([box(440,0,x0,.8),box(x1,0,541,.8),box(541,-3,600,-2.2),box(540.6,-3,541.4,.8)]); pb=prepared.prep(b); memo={}
    def ok(k):
        if k not in memo: memo[k]=not pb.intersects(affinity.translate(affinity.rotate(hf,k[2]*A,origin=(525,-22)),k[0]*S,k[1]*S))
        return memo[k]
    s=next((k for k in((0,0,0),(0,1,0),(0,2,0),(-1,1,0),(1,1,0)) if ok(k)),None)
    if s is None: return '시작 불가'
    h=lambda k:max(0,goal/S-k[1]); Q=[(h(s),0,s)]; P={s}; n=0
    while Q and n<400000:
        f,g,k=heapq.heappop(Q); n+=1
        if h(k)<=0: return '됨',n,k
        for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=(k[0]+d[0],k[1]+d[1],k[2]+d[2])
            if q in P or abs(q[0]*S)>45 or abs(q[1]*S)>60 or abs(q[2]*A)>170: continue
            if ok(q): P.add(q); heapq.heappush(Q,(g+1+2*h(q),g+1,q))
    return '길 없음' if not Q else '한도',n
base=secs('hinge_fixed',(484,490,496,501,505,515,530,545,557,560,570,577))
Z=[433,445,460,470,476,481.5,484,490,496,501,505,515,530,545,557,560,570,577,579,584,592,605,620,628]
G=[secs('finger_guard',(z,)) for z in Z]; F=[]
hz=[secs('hinge_fixed',(z,)) for z in Z]; bz=[secs('body',(z,)).intersection(box(440,-10,600,3)) for z in Z]
F=[prepared.prep(unary_union([h,b]).buffer(-.05)) for h,b in zip(hz,bz)]
import itertools
o=(525,-22)
def go(x1,c,cut=0,S=.25,A=1.,goal=40):
    st=[]
    for g,z in zip(G,Z):
        b=[box(440,0,507.5,.8),box(x1,0,541,.8),box(541,-3,600,-2.2),box(540.6,-3,541.4,.8)] if 480<z<580 else [box(440,0,541,.8),box(541,-3,600,-2.2)]
        gg=g.difference(box(500,-30,521.6+cut,5)) if cut else g
        st.append(prepared.prep(unary_union(b+[gg])))
    H=[unary_union([h.intersection(box(400,-60,600,.7)).buffer(c),h.buffer(-.05)]) for h in hz]; idx=[i for i in range(len(Z)) if not H[i].is_empty]; memo={}
    def ok(k):
        if k not in memo: memo[k]=not any(st[i].intersects(affinity.translate(affinity.rotate(H[i],k[2]*A,origin=o),k[0]*S,k[1]*S)) for i in idx)
        return memo[k]
    s=next((k for k in((0,0,0),(0,1,0),(0,2,0),(-1,1,0),(1,1,0),(-1,2,0),(1,2,0)) if ok(k)),None)
    if s is None: return '시작 불가'
    h=lambda k:max(0,goal/S-k[1]); Q=[(h(s),0,s)]; P={s}; n=0
    while Q and n<60000:
        f,g_,k=heapq.heappop(Q); n+=1
        if h(k)<=0: return '됨',n,k
        for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=(k[0]+d[0],k[1]+d[1],k[2]+d[2])
            if q in P or abs(q[0]*S)>45 or abs(q[1]*S)>60 or abs(q[2]*A)>170: continue
            if ok(q): P.add(q); heapq.heappush(Q,(g_+1+2*h(q),g_+1,q))
    return '길 없음' if not Q else '한도',n
for x1,c in((519,0),(521,.3),(521,.5)): print('막이 먼저, 받침 뒤에서',x1,c,go(x1,c),flush=True)
# 막이를 나중에: 받침과 겹치는 왼쪽 발을 깎으면
def srch2(cut,c=.3):
    GG=[g.difference(box(500,-9,521.6+cut,5)) if 481<z<579 else g for g,z in zip(G,Z)]
    def ok(k,c): return not any(f.intersects(affinity.translate(g,k[0]*.5,k[1]*.5).buffer(c-.02)) for f,g in zip(F,GG))
    s=(0,0); Q=[(0,s)]; P={s}
    while Q:
        g_,k=heapq.heappop(Q)
        if k[1]*.5<-45: return '됨',k
        for d in((1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,-1)):
            q=(k[0]+d[0],k[1]+d[1])
            if q in P or abs(q[0])>80 or q[1]>2: continue
            if ok(q,c if q[1]<-3 else 0): P.add(q); heapq.heappush(Q,(q[1],q))
    return '길 없음'
for cut in(2,3,4,5,6,8): print('막이 왼쪽 발 깎기',cut,srch2(cut),flush=True)
