# 물통 자석을 홀 센서 두 개로 읽어 "뺌 / 안 참 / 가득" 을 가르기. 자석 10x8x5 위아래 자화, 면 자극 적분. 계산, 측정 없음. mT
import numpy as np
m=1e-3; g=(np.arange(16)+.5)/16-.5
def Bx(Br,x,dz,a=10*m,b=8*m,h=5*m):    # 센서: 자석 앞면에서 x, 자석 가운데보다 dz 위
    X,Y=np.meshgrid(g*a,g*b); dA=a*b/256; B=0
    for zf,q in ((h/2,1),(-h/2,-1)):
        rx=x+a/2-X; rz=dz-zf; B+=q*Br*dA/4/np.pi*np.sum(rx/(rx**2+Y**2+rz**2)**1.5)
    return B*1e3
S1=825.2
def field(Br,gap,zm,zs,steel=True):    # 강판 (z849.2) 거울상까지. 거울상은 위아래가 뒤집힌 자석의 같은 쪽 자화
    b=Bx(Br,gap*m,(zs-zm)*m)
    if steel: b+=Bx(Br,gap*m,(zs-(2*849.2-zm))*m)
    return b
def table(d,verbose=0):
    Z=np.arange(808.9,828.2,.2)        # 6f CAD: 빈 통 810.0, 천장 827.0, 통 자리 ±1.1
    worst=1e9
    for Br in (1.2*.98*.9*.95,1.2*1.1):   # 자석 ±10 %, 뜨거울 때 -5 % 안팎
        for gap in (9.0,9.5,10.0,10.6):    # 틈 9.5 ±0.5, 나쁜 쪽 여유 0.6 더
            B1=np.array([field(Br,gap,z,S1) for z in Z]); B2=np.array([field(Br,gap,z,S1-d) for z in Z])
            k=np.maximum(abs(B1),abs(B2)); i=k.argmin(); worst=min(worst,k[i])
            if verbose: print(f'  Br {Br:.2f} 틈 {gap}: 둘 중 큰 값의 최소 {k[i]:.2f} mT (자석 z{Z[i]:.1f}, B1 {B1[i]:+.1f} B2 {B2[i]:+.1f}); B2 전체 {B2.min():+.1f}~{B2.max():+.1f}, 신호 자리 (824.8) B1 {field(Br,gap,824.8,S1):+.2f} B2 {field(Br,gap,824.8,S1-d):+.2f}')
    return worst
if __name__=='__main__':
    for d in (4,5,6,7,8,9,10,12): print('간격',d,'mm: 어디에 있어도 둘 중 하나는 최소',round(table(d),2),'mT')
    table(8,1)
    print('한 개 + 고정 기준 자석: 플로트 값이', [round(field(1.2,9.5,z,S1),1) for z in (810,818,819.5,822,824.8,825.2,827,828.1)])
    # 지금 신호 (B1 문턱) 가 틈·자석 세기에 얼마나 흔들리나, 강판 거울상 포함
    from scipy.optimize import brentq
    n=field(1.176,9.5,824.8,S1)
    print('문턱',round(n,2),'자석 자리',[(Br,gap,round(brentq(lambda z:field(Br,gap,z,S1)-n,822,827),2)) for Br in (1.0,1.3) for gap in (9,10)])
