# 플로트 자석 (위아래 자화) 이 위쪽 강판에 끌리는 힘: 거울상 (투자율 무한대, 얇은 판의 포화는 뺌 = 위쪽 한계) 면 자극 적분
import numpy as np
mu0=4e-7*np.pi
def pts(a,b,n=12):
    x=(np.arange(n)+.5)/n-.5; X,Y=np.meshgrid(x*a,x*b); return X.ravel(),Y.ravel(),a*b/n/n
def force(Br,a,b,h,zc,zp):
    X,Y,dA=pts(a,b); s=Br/mu0*dA; F=0
    for z1,q1 in ((zc+h/2,1),(zc-h/2,-1)):
        for z2,q2 in ((2*zp-zc-h/2,-1),(2*zp-zc+h/2,1)):    # 거울상: 위아래와 부호가 뒤집힘
            dx=X[:,None]-X[None]; dy=Y[:,None]-Y[None]; dz=z1-z2; r3=(dx**2+dy**2+dz**2)**1.5
            F+=mu0/4/np.pi*(q1*s)*(q2*s)*np.sum(dz/r3)
    return F*1e3
def Bx(Br,a,b,h,x,dz):   # 자석 앞면에서 x, 자석 가운데보다 dz 위
    X,Y,dA=pts(a,b,16); B=0
    for zf,q in ((h/2,1),(-h/2,-1)):
        rx=x+a/2-X; ry=-Y; rz=dz-zf; B+=q*Br*dA/4/np.pi*np.sum(rx/(rx**2+ry**2+rz**2)**1.5)
    return B*1e3
m=1e-3
for h in (6,5):
    print('자석 10x8x%d'%h,[(z,round(force(1.2,10*m,8*m,h*m,z*m,849.2*m),1)) for z in (815,820,822,824.8,826)],'mN')
    print('  빈 통 쪽 최고 자기장 (틈 8.8, 9.5, 10.3)',[round(max(abs(Bx(1.2,10*m,8*m,h*m,x*m,d*m)) for d in np.arange(-12,0,.25)),2) for x in (8.8,9.5,10.3)],'기울기 mT/mm',[round(abs(Bx(1.2,10*m,8*m,h*m,x*m,.25*m)-Bx(1.2,10*m,8*m,h*m,x*m,-.25*m))/.5,2) for x in (8.8,9.5,10.3)])
