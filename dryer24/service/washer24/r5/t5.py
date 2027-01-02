exec(open('sv4.py').read())
import itertools
k=('kick_plate','guard_plate_R')
g=L('guard_plate_R')
for d in((0,-5,0),(0,-10,0)):
  for n in('front_panel','front_rib_bottom'):
    q=g.translate(V(*d)).intersect(L(n))
    if q.Volume()>1:
        b=q.BoundingBox();print(d,n,round(q.Volume()),[round(v,1) for v in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
al=[n for n in J if L(n).BoundingBox().ymin<90 and L(n).BoundingBox().zmin<230 and L(n).BoundingBox().xmax>400 and n not in k]
def run(sk,rep):
    free=set();seen=set()
    A=range(0,41,4);Y=range(0,-49,-4);Z=range(4,-21,-4)
    memo={}
    def ok(s):
        if s not in memo:
            a,y,z=s;t=g.rotate(V(0,10,168),V(1,10,168),-a*rep).translate(V(0,y,z));memo[s]=not hit(t,sk,th=3,names=al)
        return memo[s]
    st=(0,0,0);q=[st];seen={st}
    from heapq import heappush,heappop
    h=[(0,st)]
    while h:
        c,(a,y,z)=heappop(h)
        t=g.rotate(V(0,10,168),V(1,10,168),-a*rep).translate(V(0,y,z))
        if t.BoundingBox().ymax<2.0:return '빠짐',(a,y,z),len(memo)
        for da,dy,dz in itertools.product((-4,0,4),(-4,0,4),(-4,0,4)):
            n=(a+da,y+dy,z+dz)
            if n in seen or n[0] not in A or n[1] not in Y or n[2] not in Z:continue
            if ok(n):seen.add(n);heappush(h,(n[1]-n[0]*.5,n))
    return '안 빠짐',min(seen,key=lambda s:s[1]),len(memo)
t=g.rotate(V(0,10,168),V(1,10,168),-20).BoundingBox();print('기울임 방향',t.ymin)
sg=1 if t.ymin<-20 else -1
print('마개 단 채',run((),sg));print('마개 뺀 채',run(('filter_cap','filter_cap_seal'),sg))
