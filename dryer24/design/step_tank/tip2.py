"""물통 넘어짐 각 (빠른 판). 받침 = 바닥에 실제로 닿는 앞 바닥 테두리 + 뒤 발. 물 쏠림 포함 (정적)."""
import sys;sys.path.insert(0,'/root/work')
import tip,cadquery as cq,numpy as np
i=lambda n:cq.importers.importStep(tip.P+n).val()
RHO=dict(body=.905e-6,front=1.1e-6,lid=.95e-6,float_insert=1.05e-6,float_disc=.39e-6,grip_liner=1.05e-6)
def solids(body,water):
    W=tip.pts(water,4.);T=W[W[:,2]==W[:,2].max()];W=np.vstack([W]+[np.c_[T[:,:2],np.full(len(T),T[0,2]+4*k)] for k in(1,)]);S=[(body,RHO['body'])]+[(i(f'tank_{n}.step'),r) for n,r in RHO.items() if n!='body']
    m=sum(s.Volume()*r for s,r in S);c=sum(np.array(s.Center().toTuple())*s.Volume()*r for s,r in S)/m;return W,m,c
def ang(W,mb,cb,a,b,zf,slosh=True,V=None):
    a,b=np.array(a,float),np.array(b,float);u=(b-a)/np.hypot(*(b-a));n=np.array([u[1],-u[0]]);n=n if n[0]>0 else -n
    d=(W[:,:2]-a)@n;z=W[:,2];N=int((z<zf).sum()) if V is None else int(V*1e6/64);mw=N*64e-6;lo,hi=0,40
    for _ in range(12):
        th=(lo+hi)/2;t=np.radians(th);h=z*np.cos(t)-d*np.sin(t) if slosh else z
        k=np.argpartition(h,N-1)[:N];D=(d[k].mean()*mw+((cb[:2]-a)@n)*mb)/(mw+mb);Z=(z[k].mean()*mw+cb[2]*mb)/(mw+mb)-694
        if D*np.cos(t)+Z*np.sin(t)>0: hi=th
        else: lo=th
    return round(lo,1),round(mw,2)
if __name__=='__main__':
    b,w=i('tank_body.step'),i('tank_water.step');S=solids(b,w);P0=S[0]
    pk=lambda P,H:P[~((P[:,1]<40)&(P[:,2]<695+H+1.8))]
    for nm,W in(('6f',P0),('6h 홈 20',pk(P0,20))):
        for xr in(48,53,58,64,70):
            print(nm,'발 끝',xr,{zf:(ang(W,S[1],S[2],(115.9,49),(xr,555),zf,False),ang(W,S[1],S[2],(115.9,49),(xr,555),zf)) for zf in(835,831,826)},flush=True)
