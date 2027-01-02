"""r5 경제성. 투자비는 r4/size_cu40.py 의 cost(R 3200 m, 이동 질량), 발사체 값은 본체 무게로 아래에서부터 쌓음. 백만 달러, 자릿수 수준.
[S] 공개 값, [A] 가정. 실행: cd r4 && python3 ../program/cost_r5.py"""
import sys,json,math;sys.path.insert(0,'.')
import size_cu40 as s
M=float(sys.argv[1]) if len(sys.argv)>1 else 13790.
cap=[c*1.0 for c in s.cost(3200,M)]
rail=(5,20,60);cap=[c+r for c,r in zip(cap,rail)]                   # [A] 이송 구간 움직이는 비상 레일 (구동 92벌)
rate=(.05,.07,.10);om=(.03,.05,.07);life=30                          # [A] program/cost.py 와 같음
crf=lambda r:r*(1+r)**life/((1+r)**life-1);fix=[c*(crf(r)+o) for c,r,o in zip(cap,rate,om)];fom=[c*o for c,o in zip(cap,om)]
# 발사체 한 대 (연 50발 기준). 무게 [kg]: r5 본체 (15% 늘 여유 포함)
kg=dict(복합재구조=424+106+76-110-70,금속보스고리=70,추진제=4225,엔진부품=110,꼬리치마=170)
usd=dict(복합재구조=(400,1000,2500),금속보스고리=(200,500,1200),추진제=(20,50,120),엔진부품=(1500,4000,9000),꼬리치마=(200,600,1500))  # [A] $/kg, 공개 견적 없음
avion=(.25,.8,2.0);ops=(.25,.7,1.5);test=1.15                          # [A] 전자 장치(140 g 견딤), 발사 운영과 보험
parts=[{k:kg[k]*usd[k][i]/1e6 for k in kg}|dict(전자장치=avion[i],발사운영=ops[i]) for i in range(3)];veh50=[sum(p.values())*test for p in parts]
lr=math.log(.85)/math.log(2);veh=lambda i,N:veh50[i]*(N/50)**lr
PL=150.6;ELEC=8.7;RIDE=.35+.007*(PL-50)   # [S] 일렉트론 2026년 1~9월 평균 계약가 870만$, 합승 35만$/50 kg + 7,000$/kg (2026-02)
per=lambda i,N,c=True:(fix[i] if c else fom[i])/N+veh(i,N)
def be(i,p,c=True):
    for N in range(1,20001):
        if per(i,N,c)<=p:return N
o=dict(moving_kg=M,capex=cap,annual_fixed=fix,annual_om=fom,vehicle_at_50=veh50,vehicle_parts_mid=parts[1],payload_kg=PL,price_electron=ELEC,price_rideshare_same_mass=RIDE,
 per_launch={N:[round(per(i,N),2) for i in range(3)] for N in(26,50,100,300,1000)},per_launch_no_capital={N:[round(per(i,N,False),2) for i in range(3)] for N in(26,50,100,300,1000)},
 breakeven_per_year=dict(electron=[be(i,ELEC) for i in range(3)],electron_no_capital=[be(i,ELEC,False) for i in range(3)],rideshare=[be(i,RIDE) for i in range(3)],rideshare_no_capital=[be(i,RIDE,False) for i in range(3)]))
# 투자비가 얼마여야 연 100발에서 일렉트론 값과 같아지나 (중간 가정)
o['capex_needed_mid']={N:round((ELEC-veh(1,N))*N/(crf(rate[1])+om[1]),0) for N in(26,50,100,300)}
json.dump(o,open('../program/cost_r5.json','w'),ensure_ascii=False,indent=1)
for k,v in o.items():print(k,v)
