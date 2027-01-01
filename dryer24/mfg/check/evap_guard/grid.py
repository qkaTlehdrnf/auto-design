# 살창 격자보 (굽힘 + 비틀림). 폭 b x 깊이 h 살, 세로 살 간격 px, 가로 살 간격 pz. Ø30 으로 F N
import numpy as np
def run(E,b,h,gap,nz,edges,F=50,W=254,H=164,fr=6.,b2=None,at=(.5,.5),h2=None,sup=None,frz=None):
    h2=h2 or h; frz=frz or fr
    b2=b2 or b; p=gap+b; nx=int(round(W/p)); X=np.linspace(0,W,nx+1); Z=np.linspace(0,H,4*nz+1); G=E/2.7
    n=len(X)*len(Z); K=np.zeros((3*n,3*n)); idx=lambda i,j:i*len(Z)+j
    def beam(a,c,L,I,J,ax):
        k=E*I/L**3*np.array([[12,6*L,-12,6*L],[6*L,4*L*L,-6*L,2*L*L],[-12,-6*L,12,-6*L],[6*L,2*L*L,-6*L,4*L*L]])
        d=[3*a,3*a+1+ax,3*c,3*c+1+ax]; K[np.ix_(d,d)]+=k; t=G*J/L; o=[3*a+2-ax,3*c+2-ax]; K[np.ix_(o,o)]+=t*np.array([[1,-1],[-1,1]])
    pr=lambda b:(b*h**3/12,h*b**3/3*(1-.63*b/h) if b<h else b*h**3/3*(1-.63*h/b))
    pr2=lambda b,h:(b*h**3/12,(h*b**3/3*(1-.63*b/h) if b<h else b*h**3/3*(1-.63*h/b)))
    for i in range(len(X)):
        bb=fr if i in(0,len(X)-1) else b
        for j in range(len(Z)-1): beam(idx(i,j),idx(i,j+1),Z[1],*pr(bb),0)
    for j in range(0,len(Z),4):
        e_=j in(0,len(Z)-1); bb=frz if e_ else b2
        for i in range(len(X)-1): beam(idx(i,j),idx(i+1,j),X[1],*pr2(bb,h if e_ else h2),1)
    f=np.zeros(3*n); q=[(i,j) for i in range(len(X)) for j in range(len(Z)) if (X[i]-W*at[0])**2+(Z[j]-H*at[1])**2<=15**2]
    for i,j in q: f[3*idx(i,j)]=F/len(q)
    fix=[3*idx(i,j) for i in range(len(X)) for j in range(len(Z)) if ((i in(0,len(X)-1)) and 'x' in edges) or (j in(0,len(Z)-1) and 'z' in edges) or (i in(0,len(X)-1) and j in(len(Z)//5,len(Z)-1-len(Z)//5) and '4' in edges)]
    if sup: fix=[3*idx(int(np.abs(X-x).argmin()),j) for x in sup for j in(0,len(Z)-1)]
    fr_=np.setdiff1d(np.arange(3*n),fix); u=np.zeros(3*n); u[fr_]=np.linalg.solve(K[np.ix_(fr_,fr_)],f[fr_])
    w=u[::3]; op=gap/p*(1-(nz-1)*b2/H)
    return round(float(np.abs(w).max()),2),round(op*100)

if __name__=='__main__':
    D=dict(b=1.6,h=5.,gap=4.5,nz=9,edges='',W=250.,H=160.,fr=3.,frz=12.,b2=.8,h2=3.)
    A=[28,94,160,226]
    for nm,E in(('PP-T20 1500',1500),('PP-GF30 4500',4500),('PBT-GF30 6500',6500)):
        print(nm,'디자인 모양: 가운데',run(E,**D,sup=A),'나사 둘 + 발 없이',run(E,**D,sup=[28,226]),'옆 가운데',run(E,**D,sup=A,at=(.08,.5)))
    m=dict(D,b=1.8,gap=5.0,nz=5,b2=1.6,h2=5.)
    print('살 1.8, 틈 5.0, 가로 1.6x5 넷 GF30',run(4500,**m,sup=A))
