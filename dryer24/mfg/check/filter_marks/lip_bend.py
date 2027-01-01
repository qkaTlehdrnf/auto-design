"""필터 2 앞 혀가 눌렸을 때 발이 얼마나 기우나: 마디 30 개 보 + 단단한 볼록 발 + 평평한 자리. 눌림을 0 부터 조금씩 늘려 이어 풂 (에너지 최소).
한계: 2차원 (모서리 빠짐), 쇼어 A 60 쯤 선형, 마찰은 안쪽으로 미끄럼 마찰 하나"""
import numpy as np,math
from scipy.optimize import minimize
from scipy.integrate import quad
mu_,W,dp=1.8e-5,.96,140.;den=.62*(2*dp/1.2)**.5;R=10.;EM=5.;N=30
def A(gap,a,b):
    I=quad(lambda x:1/gap(x)**3,a,b,points=[0] if a<0<b else None,limit=200)[0]*1e6
    v=dp*W/(12*mu_*I)/den*1e6;o=W*1e3*min(gap(x) for x in np.linspace(a,b,201));return 1/(1/v**2+1/o**2)**.5
def leak(a,b,u,h):      # a 발 현의 기울기 (+ 바깥 끝이 깊음), u 접점 (바깥 끝에서)
    if .02<u<b-.02: return A(lambda x:h+x*x/2/R,-u,b-u)
    ex=max(math.radians(abs(a))-b/2/R,0);return A(lambda x:h+ex*x+x*x/2/R,0,b)
def run(E,b,tilt,fr,comps,Y=20.5,YA=14.,RE=0.):      # RE 뿌리 자리 (막는 턱 바깥이면 0.8)
    t=math.radians(tilt);us=np.linspace(0,b,81);bow=(b*b/4-(us-b/2)**2)/(2*R)
    bk=np.c_[E-us*math.cos(t),Y-us*math.sin(t)+bow]
    k=(Y-.15-YA)/E;eb=E-b*4/6*math.cos(t)-.15;tip=np.array([eb,YA+k*eb+.475]);phi=math.atan(k);root=np.array([RE,YA+k*RE+.475]);h=.95*math.cos(phi)
    L=np.hypot(*(tip-root));ds=L/N;K=EM*h**3/12/ds;rel=bk-tip
    def geo(w):
        th=phi+np.cumsum(w);d=th[-1]-phi;p=root+[ds*np.cos(th).sum(),ds*np.sin(th).sum()];c,s=math.cos(d),math.sin(d)
        return rel@np.array([[c,s],[-s,c]])+p,math.degrees(d)
    w=np.zeros(N);o={};F=0.;top=bk[:,1].max()
    for cm in np.arange(.1,max(comps)+.01,.1):
        for it in range(3 if fr else 1):
            j0=geo(w)[0][:,1].argmax()
            def en(w):
                q,_=geo(w);pen=np.maximum(q[:,1]-(top-cm),0);return .5*K*(w*w).sum()+.5*60*(pen**2).sum()/3+fr*F*q[j0,0]
            w=minimize(en,w,method='BFGS',options=dict(maxiter=400)).x
            q,d=geo(w);F=(60*np.maximum(q[:,1]-(top-cm),0)).sum()/3
        for c in comps:
            if abs(c-cm)<.01: u=us[q[:,1].argmax()];o[c]=(F,tilt+d,u,q[0,0]-E)
    return o
if __name__=='__main__':
    from multiprocessing import Pool
    # 발 반지름 R 은 위의 R (권고: 옆 8, 아래 5) 을 바꿔 돌림
    C=(1.,1.5,2.,2.5);J=[('옆',5.6,2.,t,fr,20.5,14.,re) for re in(.4,.8) for t in(24,26,28) for fr in(.5,)]+[('아래',4.3,1.5,t,fr,20.,14.8,re) for re in(.4,.8) for t in(27,30) for fr in(.5,)]+[('옆',5.6,2.,28,.7,20.5,14.,.8),('아래',4.3,1.5,30,.7,20.,14.8,.8),('옆',5.6,2.,26,.7,20.5,14.,.8),('아래',4.3,1.5,28,.5,20.,14.8,.8)]
    def g(q):
        n,E,b,t,fr,Y,ya,re=q
        return f'{n} 미리{t} 마찰{fr} 뿌리{re}',{c:f'기움{a:.0f} {leak(a,b,u,.05):.0f}/{leak(a,b,u,.07):.0f}' for c,(F,a,u,dx) in run(E,b,t,fr,C,Y=Y,YA=ya,RE=re).items()}
    with Pool(4) as p:
        for r in p.imap(g,J): print(*r,flush=True)
