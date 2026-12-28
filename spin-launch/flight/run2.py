"""1) 낮은 속도/각도는 이웃 해에서 이어가기(continuation) 2) 불확실성: 표본 최적화 -> 2차 반응면 -> 10만 표본"""
import json,numpy as np
from ascent import *
from concurrent.futures import ProcessPoolExecutor
J=json.load(open('opt.json')); X=np.array(J['cases'][0][2])
def cont(a):
    name,vals=a; x=X; r=[]
    for v in vals:
        o=optimize(**{name:v},warm=x,jit=5)
        if not o: r.append((name,float(v),None,None)); break
        x=o[0][1]; r.append((name,float(v),o[0][0],x.tolist()))
    return r
ms1=X[7]*5000; ms2=5000-ms1-FAIR-X[6]
SIG=np.array([.10,.005,.005,.0025,.025,.025])
def ev(a):
    z,seed=a; e1,e2=.12,.13; kd=1+SIG[0]*z[0]; d1=ms1*e1*(1+SIG[4]*z[4]); d2=ms2*e2*(1+SIG[5]*z[5]); m1=ms1*(1-e1)+d1; m2=ms2*(1-e2)+d2
    o=optimize(v=2100*(1+SIG[3]*z[3]),kd=kd,I1=285*(1+SIG[1]*z[1]),I2=290*(1+SIG[2]*z[2]),e1=d1/m1,e2=d2/m2,fixed=(m1,m2),warm=X,jit=4,rng=seed)
    return o[0][0] if o else np.nan
def feat(Z):
    c=[np.ones(len(Z))]+[Z[:,i] for i in range(6)]+[Z[:,i]*Z[:,j] for i in range(6) for j in range(i,6)]; return np.stack(c,1)
if __name__=='__main__':
    R=np.random.default_rng(5); Z=np.vstack([np.zeros((1,6)),2*np.eye(6),-2*np.eye(6),R.normal(size=(107,6))])
    with ProcessPoolExecutor(2) as ex:
        C=list(ex.map(cont,[('v',np.arange(2000,1490,-100.)),('ang',np.arange(28,19,-2.))]))
        for r in C: print([(q[1],q[2] and round(q[2],1)) for q in r],flush=True)
        y=np.array(list(ex.map(ev,[(z,i) for i,z in enumerate(Z)],chunksize=5)))
    ok=~np.isnan(y); print('수렴',ok.sum(),'/',len(y))
    # 덜 수렴한 표본(아래쪽 이탈)은 3회 걸러 다시 맞춤
    keep=ok.copy()
    for _ in range(4):
        c=np.linalg.lstsq(feat(Z[keep]),y[keep],rcond=None)[0]; e=y-feat(Z)@c; s=1.48*np.median(abs(e[keep])); keep=ok&(abs(e)<max(4*s,.3))
    print('사용',keep.sum(),'잔차 최대',abs(e[keep]).max(),'제외된 잔차',np.round(e[ok&~keep],1))
    P=feat(R.normal(size=(100000,6)))@c
    res=dict(continuation=C,n_opt=int(ok.sum()),n_fit=int(keep.sum()),fit_max_resid=float(abs(e[keep]).max()),mean=P.mean(),sd=P.std(),p1=np.percentile(P,1),p5=np.percentile(P,5),p50=np.percentile(P,50),p95=np.percentile(P,95),p_ge_150=(P>=150).mean(),lin_1sigma=dict(zip(['drag','Isp1','Isp2','v','dry1','dry2'],c[1:7])))
    print({k:v for k,v in res.items() if k!='continuation'}); json.dump(res,open('mc_fit.json','w'),indent=1,default=float); np.save('mc_samples.npy',P.astype('f4'))
