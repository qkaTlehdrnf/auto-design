"""무거운 쪽 코일 자리: 깊이(레일 쪽 87)는 그대로 두고 레이스트랙 안쪽으로 폭만 넓힘. 2D 철심 자기장으로 힘, 전류당 힘, 최대 자기장을 비교."""
import sys;sys.path.insert(0,'/mnt/project-files/spin-launch/r3/verify');from fem import *
SetNumThreads(1);m=M2(rail2d('A2'),.05,3);n=8;c=(np.arange(n)+.5)/n-.5;out=[]
def fld(P,C,I,px,pz,ea,eb):
    hx=np.zeros_like(px);hz=np.zeros_like(px)
    for (a,b),q in zip(P,C):
        ex=px-a;ez=pz-b;t=q*I/2/np.pi/np.maximum(ex*ex+ez*ez,ea*eb);hx+=t*ez;hz-=t*ex
    return hx,hz
def run(W,I,dx=0.):
    """W: 폭(z). 바깥 모서리 .690 과 .030 은 그대로"""
    LG=[(.69-W/2,1),(.03+W/2,-1),(-.03-W/2,-1),(-.69+W/2,1)];A=.09
    P=np.array([(XC+dx+a*A,z+b*W) for z,s in LG for a in c for b in c]);C=np.array([s/n/n for z,s in LG for a in c for b in c])
    H=fld(P,C,I,m.px,m.pz,.4*A/n,.4*W/n)
    for k in(0,1):m.hs[k].vec.FV().NumPy()[:]=H[k]
    m.phi.vec[:]=0;newton(m.fes,m.E,m.phi,tol=1e-12);G=grad(m.phi)
    F=sum(-mu0*G(m.mesh(a,b))[1]*q*I for (a,b),q in zip(P,C));g=(np.arange(20)+.5)/20-.5;best=0
    for z,s in LG[:2]:
        gx,gz=np.meshgrid(XC+dx+g*A,z+g*W);b_=fld(P,C,I,gx.ravel(),gz.ravel(),.6*A/n,.6*W/n);r=np.array([G(m.mesh(a,b)) for a,b in zip(gx.ravel(),gz.ravel())]);best=max(best,(mu0*np.hypot(b_[0]-r[:,0],b_[1]-r[:,1])).max())
    return F,best
for W in(.09,.114,.132):
    for I in(1.01e6,1.44e6):
        F,B=run(W,I);Fa,_=run(W,I,-.02);Fb,_=run(W,I,.02);d=dict(W=W,I=I/1e6,F_MN_8m=F*8/1e6,K_MN_m=(Fb-Fa)/.04*8/1e6,Bpk=B,pack=W*1e3*87);out.append(d);print({k:round(v,3) for k,v in d.items()},flush=True)
json.dump(out,open('pocket.json','w'),indent=1)
# 자리 단면: winding.py 식(층 12, 좋게/나쁘게), 질소 완충 2.4 mm 까지
for w,h in((87,89),(87,101),(87,113),(87,131),(95,95)):
    A=w*h-104.
    print(w,h,{f'{l} mm':[round((A-11*l*w-l*h)*t*p) for t,p in((.9,.95),(.85,.92))] for l in(1.,2.,2.4)},'필요 중간 4332, 무거운 쪽 6750')
