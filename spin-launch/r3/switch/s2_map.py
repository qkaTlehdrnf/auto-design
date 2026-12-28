"""고정 구간 힘 지도 F(z,g). A 돌출면 [-.725,.725] 고정, B 돌출면 [.725+g, 2.175+g]. g=0이면 이송 구간의 넓은 매끈한 면."""
from fem2d import *
from multiprocessing import Pool
G=(0.,.05,.1,.2,.35,.55,.8,1.1); U=(0,.03,.06,.1,.15,.2,.3,.4,.5,.6,.725,.85,1.0)
def rects(g,d,zt=1.2):
    r=[(-.725,.725),(.725+g,2.175+g)] if g>0 else [(-.725,2.175)]
    return rail_poly(-.725-.3,2.175+g+.3,d,r)
def j(a):
    d,g,u=a; SetNumThreads(1); mid=.725+g/2
    if u>mid+.12: return None
    r=solve(rects(g,d),1.87e6,mid-u,h=.03); return dict(d=d,g=g,u=u,z=mid-u,**r)
def res(z): SetNumThreads(1); return dict(z=z,**solve(rail_poly(-.725,.725,0,None),1.87e6,z))
if __name__=='__main__':
    with Pool(2) as p:
        r=[x for x in p.map(j,[(d,g,u) for d in(.1,.2) for g in G for u in U],chunksize=4) if x]
        q=p.map(res,(1.2,1.45,1.6,1.8,2.0,2.3,2.7))
        gg=p.starmap(solve,[(rail_poly(-.725,2.175,.2,None),1.87e6,.3,dx) for dx in(-.02,-.01,0,.01,.02)])
    json.dump(dict(map=r,residual=q,gap=gg),open('map.json','w'))
    for d in(.1,.2):
        for g in G:
            s=[x for x in r if x['d']==d and x['g']==g]; print(d,g,'Fx',[round(x['Fx'],2) for x in s]); print('      Fz',[round(x['Fz'],2) for x in s])
    print('residual',[(x['z'],round(x['Fx'],3),round(x['Fz'],3)) for x in q]); print([round(x['Fx'],3) for x in gg])
