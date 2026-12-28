"""최종 3D: By 차단(적층판 안 와전류가 진행 방향 자속을 막는 극한, kY=100)과 표면장 저장."""
import mag3d, sys, json, numpy as np
from mag3d import *
SetNumThreads(1); name=sys.argv[1]; I=float(sys.argv[2])*1e6; g=float(sys.argv[3]); fine=sys.argv[4]=='1'
with TaskManager():
    d=solve3d(I,g,hr=.13 if fine else .14,hc=.05 if fine else .07,he=.07 if fine else None,kY=100.,keep=True)
m,B,xf,s=d.pop('_'); d['kY']=100; print(name,d,flush=True); json.dump(d,open(f'r3d_{name}.json','w'),indent=1,default=float)
if fine:
    ys=np.arange(.01,8,.03); z=np.arange(.01,1.4,.03)
    def smp(p): 
        b=B(m(*p)); return b
    X0=xf+.004
    face=np.array([[smp((X0,yy,zz)) for zz in z] for yy in ys]); back=np.array([[smp((xf-.404,yy,zz)) for zz in z[z<.8]] for yy in ys])
    xs=np.arange(xf-.39,xf,.03); top=np.array([[smp((xx,yy,.804)) for xx in xs] for yy in ys])
    x2=np.linspace(-1.6,1.3,146); z2=np.linspace(.002,1.6,81); sec=np.array([[smp((xx,.01,zz)) for zz in z2] for xx in x2])
    y3=np.linspace(.01,6,121); pl=np.array([[smp((xx,yy,.36)) for yy in y3] for xx in x2])
    np.savez(f'/home/user/w/ver/{name}.npz',ys=ys,z=z,xs=xs,face=face,back=back,top=top,x2=x2,z2=z2,sec=sec,y3=y3,pl=pl,xf=xf)
print('done',flush=True)
