import dyn,numpy as np,itertools,sys
from concurrent.futures import ProcessPoolExecutor
from dyn import *
def one(a):
    Fd,ks,addf,addt,ramp,mu,y,n,ld,ysp,yd1,yd2,gap=a
    for q in (dyn.SPT,dyn.SPB): q[:,1]=ysp/1000
    for q in (dyn.DT,dyn.DB): q[:,1]=np.array([yd1,yd2,yd1,yd2])/1000
    # 추 더하기: 앞 (y .065 링, 중심 축) addf, 윗 addt (y .19, z .74)
    m0,c0,I0=dyn.mt,dyn.ct,dyn.It
    P=[(m0,c0,I0),(addf,np.array([.3,.065,.44]),np.diag([.025,.05,.025])*addf),(addt,np.array([.31,.19,.74]),np.diag([.004]*3)*addt)]
    m=sum(p[0] for p in P);c=sum(p[0]*p[1] for p in P)/m;I=np.zeros((3,3))
    for p in P: d=p[1]-c; I=I+p[2]+p[0]*(d@d*np.eye(3)-np.outer(d,d))
    dyn.mt,dyn.ct,dyn.It=m,c,I
    try:
        import builtins
        o,G,R=dyn.case(mu,y,n,ld,Fd=Fd,ks=ks,ramp=ramp,gap=gap)
    finally: dyn.mt,dyn.ct,dyn.It=m0,c0,I0
    N=len(o); D=o[:,13:].reshape(N,-1,3)*1000; i=o[:,0]>1; D=D[i]
    F=o[-3000:,7:10]; 
    return a,round(G[0],1),np.round([np.abs(D[:,:4,0]).max(),np.abs(D[:,4,0]).max(),np.abs(D[:,5,1]).max(),np.abs(D[:,6,1]).max(),D[:,:,2].min(),D[:,:,2].max(),np.abs(F[:,2]-F[:,2].mean()).max()],1)
if __name__=='__main__':
    yf=.116; A=[]
    for c in [(90,8000,0,0,30,260,150,400,.003),(90,8000,4,4,30,235,130,400,.003),(120,8000,4,4,30,235,130,400,.003),(120,8000,4,4,30,225,130,400,.003),(120,8000,4,4,30,245,130,400,.003),(120,6000,4,4,30,235,130,400,.003),(120,8000,3,7,30,235,130,400,.003),(150,8000,4,4,30,235,130,400,.003),(120,8000,4,4,45,235,130,400,.003),(120,8000,4,4,30,235,130,400,.0)]:
        A+=[c[:5]+(.35,yf,1400,2)+c[5:],c[:5]+(.7,yf,600,2)+c[5:]]
    with ProcessPoolExecutor(4) as e:
        for r in e.map(one,A): print(r,flush=True)
