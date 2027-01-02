"""먼지 분리 성능: 평균 유동(RANS) 위에서 입자 추적 (1차 사이클론 + 작은 사이클론 12개). python3 track.py 케이스 출력.json
입자 밀도 2650 (시험 먼지), Schiller-Naumann 저항, 난류 흩어짐(불연속 무작위 걷기), 벽 반발 수직 0.5·접선 0.95. 컵 아래쪽(z<-45) 이나 먼지 관(z<15) 의 벽·바닥에 닿으면 잡힘, 나가는 관 판 위(z>97) 면 빠져나감."""
import sys,json,numpy as np,pyvista as pv,numba as nb
d,out=sys.argv[1:3]; h=.5e-3; r=pv.POpenFOAMReader(d+'/c.foam') if hasattr(pv,'POpenFOAMReader') else pv.OpenFOAMReader(d+'/c.foam'); r.case_type='decomposed'; r.enable_all_patch_arrays(); r.reader.Update(); r.set_active_time_value(r.time_values[-1]); r.cell_to_point_creation=True; v=r.read()['internalMesh']
o=np.array([-.054,-.054,-.0905]); n=(310,217,392)
import os
if os.path.exists(d+'/grid.npz') and 'new' not in sys.argv: z=np.load(d+'/grid.npz'); U,K,W,ok=z['U'],z['K'],z['W'],z['ok']
else:
    g=pv.ImageData(dimensions=n,spacing=(h,)*3,origin=o).sample(v); S=lambda a:np.asarray(a).reshape(n[::-1]+(-1,)).transpose(2,1,0,3).astype(np.float32)
    U=S(g['U']); K=S(g['k'])[...,0]; W=S(g['omega'])[...,0]; ok=S(g['vtkValidPointMask'])[...,0]>0; np.savez(d+'/grid.npz',U=U,K=K,W=W,ok=ok)
from scipy.ndimage import gaussian_filter
phi=gaussian_filter(ok.astype(np.float32),1.6)   # 벽 법선용 (계단 모양 벽에서 축마다 튀기면 굵은 입자가 가짜로 흩어짐 -> 첫 판 무효)
@nb.njit(parallel=True)
def track(U,K,W,ok,phi,o,h,dp,x0,tmax,seed):
    N=len(x0); st=np.zeros(N,np.int8); tt=np.zeros(N); rp=2650.; mu=1.81e-5; rho=1.18
    for p in nb.prange(N):
        np.random.seed(seed+p); x=x0[p].copy(); vp=np.zeros(3); first=True; t=0.; te=0.; uf=np.zeros(3); tau=rp*dp*dp/18/mu
        while t<tmax:
            i=int((x[0]-o[0])/h+.5); j=int((x[1]-o[1])/h+.5); k=int((x[2]-o[2])/h+.5)
            if i<0 or j<0 or k<0 or i>=ok.shape[0] or j>=ok.shape[1] or k>=ok.shape[2]: st[p]=3; break
            rr0=(x[0]**2+x[1]**2)**.5; u=U[i,j,k]; ke=max(K[i,j,k],1e-6); om=max(W[i,j,k],1.)
            if first: 
                for a in range(3): vp[a]=u[a]
                first=False
            if te<=0:
                te=.3/(.09*om)*2; s=(2*ke/3)**.5
                for a in range(3): uf[a]=s*np.random.normal()
            sp=max((vp[0]**2+vp[1]**2+vp[2]**2)**.5,(u[0]**2+u[1]**2+u[2]**2)**.5,.05); dt=min(.4*h/sp,te+1e-9,2e-4)
            rel=((u[0]+uf[0]-vp[0])**2+(u[1]+uf[1]-vp[1])**2+(u[2]+uf[2]-vp[2])**2)**.5; Re=rho*rel*dp/mu; f=1+.15*Re**.687; e=np.exp(-dt*f/tau); y=x.copy()
            for a in range(3): ut=u[a]+uf[a]-(9.81*tau/f if a==2 else 0.); vp[a]=ut+(vp[a]-ut)*e; y[a]=x[a]+vp[a]*dt
            i2=int((y[0]-o[0])/h+.5); j2=int((y[1]-o[1])/h+.5); k2=int((y[2]-o[2])/h+.5)
            inside=0<=i2<ok.shape[0] and 0<=j2<ok.shape[1] and 0<=k2<ok.shape[2] and ok[i2,j2,k2]
            if not inside:
                g=np.zeros(3)
                if 1<i<ok.shape[0]-2 and 1<j<ok.shape[1]-2 and 1<k<ok.shape[2]-2:
                    g[0]=phi[i+1,j,k]-phi[i-1,j,k]; g[1]=phi[i,j+1,k]-phi[i,j-1,k]; g[2]=phi[i,j,k+1]-phi[i,j,k-1]
                G=(g[0]**2+g[1]**2+g[2]**2)**.5
                if x[2]<-.045 and rr0>.017: st[p]=1; break        # 컵 아래쪽 벽·바닥에 닿음
                if x[2]<.015 and rr0<.0165: st[p]=4; break        # 가운데 먼지 관 벽에 닿음
                if G>1e-6:
                    vn=(vp[0]*g[0]+vp[1]*g[1]+vp[2]*g[2])/G
                    if vn<0:
                        for a in range(3): vp[a]=.95*(vp[a]-vn*g[a]/G)-.5*vn*g[a]/G
                    else:
                        for a in range(3): x[a]+=.3*h*g[a]/G
                    for a in range(3): vp[a]+=.02*g[a]/G
                else:
                    for a in range(3): vp[a]*=-.5
                te=0.
            else: x=y
            t+=dt; te-=dt; rr=(x[0]**2+x[1]**2)**.5
            if x[2]>.097: st[p]=2; break
        tt[p]=t
    return st,tt
rng=np.random.default_rng(1); res=[]
for dp in (1.,2.,3.,5.,10.,30.,100.):
    N=600; a=rng.uniform(0,2*np.pi,N); q=.0135*np.sqrt(rng.uniform(0,1,N)); x0=np.c_[np.full(N,.094),q*np.cos(a),.025+q*np.sin(a)]
    st,tt=track(U,K,W,ok,phi,o,h,dp*1e-6,x0,1.5,7); f=[float((st==s).mean()) for s in range(5)]; dec=f[1]+f[2]+f[4]
    res.append(dict(지름um=dp,컵=round(f[1],3),먼지관=round(f[4],3),빠져나감=round(f[2],3),아직도는중=round(f[0]+f[3],3),분리율_판정난것중=round((f[1]+f[4])/max(dec,1e-9),4))); print(res[-1],flush=True)
json.dump(res,open(out,'w'),ensure_ascii=False,indent=1)
