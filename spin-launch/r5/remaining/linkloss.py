"""링크 하나가 끊어졌을 때 이웃 링크로 가는 몫: 코일 상자를 긴 보, 링크를 스프링으로(간격 s). r5.
상자 EI: 티타늄 상자 단면 r4.7(앞판 4, 뒤판 3.6, 웹 바깥 10/안쪽 3.6, 폭 180 x 깊이 약 138 mm) + 도체 묶음(E 50 GPa, 87x89)."""
import numpy as np
s=.18;n=45
def box():
    E,b,h=114e9,.18,.138;A=[(b*.004,h/2),(b*.0036,-h/2)];w=.010+.0036;I=sum(a*z*z for a,z in A)+w*h**3/12;return E*I+50e9*.087*.089**3/12*0+50e9*.087*.089*.02**2
EI=box();print('EI %.2e N m2'%EI)
def solve(k,gone=()):
    m=4;N=(n-1)*m+1;l=s/m;K=np.zeros((2*N,2*N));F=np.zeros(2*N);ke=EI/l**3*np.array([[12,6*l,-12,6*l],[6*l,4*l*l,-6*l,2*l*l],[-12,-6*l,12,-6*l],[6*l,2*l*l,-6*l,4*l*l]])
    for e in range(N-1):i=2*e;K[i:i+4,i:i+4]+=ke;F[i:i+4]+=l*np.array([.5,l/12,.5,-l/12])
    for j in range(n):
        if j not in gone:K[2*j*m,2*j*m]+=k
    u=np.linalg.solve(K,F);return np.array([0 if j in gone else k*u[2*j*m] for j in range(n)])/s
# 링크 한 벌(자리 하나): 작은 링크 두 가닥 5.5x33, 길이 60 mm, E 50 GPa. 핀과 귀의 무름을 포함해 x0.3~1
for f in(.3,1.):
    k=f*50e9*2*5.5e-3*.033/.06*1
    for nm,g in(('가운데 하나',(22,)),('끝에서 둘째',(1,)),('맨 끝',(0,)),('나란히 둘',(22,23))):
        r0=solve(k);r=solve(k,g);i=np.argmax(r/r0*(r>0));print('강성 x%.1f k %.0f MN/m %s: 최대 배율 %.2f (자리 %d)'%(f,k/1e6,nm,(r/np.maximum(r0,1e-9)).max(),i))
