"""무선 스틱 청소기 VS1 크기 계산: 공기 길, 팬(평균선), 배터리, 운전 시간, 원가 계단. python3 vcalc.py -> vcalc.json
값 표시: [계산] 식, [가정] 근거 없는 어림 (CFD·시제품에서 확인)."""
import math, json, os
H=os.path.dirname(os.path.abspath(__file__)); rho=1.18
S=dict(n_cell=6, Ah=4.0, Vnom=3.6, DCIR=0.015, usable=0.95,      # 21700 40T 급, DCIR 가정
       eta_motor=0.90, eta_inv=0.96, aux=4.0,                     # 가정
       fan_D2=0.040, fan_b2=0.0040, fan_D1s=0.0235, fan_D1h=0.010, beta2=40, beta1=32, Z=9, rpm=92000,
       Qd=0.014, rpm_max=95000, fan_kp=0.94, fan_ke=0.917, k_int=3200/0.015**2, k_wand_head=2600/0.015**2)            # 내부 손실 (CFD로 바꿈), 봉+바닥헤드 손실 (가정)
try: S.update(json.load(open(os.path.join(H,'cfd_feedback.json'))))
except FileNotFoundError: pass
def fan(Q,rpm):
    w=rpm*2*math.pi/60; r2=S['fan_D2']/2; u2=w*r2; A2=math.pi*S['fan_D2']*S['fan_b2']*0.92
    cm2=Q/A2; b2=math.radians(S['beta2']); sl=1-math.sqrt(math.sin(b2))/S['Z']**0.7
    cu2=sl*u2-cm2/math.tan(b2); dh=u2*cu2
    A1=math.pi/4*(S['fan_D1s']**2-S['fan_D1h']**2); c1=Q/A1; um=w*math.sqrt((S['fan_D1s']**2+S['fan_D1h']**2)/8)
    w1=math.hypot(um,c1); inc=(um-c1/math.tan(math.radians(S['beta1'])))
    w2=math.hypot(cm2,u2-cu2); c2=math.hypot(cm2,cu2)
    loss=0.8*inc*inc/2+0.28*((w1+w2)/2)**2/2+0.55*c2*c2/2       # 입사, 마찰, 디퓨저+출구; 계수는 JAFM Ø44·70,000 rpm·18.6 L/s 효율 0.696 에 맞춤
    disk=0.035*u2**2*0.018/max(Q,1e-4)*0.1+0.35*u2**2*max(0,1-Q/S['Qd'])**2   # 원판 마찰, 낮은 풍량 재순환 [가정]
    # CFD (13 L/s, 88,000 rpm) 로 맞춤: 압력 19.26/19.67, 효율 0.698/0.723; 여기에 날개 끝 틈 0.25 몫 압력 -4 %, 효율 -3.5점 [가정] 을 더 깎음
    dp=rho*(dh-loss)*S['fan_kp']; eta=(dh-loss)/(dh*1.04+disk)*S['fan_ke']
    return dp, eta, dp*Q/max(eta,1e-3), c1/343, u2
def point(Q,rpm): 
    dp,eta,Psh,_,_=fan(Q,rpm); return dp,eta,Psh/(S['eta_motor']*S['eta_inv'])
def rpm_for(Pbat_fan,Q):
    lo,hi=10000,160000
    for _ in range(60):
        m=(lo+hi)/2
        if point(Q,m)[2]>Pbat_fan: hi=m
        else: lo=m
    return m
def airwatt(Pfan):
    best=(0,)
    for i in range(20,300):
        Q=i*1e-4; r=min(rpm_for(Pfan,Q),S['rpm_max']); dp,eta,P=point(Q,r); a=(dp-S['k_int']*Q*Q)*Q
        if a>best[0]: best=(a,Q*1e3,dp,(dp-S['k_int']*Q*Q),r,eta,P)
    return best
def floor(Pfan):
    k=S['k_int']+S['k_wand_head']; lo,hi=1e-3,0.05
    for _ in range(60):
        Q=(lo+hi)/2; r=min(rpm_for(Pfan,Q),S['rpm_max']); dp=point(Q,r)[0]
        if dp>k*Q*Q: lo=Q
        else: hi=Q
    return Q*1e3,(dp-S['k_int']*Q*Q)/1e3,r
def runtime(P):
    E=S['n_cell']*S['Ah']*S['Vnom']; R=S['n_cell']*S['DCIR']+0.008; V=S['n_cell']*S['Vnom']; I=P/V
    for _ in range(20): I=P/(V-I*R)
    loss=I*I*R; return E*S['usable']*60/(P+loss), I, loss
modes={'에코':(50,10),'표준':(85,14),'최대':(275,26)}   # 10판: 15분 (마케팅 8절)
out=dict(S=S,배터리_Wh=S['n_cell']*S['Ah']*S['Vnom'])
for m,(pf,ph) in modes.items():
    P=pf+ph+S['aux']; t,I,l=runtime(P); a=airwatt(pf); f=floor(pf)
    out[m]=dict(배터리출력W=P,팬W=pf,브러시W=ph,운전분=round(t,1),전류A=round(I,1),팩발열W=round(l,1),흡입일률AW=round(a[0]),그때풍량Ls=round(a[1],1),본체입구진공kPa=round(a[3]/1e3,1),팬압kPa=round(a[2]/1e3,1),rpm=round(a[4]),팬효율=round(a[5],3),바닥풍량Ls=round(f[0],1))
# 원가 [전부 구매 어림, 견적 아님] $/대, 연 12만 대 가정
BOM={'셀 21700 4.0Ah x6':11.4,'보호회로·팩 하우징·단자':5.2,'흡입 모터+인버터 (알루미늄 5축 가공 날개 포함)':15.0,'브러시 모터+감속':4.6,'브러시 롤':2.8,'사출 부품 (투명통 포함)':10.5,'HEPA 배기 필터':2.4,'앞 필터 통':1.0,'봉 (알루미늄)+배선':3.4,'화면·제어 기판':3.6,'충전기 28 W':3.4,'벽걸이 거치대':0.9,'부속 도구 2':2.2,'나사·고무 실·금속망':2.3,'포장·설명서':3.0,'조립·시험 인건비 (한국 24분)':9.0}
# ga (일반관리 400만 $/년) 은 항목을 세어 만든 값이 아니라 설계가 통째로 둔 어림 (근거 없음). 마케팅 둘째 가정은 다섯 제품이 나눈 80만. 손익 최신은 marketing/pnl_review.py, 원가는 purchasing/cost_vs1_0101.md 를 볼 것
var=sum(BOM.values()); tool=1.9e6; rd=3.0e6; cert=0.35e6; ga=4.0e6; VOL=dict(낮음=40000,보통=80000,높음=120000); vol=VOL['보통']
fx=lambda v:(tool/4+rd/4+cert/3+ga)/v
fixed=fx(vol)
FX=dict(USD=1.0,EUR=1.16,GBP=1.33,AUD=0.66,KRW=1/1340,CAD=0.72)
M=dict(미국=('USD',399,0,.30,7,.03,.10,2.0,.125,.35),캐나다=('CAD',529,0,.30,9,.03,.10,2.2,0,.05),한국=('KRW',549000,.10,.25,4,.02,.10,0,0,.15),호주=('AUD',629,.10,.28,8,.03,.10,2.4,0,.07),유럽=('EUR',399,.20,.28,6,.03,.10,2.2,0,.28),영국=('GBP',349,.20,.28,6,.03,.10,2.3,0,.10))
T={}
for c,(cur,P,vat,mg,log,war,mkt,fr,duty,sh) in M.items():
    pu=P*FX[cur]; net=pu/(1+vat); d=duty*(var*1.15)
    r=dict(소매가=pu,부가세=-(pu-net),유통=-net*mg,판촉=-net*mkt,배송=-log,반품=-net*.05,보증=-net*war,운임=-fr,관세=-d); hand=sum(r.values()); r['손에 오는 돈']=hand; r['변동원가']=-var; r['고정비']=-fixed; r['대당 손익']=hand-var-fixed; r['몫']=sh
    T[c]={k:round(v,2) for k,v in r.items()}
out['BOM']=BOM; out['변동원가']=round(var,1); out['고정비_대당']=round(fixed,1); out['계단표']=T; out['연손익_만달러']=round(sum(t['대당 손익']*t['몫'] for t in T.values())*vol/1e4)
out['연손익_물량별_만달러']={k:round(sum((t['대당 손익']+fixed-fx(v))*t['몫'] for t in T.values())*v/1e4) for k,v in VOL.items()}
if __name__=='__main__':
    json.dump(out,open(os.path.join(H,'vcalc.json'),'w'),ensure_ascii=False,indent=1)
    for m in modes: print(m,out[m])
    dp=[round(x,3) for x in fan(0.014,92000)]; print('fan@14L/s 92k',dp)
    print('var',out['변동원가'],'fix',out['고정비_대당'],{c:(round(t['소매가']),t['손에 오는 돈'],t['대당 손익']) for c,t in T.items()},out['연손익_물량별_만달러'])
