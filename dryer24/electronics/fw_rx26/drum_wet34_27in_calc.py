# 27인치 17+17 kg: 24인치 drum_wet20_calc.py 의 꼴 그대로, 필요 토크 2.84 (성능), 물 17 kg. 마르는 속도와 모터 열은 어림. 저항 11.6 Ω 는 24인치 모터의 Kt/√R 를 크기로 늘린 가정
import math
def run(I,k20,tau,Rth,rate,R=11.6,air=45,T0=23,need0=2.84,ml=17.,Trun=1.42):
    C=tau*60/Rth; th=T0; w=ml; best=(9,)
    for s in range(0,300*60,10):
        t=s/60; a=T0+(air-T0)*(1-math.exp(-t/30)); pct=w/ml
        need=need0*(1-(1-pct)*.75/1.68); Tr=Trun*(ml+w)/27.
        k=k20*(1-.002*(th-20)); P=3*R*(1+.0039*(th-5))*(Tr/k)**2+8
        best=min(best,(k*I/2**.5/need,t,th,pct)); th+=(P-(th-a)/Rth)/C*10; w-=rate*min(1,t/20)*10/3600
        if w<0: break
    return best
if __name__=='__main__':
    for I in (2.45,2.6,2.65,2.7):
        for rate in (2.0,2.6):
            L=[run(I,1.65/.88,a,b,rate) for a,b in((15,.9),(25,.9),(40,1.1))]
            hi=1.65/.88/.925*1.075
            print(I,rate,' '.join('%+.1f%% (%.0f분 %.0f°C)'%((x[0]*.97-.03-1)*100,x[1],x[2]) for x in L),'벨트 %.0f'%(hi*I/2**.5*121))
    print('네오디뮴 (-0.12 %/K, 20 °C 아래 끝 1.78)')
    src=open(__file__).read().split("if __name__")[0].replace('.002*','.0012*'); g={}; exec(src,g)
    for I in (2.45,2.5,2.55,2.6):
        L=[g['run'](I,1.78,a,b,2.0) for a,b in((15,.9),(25,.9),(40,1.1))]; hi=1.78/.925*1.075
        print(I,' '.join('%+.1f%%'%((x[0]*.97-.03-1)*100) for x in L),'벨트 %.0f'%(hi*I/2**.5*121))
