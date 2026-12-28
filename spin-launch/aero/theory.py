"""비교용 이론: Taylor-Maccoll 원뿔, 난류 평판 마찰(van Driest II), 바닥 압력 상관식"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
G=1.4
def cone(M,thc):
    def run(b,n=400):
        """충격파 각 b에서 안쪽으로 RK4 적분, v_theta=0이 되는 각을 원뿔각으로 돌려줌"""
        t=np.arctan(2/np.tan(b)*(M*M*np.sin(b)**2-1)/(M*M*(G+np.cos(2*b))+2)); Mn=M*np.sin(b)
        M2=np.sqrt((1+.2*Mn**2)/(G*Mn**2-.2))/np.sin(b-t); V=(2/(.4*M2*M2)+1)**-.5
        y=np.array([V*np.cos(b-t),-V*np.sin(b-t)]); h=-(b-.01)/n; th=b
        def f(th,y):
            a,c=y; k=.2*(1-a*a-c*c); return np.array([c,(c*c*a-k*(2*a+c/np.tan(th)))/(k-c*c)])
        while th>.01:
            k1=f(th,y);k2=f(th+h/2,y+h/2*k1);k3=f(th+h/2,y+h/2*k2);k4=f(th+h,y+h*k3); z=y+h/6*(k1+2*k2+2*k3+k4)
            if z[1]>=0: w=-y[1]/(z[1]-y[1]); return th+w*h,y[0]+w*(z[0]-y[0]),Mn
            y=z; th+=h
        return 0.,y[0],Mn
    lo,hi=np.arcsin(1/M)*1.001,thc*1.6+.12
    for _ in range(50):
        b=(lo+hi)/2
        if run(b)[0]<thc: lo=b
        else: hi=b
    _,V,Mn=run(b)
    Mc=np.sqrt(2/.4/(1/V**2-1)); p21=1+2.8/2.4*(Mn**2-1); p02=((2.4*Mn**2)/(.4*Mn**2+2))**3.5*(2.4/(2.8*Mn**2-.4))**2.5
    p0=(1+.2*M*M)**3.5; pc=p02*p0*(1+.2*Mc**2)**-3.5; return np.degrees(b),Mc,2/(1.4*M*M)*(pc-1)
def cf_vd2(M,Rex,Tw_Te,r=.89):
    m=.2*M*M*r; F=Tw_Te; Tr=1+m; A=np.sqrt(m/F); B=(1+m-F)/F
    al=(2*A*A-B)/np.sqrt(4*A*A+B*B); be=B/np.sqrt(4*A*A+B*B); Fc=m/(np.arcsin(al)+np.arcsin(be))**2
    mu=(F)**.76; Ft=1/mu; Rx=Rex*Ft/Fc
    cfi=brentq(lambda c:.242/np.sqrt(c)-np.log10(Rx*c),1e-5,.02); return cfi/Fc   # 평균 마찰계수 Karman-Schoenherr
if __name__=='__main__':
    print(cone(6.213,np.radians(10)))
    print(cf_vd2(6.2,1.37e9,600/284.))
