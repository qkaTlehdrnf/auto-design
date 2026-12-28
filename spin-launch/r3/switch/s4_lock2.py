from fem2d import *
from multiprocessing import Pool
def rects(w,S,d,th): return rail_poly(-1.0,S+1.0,d,[(-w/2,w/2),(S-w/2,S+w/2)],th)
def j(a):
    w,S,d,th,u=a; SetNumThreads(1); return dict(w=w,S=S,d=d,th=th,u=u,**solve(rects(w,S,d,th),1.87e6,S/2-u))
if __name__=='__main__':
    U=(.02,.05,.1,.2,.4,.6,.8); L=[(w,S,d,.7) for w,S,d in((.9,2.1,.06),(1.0,2.2,.06),(1.2,2.3,.06),(1.2,2.5,.06),(1.2,2.5,.04),(1.2,2.7,.06),(1.45,2.6,.06),(1.45,2.8,.06))]
    with Pool(2) as p: r=p.map(j,[(*l,u) for l in L for u in U+(l[1]/2,)],chunksize=4)
    json.dump(r,open('lock2.json','w'))
    for l in L:
        s=[x for x in r if (x['w'],x['S'],x['d'],x['th'])==l]
        print(l,'Fx',[round(-x['Fx'],2) for x in s],'Fz',[round(x['Fz'],3) for x in s])
