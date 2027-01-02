"""물통 넘어짐 각: 받침 = 앞 바닥 + 뒤 발의 볼록 껍질, 물은 기울면 쏠림 (정적). 물 칸은 tank_water 를 z 839 까지 늘림"""
import cadquery as cq,numpy as np,trimesh,sys
from scipy.spatial import ConvexHull
P='/mnt/project-files/dryer24/design/step_tank/'
def pts(s,h=3.):
    f='/tmp/tp.stl';cq.exporters.export(cq.Workplane(s),f,tolerance=.1);m=trimesh.load(f,force='mesh');lo,hi=m.bounds
    from matplotlib.path import Path
    X,Y=np.meshgrid(np.arange(lo[0]+h/2,hi[0],h),np.arange(lo[1]+h/2,hi[1],h));q=np.c_[X.ravel(),Y.ravel()];o=[]
    for z in np.arange(lo[2]+h/2,hi[2],h):
        k=np.zeros(len(q),bool)
        for l in m.section(plane_origin=(0,0,z),plane_normal=(0,0,1)).discrete: k^=Path(l[:,:2]).contains_points(q)
        o.append(np.c_[q[k],np.full(k.sum(),z)])
    return np.vstack(o)
def tip(body,water,feet,mb_extra=0.25):
    W=pts(water);top=W[W[:,2]>830];T=top[top[:,2]==top[:,2].max()];W=np.vstack([W]+[np.c_[T[:,:2],np.full(len(T),T[0,2]+3*k)] for k in(1,2)])      # z 839 까지
    mb=body.Volume()*.905e-6;cb=np.array(body.Center().toTuple());hull=ConvexHull(feet);R=[]
    for zf in(835.1,833,828,820,800):
        n=int((W[:,2]<zf).sum());mw=n*27e-6/1.0
        best=(99,)
        for s in hull.simplices:
            a,b=feet[s[0]],feet[s[1]];u=(b-a)/np.hypot(*(b-a));nrm=np.array([u[1],-u[0]])
            if nrm@(feet.mean(0)-a)>0: nrm=-nrm      # 바깥
            for mode in('고정','쏠림'):
                for th in np.arange(0,40,.1):
                    t=np.radians(th);hgt=W[:,2]*np.cos(t)-(W[:,:2]-a)@nrm*np.sin(t)
                    w=W[np.argpartition(hgt,n-1)[:n]] if mode=='쏠림' else W[W[:,2]<zf]
                    c=(w.mean(0)*mw+cb*mb)/(mw+mb)
                    if (c[:2]-a)@nrm*np.cos(t)+(c[2]-695)*np.sin(t)>0: break
                R.append((zf,mode,round(th,1),[round(float(v)) for v in(*a,*b)],round(float(-(c[:2]-a)@nrm),1),round(mw+mb,2)))
    for zf in sorted({r[0] for r in R},reverse=True):
        for mode in('고정','쏠림'): print(zf,mode,min((r for r in R if r[0]==zf and r[1]==mode),key=lambda r:r[2])[2:])
if __name__=='__main__':
    i=lambda n:cq.importers.importStep(P+n).val();F=np.array([(21.3,0),(115.9,0),(115.9,49),(21.3,49),(24,541),(48,541),(48,555),(24,555)],float)
    tip(i('tank_body.step'),i('tank_water.step'),F)
