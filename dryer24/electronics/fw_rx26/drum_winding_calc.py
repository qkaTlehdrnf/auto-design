import math
def th(Tf,air,T0,tau,Rth,mins,k20=1.512):
    C=tau*60/Rth;t=T0;pk=0
    for s in range(0,int(mins*60),10):
        a=T0+(air-T0)*(1-math.exp(-s/1800)) if air!=T0 else air
        k=k20*(1-.002*(t-20)); P=3*16.7*(1+.0039*(t-5))*(Tf(s/60)/k)**2+6
        t+=(P-(t-a)/Rth)/C*10; pk=max(pk,t)
    return pk
f=lambda m0,w,base,ro:(lambda t:(base*(10+max(0,w-1.7/60*max(0,t-10)))/16+ro*(10+max(0,w-1.7/60*max(0,t-10)))/16))
for tau,R in((25,1.3),(15,1.3),(40,1.6)):
    ref=th(lambda t:.79,60,60,tau,R,60)
    print('시간상수',tau,'정격 0.79·60분·60 °C: 모터 %.0f °C |'%ref,' '.join('%s %.0f'%(n,th(f(0,w,b,r),60,23,tau,R,240)) for n,w,b,r in(('본 .76',6,.76,0),('롤러 .005',6,.76,.033),('.0075',6,.76,.051),('.010',6,.76,.069),('시험 20kg 본',10,.76,0),('20kg 롤러 .010',10,.76,.069),('기대 .63',6,.63,0))),'연속 0.79: %.0f'%th(lambda t:.79,60,60,tau,R,400))
