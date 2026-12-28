"""방열판 몬테카를로 광선추적: 요소별로 전지판 뒷면/몸통/지구/우주를 보는 비율과 직사광 노출 비율"""
import sys,time,numpy as np
sys.path.insert(0,'../calc'); import params as P
from numba import njit,prange
def rects():
    R=[]
    for s in (1,-1):
        for t in (1,-1):
            y=sorted((t*P.WG_Y0,t*(P.WG_Y0+P.WG_W))); z=sorted((s*P.WG_Z0,s*(P.WG_Z0+P.WG_L)))
            R.append((*y,*z))
    return np.array(R)
R=rects(); B=np.array([P.BUS_X0,P.BUS_X1,-P.BUS/2,P.BUS/2,-P.BUS/2,P.BUS/2])
@njit(inline='always')
def hit(o,d,R,B):
    # 1 전지판, 2 몸통, 0 없음
    if d[0]>1e-9:
        t=-o[0]/d[0]
        if t>1e-6:
            y=o[1]+t*d[1]; z=o[2]+t*d[2]
            for r in R:
                if r[0]<y<r[1] and r[2]<z<r[3]: return 1   # 몸통이 가리는 경우는 드물어 아래에서 우선 처리
    return 0
@njit(inline='always')
def hbox(o,d,B):
    a=1e-6;b=1e9
    for k in range(3):
        if abs(d[k])<1e-12:
            if o[k]<B[2*k] or o[k]>B[2*k+1]: return False
            continue
        t0=(B[2*k]-o[k])/d[k]; t1=(B[2*k+1]-o[k])/d[k]
        if t0>t1: t0,t1=t1,t0
        a=max(a,t0); b=min(b,t1)
    return a<b
@njit(parallel=True)
def vf(xs,ys,N,ce,R,B):
    F=np.zeros((2,len(xs),len(ys),4))  # face0:+Z(지구쪽), face1:-Z ; array,bus,earth,space
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for f in range(2):
                s=1. if f==0 else -1.
                for k in range(N):
                    u=(k+.5)/N; ph=2*np.pi*((k*0.6180339887498949+0.31*i+0.17*j)%1.)
                    r=np.sqrt(u); d=np.array([r*np.cos(ph),r*np.sin(ph),s*np.sqrt(1-u)])
                    o=np.array([xs[i],ys[j],s*0.02])
                    if hbox(o,d,B): c=1
                    elif hit(o,d,R,B): c=0
                    elif d[2]>ce: c=2
                    else: c=3
                    F[f,i,j,c]+=1./N
    return F
@njit(parallel=True)
def sunfrac(xs,ys,th,ph,R,B):
    S=np.zeros((len(th),len(ph),len(xs),len(ys)))
    for a in prange(len(th)):
        for b in range(len(ph)):
            d=np.array([np.cos(th[a]),np.sin(th[a])*np.cos(ph[b]),np.sin(th[a])*np.sin(ph[b])])
            for i in range(len(xs)):
                for j in range(len(ys)):
                    o=np.array([xs[i],ys[j],0.02*np.sign(d[2])])
                    if not hbox(o,d,B) and not hit(o,d,R,B): S[a,b,i,j]=1.
    return S
dx=.25; xs=np.arange(P.RD_X0+dx/2,P.RD_X1,dx); ys=np.arange(P.RD_Y0+dx/2,P.RD_Y0+P.RD_L,dx)
ce=np.cos(np.arcsin(P.RE/(P.RE+P.ALT)))
if __name__=='__main__':
    t=time.time(); N=20000
    F=vf(xs,ys,N,ce,R,B); F2=vf(xs,ys,N//4,ce,R,B)
    th=np.radians(np.arange(0,36,2.5)); ph=np.radians(np.arange(0,360,10.))
    S=sunfrac(xs,ys,th,ph,R,B)
    np.savez_compressed('radmap.npz',F=F,S=S,xs=xs,ys=ys,th=th,ph=ph)
    m=F.mean((1,2)); print('요소',len(xs)*len(ys),'광선',F.shape[1]*F.shape[2]*2*N,'t',round(time.time()-t,1))
    print('지구면 [전지,몸통,지구,우주]',m[0].round(4),' 천정면',m[1].round(4)); print('수렴차',abs(m-F2.mean((1,2))).max())
    print('x별 전지판 시계수',F[1,:,:,0].mean(1).round(3))
    # 두 얼굴 합산 평균 직사광 (W/m2, 한 면적 기준, 위상 평균)
    for k in (0,6,12): print(np.degrees(th[k]),'도: 위상평균 노출',S[k].mean((1,2)).mean().round(3))
