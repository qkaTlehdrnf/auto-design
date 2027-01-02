import math
def run(Ilim,k20,T0=23,air=45,tau=25,Rth=1.3,w0=10.,scale=1.,mult=1.,show=0,rate=1.7,room=None):
    C=tau*60/Rth; th=T0; w=w0; m=(9,0); out=[]; hot=0
    for s in range(0,150*60,10):
        t=s/60; a=T0+(air-T0)*(1-math.exp(-t/30))
        pct=w/10*100; need=(1.68-(100-pct)*.0075)*mult; Tr=.76*mult*(10+w)/16
        k=k20*(1-.002*(th-20)); cap=k*Ilim/2**.5
        Rw=16.7*(1+.0039*(th+15-20))*scale; P=3*Rw*(Tr/k)**2+6
        th+=(P-(th-a)/Rth)/C*10; w-=max(0,rate*min(1,(t/20)))*10/3600
        out.append((cap/need-1,t,th,pct,cap,need))
    return out
for nm,I,k in(('13절 1.474, 1.7 A',1.7,1.474),('1.512 (±7.5 %), 1.7 A',1.7,1.512),('1.474, 1.8 A',1.8,1.474)):
    for tau,Rth,air,T0 in((25,1.3,45,23),(15,1.3,45,23),(40,1.6,45,23),(25,1.3,58,43)):
        o=run(I,k,T0=T0,air=air,tau=tau,Rth=Rth); b=min(o); print(nm,'시간상수',tau,'열저항',Rth,'방',T0,': 찬 %+.1f %%, 최악 %+.1f %% (%.0f분, 모터 %.0f °C, 함수율 %.0f %%), 가장 뜨거움 %.0f'%(o[0][0]*100,b[0]*100,b[1],b[2],b[3],max(x[2] for x in o)))
