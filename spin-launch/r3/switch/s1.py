from fem2d import *
from multiprocessing import Pool
ngsglobals.msg_level=0
# 한 차로만 있을 때(긴 뒤판 + z=0 중심 돌출면) 복원력, 그리고 유한 높이 레일의 모서리 복원력
P={}
for w in(.3,.5,.9,1.45): P[f'ridge_w{w}']=rail_poly(-2.2,2.2,.1,[(-w/2,w/2)])
P['tri']=rail_poly(-2.2,2.2,.1,[(-.15,.15),(.5,.8),(-.8,-.5)])
P['bar_h1.4']=rail_poly(-.7,.7,0,None); P['bar_h1.6']=rail_poly(-.8,.8,0,None); P['bar_h2']=rail_poly(-1,1,0,None)
P['ridge_w1.45_d.05']=rail_poly(-2.2,2.2,.05,[(-.725,.725)]); P['ridge_w1.45_d.2']=rail_poly(-2.2,2.2,.2,[(-.725,.725)])
def j(a): k,z=a; SetNumThreads(1); return k,z,solve(P[k],1.87e6,z)
if __name__=='__main__':
    Z=(0,.05,.1,.2,.3,.45,.6,.75,1.0)
    with Pool(2) as p: r=p.map(j,[(k,z) for k in P for z in Z],chunksize=3)
    for k in P: print(k,'Fx',[round(d['Fx'],2) for q,z,d in r if q==k],'Fz',[round(d['Fz'],2) for q,z,d in r if q==k])
