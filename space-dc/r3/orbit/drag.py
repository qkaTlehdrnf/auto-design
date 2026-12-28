import sys,json,numpy as np
sys.path.insert(0,'../calc'); import params as P, pymsis
def rho(h,f,ap):
    lon=np.arange(0,360,30.); lat=np.array([-80,-60,-30,0,30,60,80.])
    r=pymsis.calculate(np.datetime64('2030-03-21T12:00'),lon,lat,np.atleast_1d(h),f107s=f,f107as=f,aps=[[ap]*7])
    r=np.asarray(r); return np.nanmean(r[...,0],axis=(0,1,2)), np.nanmean(r[...,3],axis=(0,1,2))
hs=np.arange(120,660,10.); out={}; M=json.load(open('../calc/sizing.json'))['mass']['launch']
for nm,f,ap in (('태양 극소',70,4),('평균',140,10),('태양 극대',220,18)):
    d,o=rho(hs,f,ap); i=list(hs).index(600); v=np.sqrt(P.MU/(P.RE+6e5))
    # 정상 자세: 몸통 앞면 + 날개와 방열판 모서리 + 표면 마찰
    Aop=2.4*7.3+4*26*.03+2*6*.04; Askin=2*(4*P.WG_W*P.WG_L+P.A_RAD); 
    D=.5*d[i]*v*v*(2.3*Aop+0.1*Askin)
    AO=o[i]*v*1e-4
    def life(CdA,m):
        t=0
        for h in np.arange(600,150,-1.):
            r=P.RE+h*1e3; rh=np.exp(np.interp(h,hs,np.log(d))); t+=1e3/(rh*CdA/m*np.sqrt(P.MU*r))
        return t/86400/365.25
    Atum=(P.A_ARR+P.A_RAD+2.4*7.3)/2      # 임의 회전 평균 투영(양면 판 = A/2)
    out[nm]=dict(rho=d[i],drag_mN=D*1e3,dv_yr=D/M*3.156e7,AO_cm2s=AO,life_op=life(2.3*Aop+.1*Askin,M),life_tumble=life(2.2*Atum,M))
print(json.dumps(out,ensure_ascii=False,indent=1,default=float)); json.dump(out,open('drag.json','w'),ensure_ascii=False,indent=1,default=float)
