"""7 cc R290 롤링 피스톤 압축기 1회전 계산 (압축실 질량·에너지 적분, 누설, 밸브, 마찰). 추정 계산이며 측정 아님.
가정 틈새: 롤러-실린더 12 um, 롤러 끝면 9 um(한쪽), 베인 옆 10 um. 기름 점도 4 mPa.s (냉매가 녹은 상태), 용해 냉매 12 %.
사용: python3 comp_sim.py sweep | map"""
import math, sys, json, os
import numpy as np, CoolProp as C, CoolProp.CoolProp as CP
from multiprocessing import Pool
K=273.15; AS=None
def st():
    global AS
    if AS is None: AS=C.AbstractState('HEOS','Propane')
    return AS
def nozzle(P1,h1,s1,P2,A,Cd,S):
    """등엔트로피 노즐 (초크 포함, 이상기체식 k=1.13)"""
    if P2>=P1 or A<=0: return 0.
    k=1.13; pr=max(P2/P1,(2/(k+1))**(k/(k-1))); S.update(C.PSmass_INPUTS,P1,s1); r=S.rhomass()
    return Cd*A*math.sqrt(2*k/(k-1)*P1*r*(pr**(2/k)-pr**((k+1)/k)))
def geom(Rc,e,Vd): 
    H=Vd/(math.pi*e*(2*Rc-e)); return H,Rc-e
def run(Rc,e,n,Te,Tc,Vd=7e-6,rs=7e-3,SH=10,SC=4.5,dr=12e-6,de=9e-6,mu=4e-3,dport=5.5e-3,vcl=.007,dTs=6.,tv=3.2e-3,Lb=(26e-3,22e-3),step=1.):
    S=st(); H,Rr=geom(Rc,e,Vd); re=rs+e+.8e-3     # 편심축 반지름 (축이 지나갈 여유)
    if Rr-re<3.0e-3: return None                  # 롤러 두께 3 mm 이상
    Pe=CP.PropsSI('P','T',Te+K,'Q',1,'Propane'); Pc=CP.PropsSI('P','T',Tc+K,'Q',1,'Propane'); w=2*math.pi*n
    S.update(C.PT_INPUTS,Pe,Te+SH+K); h1,rho1=S.hmass(),S.rhomass(); h3=CP.PropsSI('H','T',Tc-SC+K,'P',Pc,'Propane')
    S.update(C.PT_INPUTS,Pe,Te+SH+dTs+K); u,rho,hs,ss=S.umass(),S.rhomass(),S.hmass(),S.smass(); rs0=rho
    ph=np.linspace(0,2*math.pi,721)
    def rr(a): return e*np.cos(a)+np.sqrt(Rr**2-(e*np.sin(a))**2)
    th=np.radians(np.arange(0,360+step/2,step)); X=np.array([Rc-rr(-t) for t in th]); At=math.pi*(Rc**2-Rr**2)
    As=[]
    for t,x in zip(th,X):
        p=np.linspace(0,t,400); As.append(max(0,np.trapezoid(.5*(Rc**2-rr(p-t)**2),p)-.5*tv*x))
    Vc=np.maximum((At-tv*X-np.array(As))*H,0)+vcl*Vd
    i0=int(25/step); V=Vc[i0]; m=rho*V; U=m*u; dt=math.radians(step)/w; mleak=0; mdis=0; Hd=0; Wpv=0; P=Pe; Pl=[]
    Ap=math.pi/4*dport**2; Fspr=12.; Wv=0; Wb=0; end=2*math.pi*de**3*(Pc-Pe)/(6*mu*math.log(Rr/re)); mend=end*900*.12*.5  # 끝면 기름 누설에 녹아 온 냉매 (절반은 흡입실)
    S.update(C.PT_INPUTS,Pc,Tc+25+K); hoil=S.hmass()
    for i in range(i0,len(th)-1):
        nsub=8
        for k in range(nsub):
            V2=Vc[i]+(Vc[i+1]-Vc[i])*(k+1)/nsub; d=dt/nsub
            S.update(C.DmassUmass_INPUTS,m/V,U/m); P=S.p(); h=S.hmass(); s=S.smass()
            lift=min(1,max(0,(P-Pc-15e3)/40e3)); md=nozzle(P,h,s,Pc,Ap*.62*lift,1.,S)
            ml=nozzle(P,h,s,Pe,dr*H+2*10e-6*X[i],.45,S)
            md=min(md,.3*m/d); dm=(-md-ml+mend)*d; U+=-P*(V2-V)-(md+ml)*h*d+mend*hoil*d
            Wpv+=-(P-Pe)*(V2-V); m+=dm; V=V2; mdis+=md*d; Hd+=md*h*d; mleak+=ml*d
        Pl.append(P); x=X[i]; vx=(X[i+1]-X[i])/dt
        Fs=(P-Pe)*x*H; Ft=max(0,(Pc-.5*(P+Pe))*tv*H)+Fspr; Wv+=(.10*2*Fs*abs(vx)+.08*Ft*.25*w*Rr)*dt   # 베인 옆·끝 마찰 (롤러 미끄럼 25 %)
        Fg=(P-Pe)*H*2*Rr*math.sin(min(th[i],2*math.pi-1e-6)/2); So=mu*w/2/math.pi/(max(Fg,1)/(2*rs*(Lb[0]+Lb[1])))   
        Wb+=0
    T=2*math.pi/w; Fm=max(Pl)-Pe
    c=1e-3; pet=lambda r,L,cl,f:2*math.pi*mu*w*w*f*r**3*L/cl
    Wb=pet(rs,sum(Lb),10e-6,1.6)+pet(re,H,12e-6,1.6)*.8+2*math.pi*mu*(Rr**4-re**4)*(.15*w)**2/(2*de)*2+2*mu*math.pi*(re**4)*w*w/(2*60e-6)
    # 토출 뒤 틈 부피에 남은 가스 재팽창, 새어 든 냉매만큼 흡입 감소
    S.update(C.DmassUmass_INPUTS,max(m,1e-12)/V,U/m); mres=m; 
    mpc=max(0,mdis-mres-mend*T*1.0*.9)      # 재팽창분과 기름에 실려 도는 양을 뺌
    msuc=mpc-mleak*0 ; mflow=msuc*n
    WI=Wpv*n*1.0+(Pc-Pe)*0; Wi=max(WI,0); Wsh=Wi+Wv*n+Wb; Qe=mflow*(h1-h3); hd=h1+Wsh/mflow*.97
    Td=CP.PropsSI('T','P',Pc,'H',h1+.80*Wsh/mflow+0,'Propane')-K
    h2s=CP.PropsSI('H','P',Pc,'S',CP.PropsSI('S','T',Te+SH+K,'P',Pe,'Propane'),'Propane')
    return dict(H=H*1e3,Rr=Rr*1e3,re=re*1e3,mflow=mflow*1e3,Qe=Qe,Wind=Wi,Wvane=Wv*n,Wbrg=Wb,Wsh=Wsh,Tq=Wsh/w,eta_v=mflow/(rho1*Vd*n),eta_is=mflow*(h2s-h1)/Wsh,leak=mleak*n*1e3,Pmax=max(Pl)/1e5,Pc=Pc/1e5,Pe=Pe/1e5,qc=mflow*(h1-h3),h=(h1,h3),Fg=Fm*H*2*Rr)
def heat(r,eta): W=r['Wsh']/eta; return (r['Qe']+W)/W,(r['Qe'])/W,W
def job(a): 
    r=run(*a[:5]); return a,r
if __name__=='__main__':
    H=os.path.dirname(os.path.abspath(__file__)); o=os.path.join(H,'out'); os.makedirs(o,exist_ok=True)
    with Pool(4) as p:
        if sys.argv[1]=='sweep':
            J=[(b/2e3,e/1e3,45,15,62) for b in (34,36,38,40,42,44,46,48) for e in (2.6,3.0,3.4,3.8,4.2,4.6)]
            R=[(a,r) for a,r in p.map(job,J,chunksize=2) if r]; R.sort(key=lambda z:-z[1]['Qe']/z[1]['Wsh'])
            for a,r in R[:10]+R[-3:]: print('bore',a[0]*2e3,'e',a[1]*1e3,'H %.1f Rr %.1f Qe %.0f Wsh %.0f ev %.3f eis %.3f Wind %.0f vane %.0f brg %.0f Fg %.0f'%tuple(r[k] for k in('H','Rr','Qe','Wsh','eta_v','eta_is','Wind','Wvane','Wbrg','Fg')))
            json.dump([dict(bore=a[0]*2e3,e=a[1]*1e3,**{k:v for k,v in r.items() if k!='h'}) for a,r in R],open(o+'/sweep.json','w'),indent=0)
        else:
            Rc,e=float(sys.argv[2])/2e3,float(sys.argv[3])/1e3
            J=[(Rc,e,n,te,tc) for n in(25,45,49,56.3) for te,tc in((10,55),(15,62),(20,67))]; out=[]
            for a,r in p.map(job,J): print(a[2:],{k:round(v,3) for k,v in r.items() if k!='h'}); out.append(dict(n=a[2],Te=a[3],Tc=a[4],**{k:v for k,v in r.items() if k!='h'}))
            json.dump(out,open(o+'/map.json','w'),indent=0)
