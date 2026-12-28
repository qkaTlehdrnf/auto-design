"""트랙 케이블과 썰매 코일 사이 힘(2D 직선 도체 근사). x=반지름 바깥쪽, z=위. 도체를 격자로 나눠 비오-사바르 합."""
import numpy as np, json
mu=4e-7*np.pi
def cond(x,z,w,h,I,n=14):
    a=(np.arange(n)+.5)/n-.5; X,Z=np.meshgrid(x+w*a,z+h*a); return np.c_[X.ravel(),Z.ravel(),np.full(n*n,I/n/n)]
def force(dx,dz,Is,It,a,zt,h,w):
    """dx=썰매가 바깥으로 밀린 거리, h=도체 중심 간 수직 거리"""
    S=[];T=[]
    for s in (1,-1):
        for sg in (1,-1):
            T.append(cond(sg*a,s*(zt+h),w,w,sg*It)); S.append(cond(sg*a+dx,s*zt+dz,w,w,sg*Is))
    T=np.vstack(T);S=np.vstack(S)
    d=S[:,None,:2]-T[None,:,:2]; r2=(d**2).sum(-1); k=-mu/2/np.pi*S[:,None,2]*T[None,:,2]/r2
    F=(k[...,None]*d).sum((0,1))          # 같은 방향 전류는 서로 끌어당김
    # 도체 최대 자기장 (자기 자신 포함)
    A=np.vstack([S,T]); dd=S[:,None,:2]-A[None,:,:2]; q=(dd**2).sum(-1)+(w/14*.4)**2
    B=mu/2/np.pi*A[None,:,2]/q; Bx=-(B*dd[...,1]).sum(1);Bz=(B*dd[...,0]).sum(1)
    return F[0],F[1],np.hypot(Bx,Bz).max()
if __name__=='__main__':
    w=.09; h=.24; a=.38; zt=.62
    Is=1.7e6
    for a in (.3,.38,.45):
        print('a',a,[ (dx,round(force(dx,0,Is,1.7e6,a,zt,h,w)[0]/1e6,2)) for dx in (.05,.1,.15,.2,.25,.3)],'Bpk',round(force(.15,0,Is,1.7e6,a,zt,h,w)[2],1))
