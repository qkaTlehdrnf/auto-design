"""주 코일이 닫힌 초전도 회로(자속 보존)일 때 제어 코일의 힘과 자기 에너지. 2D 비선형 운전점 둘레의 증분 모델, 유효 길이 7.66 m.
제어 도선 후보를 (X,|Z|) 격자에 위아래 대칭 쌍으로 두고 전류 배분을 최적화. F=k^T I, E=1/2 I^T L I. 정격 = (E 계수) x 제어력 x 변화율."""
import sys;sys.path.insert(0,'../r3/verify')
from fem import *
SetNumThreads(4);LE=7.66;m=M2(rail2d('A2'),.05,3)
XS=(-.722,-.60,-.52);ZS=(.0,.2,.36,.5,.8,.92)
CAND=[(a,b) for a in XS for b in ZS]
hsx=s=None
def field(P,C,e):
    hx=np.zeros_like(m.px);hz=np.zeros_like(hx)
    for (a,b),i in zip(P,C):
        ex=m.px-a;ez=m.pz-b;q=i/2/np.pi/(ex*ex+ez*ez+e*e);hx+=q*ez;hz-=q*ex
    return hx,hz
n=4;c_=(np.arange(n)+.5)/n-.5
def main_pts():
    P=[(XC+a*A,z+b*A) for z,sg in LEGS for a in c_ for b in c_];C=[sg/n/n for z,sg in LEGS for a in c_ for b in c_];return np.array(P),np.array(C)
def ctl_pts(k):
    a,b=CAND[k];w=.05;q=(-.5,.5);P=[(a+u*w/2,sz*b+v*w/2) for sz in(1,-1) for u in q for v in q];return np.array(P),np.full(8,1/8.)
SETS=[(main_pts(),.4*A/n)]+[(ctl_pts(k),.02) for k in range(len(CAND))]
# 복귀 전류: 후보마다 합이 0이 아니므로 뒤에서 합=0 조건을 둠
w=GridFunction(m.ir);w.vec[:]=0
def solve(I,dx_,keepphi=False):
    H=[np.zeros_like(m.px),np.zeros_like(m.px)];U=[]
    for ((P,C),e) in SETS: U.append(field(P+np.array([dx_,0]),C,e))
    for i,u in zip(I,U):
        H[0]+=i*u[0];H[1]+=i*u[1]
    for k in(0,1): m.hs[k].vec.FV().NumPy()[:]=H[k]
    newton(m.fes,m.E,m.phi,tol=1e-12)
    G=grad(m.phi);F=0.
    for i,((P,C),e) in zip(I,SETS):
        if i==0: continue
        for (a,b),q in zip(P+np.array([dx_,0]),C): F+=i*q*(-mu0*G(m.mesh(a,b))[1])
    # 자속 lambda_k = int B.h_k dV (철 반작용 포함). 공기 중 자기 항은 상수라 차분에서 정확
    Hx=GridFunction(m.ir);Hz=GridFunction(m.ir);gx=GridFunction(m.ir);gz=GridFunction(m.ir)
    gx.Interpolate(G[0]);gz.Interpolate(G[1])
    hx=H[0]-gx.vec.FV().NumPy();hz=H[1]-gz.vec.FV().NumPy();h2=hx*hx+hz*hz
    R=np.sqrt(h2+1);nu=mu0+FE*PF*(1.45/(R+80.)+.6/(R+9000.))
    lam=np.array([np.sum(WT*nu*(hx*u[0]+hz*u[1])) for u in U]);return F,lam
# 적분점 무게와 철 표시
u,v=None,None
def ipdata():
    one=GridFunction(m.ir);W=np.zeros_like(m.px);fe=GridFunction(m.ir);fe.Interpolate(m.mesh.MaterialCF({'fe':1.},default=0.))
    # 무게: 요소별 적분 = 규칙 무게 x 야코비
    from ngsolve import BaseVector
    fes=IntegrationRuleSpace(m.mesh,order=2*3-1);t=fes.TestFunction();lf=LinearForm(fes);lf+=t*dx(intrules=m.ir.GetIntegrationRules());lf.Assemble();return np.array(lf.vec.FV().NumPy()),np.array(fe.vec.FV().NumPy())
WT,FE=ipdata()
def analyse(I0,gapshift=0.):
    N=len(SETS);I=np.zeros(N);I[0]=I0;d=.01e6
    F0,l0=solve(I,0.);L=np.zeros((N,N));k=np.zeros(N)
    for j in range(N):
        r=[]
        for sg in(1,-1): J=I.copy();J[j]+=sg*d;r.append(solve(J,0.))
        L[j]=(r[0][1]-r[1][1])/2/d;k[j]=(r[0][0]-r[1][0])/2/d
    L=.5*(L+L.T)*LE;k=k*LE;F0*=LE
    print('운전점 I %.2f MA F %.1f MN, L_main %.1f uH, dF/dI %.1f, 대칭 오차 %.1e'%(I0/1e6,F0/1e6,L[0,0]*1e6,k[0],0))
    # 자속 보존 소거
    Lp=L[1:,1:]-np.outer(L[1:,0],L[0,1:])/L[0,0];kp=k[1:]-k[0]*L[1:,0]/L[0,0]
    res={}
    def opt(LL,kk,idx):
        idx=np.array(idx);A_=LL[np.ix_(idx,idx)];b=kk[idx];o=np.ones(len(idx));K=np.block([[A_,o[:,None]],[o[None,:],np.zeros((1,1))]]);x=np.linalg.solve(K,np.r_[b,0])[:-1]
        x/=b@x;return float(x@A_@x),x
    near=[i for i,(a,b) in enumerate(CAND) if a==-.722];back=[i for i,(a,b) in enumerate(CAND) if a>-.61]
    for nm,ids in(('모든 자리',range(len(CAND))),('간격 쪽 앞면',near),('주 코일 뒤',back)):
        for tag,LL,kk in(('전류 일정',L[1:,1:],k[1:]),('자속 보존',Lp,kp)):
            c,x=opt(LL,kk,ids);res[nm+' '+tag]=dict(E_coef=c,ampturn_per_N=float(np.abs(x).sum()),x={str(CAND[i]):float(q) for i,q in zip(ids,x)});print(nm,tag,'계수 %.2e J/N2, 도선 전류 합 %.3f A/N'%(c,np.abs(x).sum()),flush=True)
    a=k[0];print('주 코일과 같은 모양, 전류 일정 계수 %.2e'%(L[0,0]/a**2))
    # 주 코일 다리 자리 근처(뒤 X=-.60, Z .8/.0)로 만든 한 코일: 결합 계수
    for z1,z2,xx in((.8,.0,-.60),(.8,.2,-.722),(.92,.36,-.722),(.5,.2,-.722),(.8,.5,-.722)):
        i,j=CAND.index((xx,z1)),CAND.index((xx,z2));x=np.zeros(len(CAND));x[i]=1;x[j]=-1
        kc=k[1:]@x;kf=kp@x;Lc=x@L[1:,1:]@x;Lf=x@Lp@x;Mm=L[0,1:]@x;print('코일 %s: k=%.2f, 힘/전류 %.1f -> 자속 보존 %.2f, 계수 %.2e -> %.2e'%((xx,z1,z2),Mm/np.sqrt(Lc*L[0,0]),kc,kf,Lc/kc**2,Lf/kf**2),flush=True)
        res['coil_%g_%g_%g'%(xx,z1,z2)]=dict(k=Mm/np.sqrt(Lc*L[0,0]),kap=kc,kap_flux=kf,c=Lc/kc**2,c_flux=Lf/kf**2)
    return dict(I=I0,F=F0,L_main=L[0,0],kap=k[0],res=res)
o=[analyse(I) for I in(.70e6,.88e6)]
json.dump(o,open('coupled_low.json','w'),indent=1,ensure_ascii=False,default=float)
