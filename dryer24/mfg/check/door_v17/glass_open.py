# 유리 원판(휨) + 문 테(곡선 보, 나사 8개 고정) + 뒤 폼(비선형) + 턱 접촉(당김 없음). 정적 손 모델, 실물 아님
# 가정: ABS 2200 MPa, 유리 70 GPa, 나사 자리는 완전 고정, 문 고리는 단단함, 폼 응력 = 3*s25*e/(1-e)
import sys,math,numpy as np
src=open('/root/mfg/check/door_v17/trim_section.py').read().split('for d in(180,120,0)')[0]; exec(src)
E=2200.;G=E/2/1.38; N=360; th=np.arange(N)*2*math.pi/N; ds=2*math.pi/N
sec={d:props(sect(d)) for d in list(range(0,95,5))}
def P(i): d=(i+.5)*360/N; d=min(d,360-d); d=d if d<90 else 90; return sec[int(round(d/5)*5)]
RC=231.1; RL,RF=223.75,223.
def trim(screws,mul=1):
    K=np.zeros((3*N,3*N)); L=2*RC*math.sin(math.pi/N)
    for i in range(N):
        j=(i+1)%N; t=(i+.5)*2*math.pi/N; tx,tz=-math.sin(t),math.cos(t); _,_,_,I,J,_=P(i); I*=mul;J*=mul
        a=12*E*I/L**3;b=6*E*I/L**2;c=4*E*I/L;d=2*E*I/L;e=G*J/L
        k=np.array([[a,0,b,-a,0,b],[0,e,0,0,-e,0],[b,0,c,-b,0,d],[-a,0,-b,a,0,-b],[0,-e,0,0,e,0],[b,0,d,-b,0,c]])
        R=np.array([[1,0,0],[0,tx,tz],[0,-tz,tx]]);M=np.zeros((6,6));M[:3,:3]=R;M[3:,3:]=R
        ix=[3*i,3*i+1,3*i+2,3*j,3*j+1,3*j+2]; K[np.ix_(ix,ix)]+=M.T@k@M
    fr=np.setdiff1d(np.arange(3*N),[3*int(round(a/360*N))+k for a in screws for k in(0,1,2)])
    B=np.zeros((3*N,N)); dr=RL-RC
    for m in range(N): B[3*m,m]=1;B[3*m+1,m]=-dr*math.sin(th[m]);B[3*m+2,m]=dr*math.cos(th[m])
    return B[fr].T@np.linalg.solve(K[np.ix_(fr,fr)],B[fr])        # 턱 유연도
# 유리 Ritz
R=225.5;nu=.22;D=70000*3.2**3/12/(1-nu**2); modes=[(n,n+2*k) for n in range(0,21) for k in range(5)]
def ev(r,t): return np.array([ (r/R)**p*np.cos(n*t) for n,p in modes]).T
gr,wr=np.polynomial.legendre.leggauss(40); gr=(gr+1)/2*R; wr=wr/2*R; tt=np.arange(96)*2*math.pi/96
Kg=np.zeros((len(modes),)*2)
for r,w in zip(gr,wr):
    q=r/R; W=[];X=[];Y=[]
    for n,p in modes:
        rr=p*(p-1)*q**(p-2)/R**2 if p>1 else 0*q; r1=p*q**(p-1)/R if p>0 else 0
        c,s=np.cos(n*tt),np.sin(n*tt); W.append(rr*c); X.append((r1/r-n*n*q**p/r**2)*c); Y.append((-n*(r1/r-q**p/r**2))*s)
    W,X,Y=map(np.array,(W,X,Y)); f=D*w*r*2*math.pi/96
    Kg+=f*(W@W.T+X@X.T+nu*(W@X.T+X@W.T)+2*(1-nu)*Y@Y.T)
FL,FF=ev(RL,th),ev(RF,th); deg=np.degrees(th); on=(deg>24.4)&(deg<335.6); plate=on&((deg<49.5)|(deg>311)); KT=7*RL*ds
def run(C,g,s25,free=3.0,load=0,at=180):
    c=np.zeros(len(modes)); u=np.zeros(N); f=np.zeros(N); Pl=load*ev(RL,np.array([math.radians(at)]))[0]
    def foam(w):
        o=np.zeros(N);k=np.zeros(N)
        for width,gap in((4*np.ones(N)*on-2.4*plate,g),(2.4*plate,g-.4)):
            gp=gap+w; e=np.clip(1-gp/free,0,.9); a=width*RF*ds/1000*s25*3; o+=a*e/(1-e); k+=np.where(e>0,a/(1-e)**2/free,0)
        return o,k
    x=np.concatenate([c,f]); m=len(modes); act=np.ones(N,bool)
    for it in range(200):
        c,f=x[:m],x[m:]; o,k=foam(FF@c); w=FL@c
        A=np.zeros((m+N,)*2); b=np.zeros(m+N)
        A[:m,:m]=Kg+FF.T@(k[:,None]*FF)+1e-9*np.eye(m); A[:m,m:]=FL.T; b[:m]=FF.T@(o+k*(FF@c))+Pl
        # 접촉: w - C f - f/KT = 0 (닿음), f=0 (떨어짐)
        for i in range(N):
            if act[i]: A[m+i,:m]=FL[i]; A[m+i,m:]=-C[i]; A[m+i,m+i]-=1/KT
            else: A[m+i,m+i]=1
        y=np.linalg.solve(A,b); gapv=FL@y[:m]-C@y[m:]; na=np.where(act,y[m:]>-1e-9,gapv>1e-9); d=np.abs(y-x).max(); x=x+(y-x)*(1 if it<30 else .5)
        if (na==act).all() and d<1e-6: break
        act=na
    c,f=x[:m],x[m:]; u=C@f; o,_=foam(FF@c); return u,FL@c,f,o.sum(),it
S8=(45,75,105,135,225,255,285,315); S10=S8+(180,); 
C8=trim(S8);C9=trim(S10)
if __name__=='__main__':
    print('단면 I,J 0..45:',[(d,round(sec[d][3]),round(sec[d][4])) for d in(0,15,25,30,45,90)])
    print('폼 없이 확인: 균일 0.1 N/mm 턱 180도 %.2f'%((C8@(np.ones(N)*.1*RF*ds*on))[180]))
    for nm,C in(('나사 8',C8),('180도 추가',C9)):
        for free in(2.5,3.0):
            for s25 in(20,35,60):
                for g in(1.45,1.8):
                    u,w,f,F,it=run(C,g,s25,free); i=int(np.abs(u).argmax()); print(nm,'폼',free,'s25',s25,'틈',g,'힘 %.0f N 테 최대 %.2f (%d도) 180도 테 %.2f 유리 %.2f 0도 %.2f 접촉합 %.0f it %d'%(F,u[i],i,u[180],w[180],u[0],f.sum(),it))
        for g in(1.8,2.15):
            for L in(100,200):
                u,w,f,F,it=run(C,g,35,3.0,L); u0,w0,_,_,_=run(C,g,35,3.0); print(nm,'앞으로 %d N 180도 틈 %.2f: 유리 추가 %.2f, 테 %.2f it %d'%(L,g,w[180]-w0[180],u[180],it))
