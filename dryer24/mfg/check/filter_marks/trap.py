# 어느 쪽으로도 못 나가는 빈 점 (앞 -y, 뒤 +y, 위 +z). 선 교차로 빠르게
import cadquery as cq,numpy as np,sys
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector as I
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
def solid(s,X,Y,Z):
    k=I();k.Load(s.wrapped,1e-4);a=np.zeros((len(X),len(Y),len(Z)),bool)
    for i,x in enumerate(X):
        for l,z in enumerate(Z):
            k.Perform(gp_Lin(gp_Pnt(x,-20,z),gp_Dir(0,1,0)),0,300)
            c=sorted({round(k.WParameter(n)-20,3) for n in range(1,k.NbPnt()+1)})
            for u,v in zip(c[::2],c[1::2]): a[i,(Y>u)&(Y<v),l]=True
    return a
def trap(s,name):
    X=np.arange(164.53,436,2.03);Y=np.arange(-1.03,142,.5);Z=np.arange(45.57,245,2.01);a=solid(s,X,Y,Z)
    f=np.logical_or.accumulate(a,1);bk=np.logical_or.accumulate(a[:,::-1],1)[:,::-1];up=np.logical_or.accumulate(a[:,:,::-1],2)[:,:,::-1]
    t=~a&f&bk&up;q=np.argwhere(t);r=lambda A,n:(round(float(A[q[:,n]].min()),1),round(float(A[q[:,n]].max()),1))
    print(name,'갇힌 cm3',round(len(q)*2.03*.5*2.01/1000,1),(r(X,0),r(Y,1),r(Z,2)) if len(q) else '',flush=True)
L=lambda f:cq.importers.importStep(f).val();d='/mnt/project-files/dryer24/design/step_d2_hp10/';p='/mnt/project-files/dryer24/hp10/out/parts/'
f={'o':'/tmp/orig.step','m':d+'plinth_filter_cassette_mark2.step','s':'plinth_filter_cassette_mfg.step'}[sys.argv[1]];trap(L(f),sys.argv[1])
