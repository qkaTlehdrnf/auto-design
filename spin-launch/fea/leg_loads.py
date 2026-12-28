"""코일 다리별 힘 (accel/s2b_iron.py 2D 비선형 정자장). N/m. 결과는 leg_loads.json"""
import sys,json,os,numpy as np
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','accel'); sys.path.insert(0,A)
import s2b_iron as s
from concurrent.futures import ProcessPoolExecutor
def legs(I,gap=.05,h=.02):
    c,_=s.layout(gap,two=True); xf=s.layout(gap,two=True)[1]
    r=s.solve(c,(xf-.4,xf,.8),I,h=h,keep=True); P,E,Rg,A=r['P'],r['E'],r['Rg'],r['A']
    x,y=P[E].transpose(2,0,1); b=np.c_[y[:,1]-y[:,2],y[:,2]-y[:,0],y[:,0]-y[:,1]]; d=np.c_[x[:,2]-x[:,1],x[:,0]-x[:,2],x[:,1]-x[:,0]]; ar=.5*(b[:,0]*d[:,1]-b[:,1]*d[:,0]); sg=np.sign(ar)
    b=b*sg[:,None]/2; d=d*sg[:,None]/2; out=[]
    for i,k in enumerate(c):
        m=Rg==i+1; J=k[4]*I/(k[2]*k[3]); out.append([k[0],k[1],float((J*(b[m]*A[E[m]]).sum(1)).sum()),float((J*(d[m]*A[E[m]]).sum(1)).sum())])
    m=Rg==0; cen=P[E].mean(1); Bx=(d*A[E]).sum(1)*sg/abs(ar)*sg; Bz=-(b*A[E]).sum(1)/abs(ar)
    # 레일이 받는 자기력은 코일 합의 반대. 레일 앞면 압력 분포(Bn^2/2mu0)
    f=m&(cen[:,0]>xf-.02); H=np.histogram(cen[f,1],bins=np.linspace(-.8,.8,17),weights=(Bx**2/(2*4e-7*np.pi))[f]*abs(ar)[f]); Q=np.histogram(cen[f,1],bins=H[1],weights=abs(ar)[f])
    return dict(I=I,gap=gap,legs=out,Fsum=sum(q[2] for q in out),rail_z=((H[1][1:]+H[1][:-1])/2).tolist(),rail_p_MPa=(H[0]/Q[0]/1e6).tolist())
def f(a): return legs(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(f,[(1.5e6,),(1.67e6,),(1.75e6,),(1.85e6,)]))
    json.dump(R,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'leg_loads.json'),'w'),indent=1)
    for r in R: print(r['I'],round(r['Fsum']/1e6,3),[(q[1],round(q[2]/1e6,3),round(q[3]/1e6,3)) for q in r['legs']],np.round(r['rail_p_MPa'],1))
