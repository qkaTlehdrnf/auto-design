"""고정 구간 윤곽 탐색: 폭 w 돌출면 두 개를 S 간격으로. 가운데가 불안정(두 차로로 갈라짐)하고 Fx 손실이 작은 것을 찾는다."""
from fem2d import *
from multiprocessing import Pool
def rects(w,S,d): return rail_poly(-1.0,S+1.0,d,[(-w/2,w/2),(S-w/2,S+w/2)])
def j(a):
    w,S,d,u=a; SetNumThreads(1); return dict(w=w,S=S,d=d,u=u,**solve(rects(w,S,d),1.87e6,S/2-u))
if __name__=='__main__':
    import sys
    U=(.04,.1,.2,.3,.45,.6); L=[(w,S,.06) for w in(.6,.9,1.2,1.45) for S in(1.3,1.55,1.8,2.1,2.5) if S-w>=.15]
    with Pool(2) as p: r=p.map(j,[(*l,u) for l in L for u in U+(l[1]/2-.1,l[1]/2)],chunksize=4)
    json.dump(r,open('lock.json','w'))
    for l in L:
        s=[x for x in r if (x['w'],x['S'],x['d'])==l]; f0=s[-1]['Fx']
        print(l,'Fx/F0',[round(x['Fx']/f0,3) for x in s],'Fz',[round(x['Fz'],2) for x in s],'F0',round(f0,2))
