"""안전 시험 빨래에서 모터가 데워지는 것과 빨래가 마르는 것의 경주: 전장 drum_wet34_27in_calc.py 의 모터 식 그대로, 마르는 시각만 모의 (perf/run23) 값으로.
모의의 Xm 은 완전 건조 기준 → 표준 상태 기준 함수율로 바꿈 (시작 112.7 % = 표준 100 %)"""
import json,math,os
H=os.path.dirname(os.path.abspath(__file__))+"/../perf/"
def load(i):
    d=json.load(open(H+f"run23_{i}.json")); z=(1+float(d["log"][0]["Xm"]))/2
    return d["name"],[(float(e["t"]),(1+float(e["Xm"]))/z-1) for e in d["log"]]
def run(X,ml,I,k20,tau,Rth,R=11.6,kt=.002,air=45,T0=23,Trun=1.42,wk=None):
    C=tau*60/Rth; th=T0; best=(9,); j=0; x=1.
    for s in range(0,int(X[-1][0]*60),10):
        t=s/60
        while j<len(X) and X[j][0]<=t: x=min(1,X[j][1]); j+=1
        need=2.84*ml/17*(1-(1-x)*.75/1.68); a=T0+(air-T0)*(1-math.exp(-t/30)); Tr=Trun*ml*(1+x)/27
        k=k20*(1-kt*(th-20)); P=3*R*(1+.0039*(th-5))*(Tr/k)**2+8
        best=min(best,(k*I/2**.5/need,t,th,x)); th+=(P-(th-a)/Rth)/C*10
    return best
for i,ml in((0,17.),(1,17.),(2,15.)):
    n,X=load(i); print(n,{f:next((t for t,x in X if x<=f),None) for f in(.95,.9,.85,.8,.7,.6,.5)})
    for I in((2.65,2.7,2.75,2.8) if i==0 else (2.65,)):
        q=[run(X,ml,I,1.65/.88,a,b) for a,b in((15,.9),(25,.9),(40,1.1))]
        print("  ",I,"A: 가속·읽기 (3+3 %) 를 뺀 여유"," / ".join("%+.1f %% (%.0f분, %.0f °C, %.0f %%)"%((v[0]*.97-.03-1)*100,v[1],v[2],v[3]*100) for v in q))
    if i==0:
        for Trun in(1.32,1.2): print("   2.65 A, 도는 토크",Trun," / ".join("%+.1f %%"%((run(X,ml,2.65,1.65/.88,a,b,Trun=Trun)[0]*.97-.03-1)*100) for a,b in((15,.9),(25,.9),(40,1.1))))
