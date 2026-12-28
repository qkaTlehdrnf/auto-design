from fem2d import *
import time
SetNumThreads(2)
with TaskManager():
    for h,o in((.03,2),(.02,3)):
        t=time.time();print(solve(rail_poly(-1,1,0,None),1.87e6,h=h,ho=o),time.time()-t)
    print(solve2d(1.87e6,.05,zh=1.0))
    print(solve(rail_poly(-1,1.72,0,None),1.87e6,.36)); print(solve(rail_poly(-1,1.72,0,None),1.87e6,0.))
    w=.48; r=[(c-w/2,c+w/2) for c in(-.36,.36,1.08)]
    for d in(.03,.1):
        for z in(0,.1,.2,.36): print(d,z,solve(rail_poly(-1,1.72,d,r),1.87e6,z))
