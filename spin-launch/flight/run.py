import json,sys,numpy as np
from ascent import *
from concurrent.futures import ProcessPoolExecutor
def one(k):
    o=optimize(**k); return (k,o[0][0],o[0][1].tolist(),len(o)) if o else (k,None,None,0)
def mc(a):
    x,seed,n=a; R=np.random.default_rng(seed); ms1=x[7]*5000; ms2=5000-ms1-FAIR-x[6]; e1,e2=.12,.13; out=[]
    for _ in range(n):
        z=R.normal(size=6); kd=1+.10*z[0]; I1=285*(1+.005*z[1]); I2=290*(1+.005*z[2]); v=2100*(1+.0025*z[3])
        d1=ms1*e1*(1+.025*z[4]); d2=ms2*e2*(1+.025*z[5]); m1=ms1*(1-e1)+d1; m2=ms2*(1-e2)+d2
        o=optimize(v=v,kd=kd,I1=I1,I2=I2,e1=d1/m1,e2=d2/m2,fixed=(m1,m2),warm=np.array(x))
        out.append([kd,I1/285-1,I2/290-1,v/2100-1,d1/(ms1*e1)-1,d2/(ms2*e2)-1,o[0][0] if o else np.nan])
    return out
if __name__=='__main__':
    ks=[dict(seeds=16)]+[dict(v=v,e=e,seeds=8) for v in (1500.,2100.,2700.) for e in (.10,.12,.15)]+[dict(ang=a,seeds=8) for a in (20.,25.,35.,40.,45.)]
    with ProcessPoolExecutor(2) as ex:
        S=list(ex.map(one,ks))
        for s in S: print(s[0],s[1] and round(s[1],1),s[3],flush=True)
        x=S[0][2]; M=sum(ex.map(mc,[(x,i,50) for i in range(16)]),[])
    M=np.array(M); np.savetxt('mc.csv',M,delimiter=',',header='drag,Isp1,Isp2,v,dry1,dry2,payload'); p=M[:,6]; ok=~np.isnan(p)
    print('MC',ok.sum(),'mean',p[ok].mean(),'sd',p[ok].std(),'P5',np.percentile(p[ok],5),'P(>=150)',(p[ok]>=150).mean())
    C=[np.corrcoef(M[ok,i],p[ok])[0,1]*p[ok].std() for i in range(6)]; print('기여 1sigma kg',np.round(C,1))
    json.dump(dict(cases=S,mc=dict(n=int(ok.sum()),failed=int((~ok).sum()),mean=p[ok].mean(),sd=p[ok].std(),p5=np.percentile(p[ok],5),p_ge_150=(p[ok]>=150).mean(),sens=dict(zip(['drag','Isp1','Isp2','v','dry1','dry2'],C)))),open('opt.json','w'),indent=1,default=float)
