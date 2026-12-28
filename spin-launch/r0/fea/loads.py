"""도체별 자기력(2D 직선 근사). 썰매/트랙 모두 1.7 MA-turn 기준, dx 만큼 썰매가 바깥으로 처진 상태."""
import numpy as np
mu=4e-7*np.pi
def cond(x,z,I,w=.09,n=12):
    a=((np.arange(n)+.5)/n-.5)*w; X,Z=np.meshgrid(x+a,z+a); return np.c_[X.ravel(),Z.ravel(),np.full(n*n,I/n/n)]
def f(a,b):
    d=a[:,None,:2]-b[None,:,:2]; r=(d**2).sum(-1); return (-mu/2/np.pi*(a[:,None,2]*b[None,:,2]/r)[...,None]*d).sum((0,1))
def run(Is=1.7e6,It=1.7e6,dx=.17):
    S={(p,q):cond(p*.38,q*.62,p*Is) for p in(1,-1) for q in(1,-1)}
    T={(p,q):cond(p*.38-dx,q*.86,p*It) for p in(1,-1) for q in(1,-1)}
    out={}
    for nm,A in(('sled',S),('track',T)):
        for k,a in A.items():
            out[(nm,)+k]=sum(f(a,b) for n2,B in(('sled',S),('track',T)) for k2,b in B.items() if not(n2==nm and k2==k))
    return out
if __name__=='__main__':
    for It in(1.7e6,1.3e6):
        o=run(It=It); print(It); [print(k,np.round(v/1e6,3)) for k,v in o.items()]
        print('sled Fx',sum(v[0] for k,v in o.items() if k[0]=='sled')/1e6)
