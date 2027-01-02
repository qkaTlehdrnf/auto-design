"""꼬리 치마 질량(TAILM), 항력(CDT)은 환경변수. python pay.py kd ang [mc]"""
import sys,json,os,numpy as np
from ascent_tail import *
J=json.load(open('/mnt/project-files/spin-launch/flight/opt.json')); X=np.array(J['cases'][0][2])
M0=float(os.environ.get("M0",5000)); kd,ang=float(sys.argv[1]),float(sys.argv[2]); best=[]
for r in (0,1):
    best+=optimize_(m0=M0,ang=ang,kd=kd,warm=X,jit=12,rng=r)+optimize_(m0=M0,ang=ang,kd=kd,seeds=6,rng=r+7)
best.sort(key=lambda o:-o[0]); mp,x=best[0]; m=M0-TAILM[0]; ms1=x[7]*m; ms2=m-ms1-FAIR-mp
out=dict(m0=M0,tail_kg=float(TAILM[0]),cd_tail=float(CDT[0]),kd=kd,ang=ang,payload=mp,top=[round(b[0],2) for b in best[:5]],stage1=ms1,stage2=ms2,t_ign=x[0],x=x.tolist())
if len(sys.argv)>3:
    S=np.array([.10,.005,.005,.0025,.025,.025]); R=np.random.default_rng(5); Z=np.vstack([np.zeros((1,6)),2*np.eye(6),-2*np.eye(6),R.normal(size=(57,6))])
    def feat(Z): return np.stack([np.ones(len(Z))]+[Z[:,i] for i in range(6)]+[Z[:,i]*Z[:,j] for i in range(6) for j in range(i,6)],1)
    y=[]
    for i,z in enumerate(Z):
        k1,k2=(.12,.13) if not FEA else (efea(ms1,float(FEA.split(',')[0]),3672.,.037),efea(ms2,float(FEA.split(',')[1]),515.,.03)); d1=ms1*k1*(1+S[4]*z[4]); d2=ms2*k2*(1+S[5]*z[5]); a=ms1*(1-k1)+d1; b=ms2*(1-k2)+d2
        o=optimize_(ang=ang,v=2100*(1+S[3]*z[3]),kd=kd*(1+S[0]*z[0]),I1=285*(1+S[1]*z[1]),I2=290*(1+S[2]*z[2]),e1=d1/a,e2=d2/b,fixed=(a,b),warm=x,jit=3,rng=i); y.append(o[0][0] if o else np.nan)
    y=np.array(y); k=~np.isnan(y)
    for _ in range(4): c=np.linalg.lstsq(feat(Z[k]),y[k],rcond=None)[0]; e=y-feat(Z)@c; k=~np.isnan(y)&(abs(e)<max(4*1.48*np.nanmedian(abs(e[k])),.3))
    P=feat(R.normal(size=(100000,6)))@c; out['mc']=dict(n=int(k.sum()),n_run=len(Z),resid=float(abs(e[k]).max()),mean=P.mean(),sd=P.std(),p5=np.percentile(P,5),p_ge_150=(P>=150).mean())
if FEA:A,B_=map(float,FEA.split(','));out.update(e1=efea(ms1,A,3672.,.037),e2=efea(ms2,B_,515.,.03),fair=FAIR)
print(json.dumps(out,default=float))
