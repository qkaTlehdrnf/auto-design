"""27인치 송풍기와 공기 길: 24인치 hp10/perf_air.py 의 손실 식과 팬 곡선을 그대로 쓰고 27인치 CAD 치수만 바꿈.
python3 fan27.py -> fan27.json, fan27.csv (곡선). 어림이며 공급사 곡선·CFD·실측 없음.
날개 폭: 24인치 75.5 -> 105.5 mm. 팬 곡선은 폭 75.5 기준이라 풍량을 폭 비로 나눠 읽음. 좋은 쪽 = 폭이 늘어난 만큼 (1.40), 나쁜 쪽 = 절반만 (1.20)."""
import sys,math,json,csv,os
sys.dont_write_bytecode=True; sys.path.insert(0,"/mnt/project-files/dryer24/hp10")
import perf_air as P
H=os.path.dirname(os.path.realpath(__file__)) if "__file__" in globals() else "."
dyn=P.dyn; MOT=.78; THR,RIS=66,163   # 2027-01-01 넓힌 목·세움관 (앞: 42, 139)
CAP=2760; QSET=340.   # 전장 8-1절 상한, 성능 21:42 UTC 풍량
def coil(rows,pitch,depth,fin,Lf,Q,wet,Dc=5.22e-3,tf=.11e-3):
    """perf_air.coil_dp 와 같은 식. 단 그쪽은 관을 Ø7.2 로 고정해 두어 Ø5 관 (깃 포함 5.22) 으로 바로잡음"""
    Fp,Pt,Pl=fin*1e-3,pitch*1e-3,depth/rows*1e-3; face=Lf*1e-3*.150
    sg=(Pt-Dc)*(Fp-tf)/(Pt*Fp); v=Q/face/sg; Re=P.RHO*v*Dc/P.MU
    f=P.wang_f(Re,Fp,Dc,rows,Pl,Pt)
    A=2*(Pt*Pl*rows-math.pi*Dc**2/4*rows)/Fp+math.pi*Dc*(1-tf/Fp)*rows
    return f*A/((Pt-Dc)*(1-tf/Fp))*dyn(v)*(1.4 if wet else 1.)
def system(Q,lint=0.,sponge=0.,laundry=True,extra=0.):
    e=P.system(Q,lint=lint,sponge_clog=sponge,laundry=laundry); k=list(e); o={}
    o["드럼 뒷판 구멍 Ø6 x 1182"]=dyn(Q/(1182*math.pi*.003**2)/.62)
    o["뒤 칸막이 구멍 Ø62 x 12"]=dyn(Q/(12*math.pi*.031**2)/.62)
    o["환형 플레넘"]=e[k[2]]
    o["세움관 %d x 49"%RIS]=e[k[3]]*(139/RIS)**2
    o["송풍기 출구 깊이 110 -> 49 줄어듦 (24인치 식에는 없음)"]=.5*(1-RIS*49/((THR+80.)*110))*dyn(Q/(RIS*.049e-3))
    K=lambda a,b:(1-a/b)**2/a**2; o["팬 목 %d x 110"%THR]=e[k[4]]*(80/110.)**2*K(THR,THR+80.)/K(42.,122.)
    o["빨래"]=45. if laundry else 10.
    o["보풀 필터 (폭 320)"]=e[k[6]]*((2*.29*.07+.29*.02)/(2*.32*.07+.32*.02))**2
    o["보풀 하우징 꺾임 (폭 330)"]=e[k[7]]*(295/325.)**2
    o["모듈 입구 (폭 310)"]=e[k[8]]*(280/310.)**2
    A=.298*.193*(1-sponge); o["바닥 스펀지"]=3.2e3*.01*(Q/A)+4*dyn(Q/A)
    o["증발기 (젖음)"]=coil(3,150/11.,58.6,2.54,286.,Q,True)
    o["응축기 핀 1.5"]=coil(5,150/7.,96.,1.5,286.,Q,False)
    o["흡입구 Ø118"]=e[k[12]]
    if extra: o["보풀 낀 핀"]=extra*(Q/(354/3600.))**1.5
    return o
def fan(Q,rpm,w):
    dp,phi,psi=P.fan_dp(Q/w,rpm); return dp,P.fan_eff(phi),phi
def need(Q,**k): return sum(system(Q,**k).values())
def rpm_at(Q,w,**k):
    d=need(Q,**k); lo,hi=500,7000
    for _ in range(50):
        m=(lo+hi)/2
        if fan(Q,m,w)[0]<d: lo=m
        else: hi=m
    return hi
def q_at(rpm,w,**k):
    lo,hi=.004,.2
    for _ in range(50):
        m=(lo+hi)/2
        if fan(m,rpm,w)[0]>need(m,**k): lo=m
        else: hi=m
    return lo
def pt(Q,rpm,w,**k):
    dp,eta,phi=fan(Q,rpm,w); s=Q*dp/eta
    return dict(Q_m3h=round(Q*3600),rpm=round(rpm),dp_Pa=round(dp),phi=round(phi,3),eta=round(eta,2),shaft_W=round(s),elec_W=round(s/MOT))
CASES=(("깨끗",{}),("빈 드럼, 깨끗",dict(laundry=False)),("보풀 50 %",dict(lint=.5)),("보풀 60 %",dict(lint=.6)),("보풀 65 %",dict(lint=.65)),("보풀 70 %",dict(lint=.7)),("보풀 75 %",dict(lint=.75)),("보풀 80 %",dict(lint=.8)),("보풀 80 % + 핀 보풀",dict(lint=.8,extra=30.)),("보풀 80 % + 스펀지 50 %",dict(lint=.8,sponge=.5)),("보풀 90 %",dict(lint=.9)),("보풀 95 %",dict(lint=.95)))
W=(("좋은 쪽 (폭 1.40)",105.5/75.5),("나쁜 쪽 (폭 1.20)",1+.5*(105.5/75.5-1)))
if __name__=="__main__":
    Q=QSET/3600.; R=dict(elements={k:round(v,1) for k,v in system(Q).items()},total=round(need(Q)),const_flow={},fixed_rpm={})
    for wn,w in W:
        R["const_flow"][wn]={n:pt(Q,rpm_at(Q,w,**k),w,**k) for n,k in CASES}
        r0=rpm_at(Q,w); R["fixed_rpm"][wn]={n:pt(q_at(r0,w,**k),r0,w) for n,k in CASES}
        R.setdefault("cap",{})[wn]={n:pt(q_at(min(CAP,rpm_at(Q,w,**k)),w,**k),min(CAP,rpm_at(Q,w,**k)),w) for n,k in CASES}
    json.dump(R,open(H+"/fan27.json","w"),ensure_ascii=False,indent=1)
    with open(H+"/fan27.csv","w",newline="") as f:
        c=csv.writer(f); c.writerow(["줄","폭 가정","rpm","Q_m3h","dP_Pa","축_W","입력_W"])
        for wn,w in W:
            for rpm in range(1600,4001,200):
                for q in range(0,501,25):
                    dp,eta,phi=fan(max(q,1)/3600.,rpm,w)
                    if dp>0: c.writerow(["팬",wn,rpm,q,round(dp),*( [round(q/3600*dp/eta),round(q/3600*dp/eta/MOT)] if phi>.05 else ["",""])])
        for n,k in CASES:
            for q in range(25,501,25): c.writerow(["공기 길 "+n,"","",q,round(need(q/3600.,**k)),"",""])
    print(json.dumps(R,ensure_ascii=False,indent=0).replace("\n"," ").replace("} ,","},\n").replace("}, ","},\n"))
