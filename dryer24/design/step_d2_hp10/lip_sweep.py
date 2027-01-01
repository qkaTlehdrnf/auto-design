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
def run(E,b,tilt,fr,comps,Y=20.5,YA=14.,e0=0.):
    t=math.radians(tilt);us=np.linspace(0,b,81);bow=(b*b/4-(us-b/2)**2)/2/R
    bk=np.c_[E-us*math.cos(t),Y-us*math.sin(t)+bow]
    k=(Y-.15-YA)/E;eb=E-b*4/6*math.cos(t)-.15;tip=np.array([eb,YA+k*eb+.475]);root=np.array([e0,YA+k*e0+.475]);phi=math.atan(k);h=.95*math.cos(phi)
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


import sys,itertools
from multiprocessing import Pool
def one(a):
    global R
    nm,E,b,t,Y,YA,r=a; R=r; n=round(Y-18.5,1); C=[round(n+d,1) for d in(-.5,-.3,0,.3,.5)]
    try:
        q=run(E,b,t,.5,C,Y,YA,.8); L=[[leak(q[c][1],b,q[c][2],h) for c in C] for h in(.05,.07)]
        return a,L[0][2],L[1][2],max(L[1][1:4]),max(L[1]),max(L[0]),max(q[c][0] for c in C)*1e3
    except Exception as x: return a,repr(x)
if __name__=='__main__':
    J=[('옆',5.6,b,t,20.5,14.,r) for b in(2.,) for r in(3.,5.,7.,10.) for t in(26,28,30)]+[('아래',4.3,b,t,20.,14.8,r) for b in(1.5,2.) for r in(3.,5.,7.,10.) for t in(28,30,32,34)]
    with Pool(4) as p: o=p.map(one,J,chunksize=1)
    for k in('옆','아래'):
        print(k,'(E,b,기울기,Y,YA,R) 보통.05 보통.07 ±0.3에서.07 ±0.5에서.07 ±0.5에서.05 힘')
        for x in sorted([x for x in o if x[0][0]==k and len(x)>2],key=lambda x:x[4])[:9]: print(x[0][1:],[round(v) for v in x[1:]])
        for x in o:
            if x[0][0]==k and x[0][-1]==10. and len(x)>2 and x[0][3] in(28,30): print('   지금 무리',x[0][1:],[round(v) for v in x[1:]])
