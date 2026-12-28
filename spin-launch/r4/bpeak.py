"""코일 단면의 자기장(2D, 철 포함). 팩 단면 한 변 A와 전류별 최대/평균 |B|. 회로 12개를 단면 안 6 x 2 묶음으로 보고, 일부 회로가 0이 되고 남은 회로가 전류를 이어받을 때
각 회로 자리의 국부 자기장 변화 dB. coupled.py의 증분 대신 공기 중 국부 자기장만(철 반작용은 총 전류가 거의 같아 변하지 않음)."""
import sys;sys.path.insert(0,'../r3/verify')
from fem import *
import fem
SetNumThreads(4);m=M2(rail2d('A2'),.05,3);n=8;c=(np.arange(n)+.5)/n-.5
out=[]
def cur(P,C,I,px,pz,e):
    hx=np.zeros_like(px);hz=np.zeros_like(px)
    for (a,b),q in zip(P,C):
        ex=px-a;ez=pz-b;t=q*I/2/np.pi/np.maximum(ex*ex+ez*ez,e*e);hx+=t*ez;hz-=t*ex
    return hx,hz
for I0,W in((1.88e6,.09),(.89e6,.09),(.89e6,.0625),(1.15e6,.09),(1.15e6,.071)):
    P=np.array([(XC+a*W,z+b*W) for z,sg in LEGS for a in c for b in c]);C=np.array([sg/n/n for z,sg in LEGS for a in c for b in c])
    H=cur(P,C,I0,m.px,m.pz,.4*W/n)
    for k in(0,1): m.hs[k].vec.FV().NumPy()[:]=H[k]
    m.phi.vec[:]=0;newton(m.fes,m.E,m.phi,tol=1e-12);G=grad(m.phi)
    g=(np.arange(24)+.5)/24-.5;best=0;av=[]
    for z,sg in LEGS[:2]:
        gx,gz=np.meshgrid(XC+g*W,z+g*W);bx,bz=cur(P,C,I0,gx.ravel(),gz.ravel(),.6*W/n)
        r=np.array([G(m.mesh(a,b)) for a,b in zip(gx.ravel(),gz.ravel())]);B=mu0*np.hypot(bx-r[:,0],bz-r[:,1]);best=max(best,B.max());av.append(B.mean())
    J=I0/W**2/1e6;cap=400*(20/best)**.6;out.append(dict(I=I0,W=W,J=J,Bpk=best,Bav=max(av),frac20K=J/cap));print(out[-1],flush=True)
json.dump(out,open('bpeak.json','w'),indent=1)
