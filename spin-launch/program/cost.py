"""원형 가속 발사 시스템 개략 비용 r1 (철심 레일, r0는 cost_r0.py) (백만 USD, 정확도는 자릿수 수준).
출처 표시: [S]=공개 수치, [A]=가정, [S+A]=공개 수치를 가정으로 환산. 실행: python3 cost.py -> cost.json"""
import json, math
EUR,CHF,KRW=1.10,1.15,1/1450.          # [A] 환율 가정 (USD/통화)
ring=2*math.pi*1.2; tunnel=ring+1.62+1.0  # 경사로 R 1.2 km, 썰매 제동 터널 1.0 km
big=4.6  # 큰 단면(안지름 6.2 m) 구간 km;   # km: 링 + 분기(직선, 비틀림, 경사로, 발사관) 1.45 km (accel 결과)
fcc=6000*CHF/97                         # [S] FCC 토목 약 60억 CHF / 97 km (안지름 5.5 m, 토지와 버력 처리 제외)
kr=3181600*KRW/46.4                     # [S] 평택~오송 2복선 3.1816조원 / 46.4 km (철도 전체 사업비)
rail_std=6.12e3*(ring-big)*1  # t: 0.4x2.0 m, 7,650 kg/m3
rail_t3=(rail_std+71000.,rail_std+27.5e3*big,rail_std+27.5e3*big)  # 저=얇은 레일 안(동역학 미검증), 중/고=검증한 두께 [r3/switch, r3/verify]
# 전기강판 $/kg. 0.35 mm는 공개값 1.1(10 SEK, 2021 논문)~4.4(상사 소매가)로 폭이 넓어 1.5/1.8/1.8을 가정 [S+A]
base35=(1.5,1.8,1.8)
mult=(1.0,1.7,4.0)                      # 저=0.35 mm, 중=0.20 mm(1.7배 [S]), 고=0.10 mm(지수 6~10 / 1.6~2.5에서 약 4배 [S+A])
proc=(.5,1.0,2.5)                       # [A] 타발, 적층, 접착 $/kg. 공개된 kg당 가공비를 찾지 못함
rail_kg=[b*m*1.05+p for b,m,p in zip(base35,mult,proc)]   # 손실 5% [A]
rail=[t*k/1e3 for t,k in zip(rail_t3,rail_kg)]    # M$
anchor=(50,140,350)                      # [A] 암반 앵커와 1 mm급 정렬. 레일이 자석 쪽(바깥)으로 5 MN/m 끌림
coil_kAm=1.85e6*2*(2*8.0+2*.57)/1e3     # 레이스트랙 2개: 직선 8 m 왕복 + 끝 0.57 m 두 곳
rebco=80.                               # [S] REBCO 약 80 $/kA-m (6 T, 4.2 K)
tape=coil_kAm*rebco*2/1e6               # 20 K, 8 T 성능 저하 2배 [A]
storage=176*1.0*0.125                    # [S+A] 94 MW를 1시간 배터리(94 MWh)로 감당, 125 $/kWh. 필요 에너지는 6.9 MWh
direct={ # 항목: (low, mid, high, 근거)
 '터널 토목(%.1f km)'%tunnel:(40*(tunnel+.5*big),fcc*(tunnel+.8*big),120*(tunnel+1.0*big),'[S+A] mid=FCC %.0f M$/km, 한국 철도 사업 %.0f M$/km 참고'%(fcc,kr)),
 '적층 전기강판 레일(8.9만~14.4만 t)':(*rail,'[S+A] %.1f / %.1f / %.1f $/kg (0.35 / 0.20 / 0.10 mm)'%tuple(rail_kg)),
 '레일 앵커와 정밀 설치':(*anchor,'[A]'),
 '분기 벽 코일 두 벌(4.6 km)과 제어':(40,100,250,'[A] 선례 없음'),
 '비상 레일(링 전체)과 비상 제동 저항':(25,60,150,'[A]'),
 '진공 용기, 펌프, 분기 고속 밸브':(65,120,240,'[A] 100 m3/s 배기, 고속 밸브 mid 10 포함'),
 '전력 저장, 변환기, 선형 모터(전기 176 MW)':(100,storage+122*150/80,480,'[S+A] 저장 %.0f M$ + 변환기/고정자 122 [A]'%storage),
 '경사로 말단, 발사관, 고속 셔터':(40,100,250,'[A]'),
 '썰매 2대(REBCO 코일, 전원 115 kW, 간격 제어)':(40,2*tape+60,190,'[S+A] 도체 1대 %.0f M$ + 구조, 전원, 간격 제어 [A]'%tape),
 '썰매 냉각 설비(지상)':(8,20,50,'[A] 링 전체 4.5 K 냉각은 없어짐'),
 '조립동, 관제, 안전, 전력 인입, 토지':(80,150,400,'[A]')}
dev=(.3,.5,.8); cont=(.2,.4,.6)         # [A] 개발비, 예비비 비율
ds=[sum(v[i] for v in direct.values()) for i in range(3)]
capex=[ds[i]*(1+dev[i])*(1+cont[i]) for i in range(3)]
rate=(.05,.07,.10); om=(.03,.05,.07); veh50=(1.0,2.5,5.0); life=30; PL=150; learn=.85  # [A] 전부 가정
def crf(r,n=life): return r*(1+r)**n/((1+r)**n-1)
def veh(i,N): return veh50[i]*(N/50)**(math.log(learn)/math.log(2))
def fixed(i,cap=True): return capex[i]*((crf(rate[i]) if cap else 0)+om[i])
def per(i,N,cap=True): return fixed(i,cap)/N+veh(i,N)      # M$/발사
electron=8.5e6/300; ride=7000.          # [S] 일렉트론 평균 계약가 850만$/최대 300 kg, SpaceX 합승 7,000 $/kg
def breakeven(i,p,cap=True):
    for N in range(1,20001):
        if per(i,N,cap)*1e6/PL<=p: return N
    return None
r0=json.load(open('cost_r0.json'))
out=dict(baseline='r3',r0_compare={k:r0[k] for k in ('direct_total','capex_total','usd_per_kg','breakeven_per_year')},rail_usd_per_kg=rail_kg,tunnel_km=tunnel,direct_MUSD={k:dict(low=v[0],mid=v[1],high=v[2],basis=v[3]) for k,v in direct.items()},
 direct_total=ds,capex_total=capex,vehicle_at_50=veh50,payload_kg=PL,
 usd_per_kg={str(N):dict(all=[per(i,N)*1e6/PL for i in range(3)],no_capital=[per(i,N,False)*1e6/PL for i in range(3)],vehicle_only=[veh(i,N)*1e6/PL for i in range(3)]) for N in (12,50,300)},
 benchmarks=dict(electron_usd_kg_full_load=electron,rideshare_usd_kg=ride),
 breakeven_per_year={n:dict(with_capital=[breakeven(i,p) for i in range(3)],no_capital=[breakeven(i,p,False) for i in range(3)]) for n,p in (('electron',electron),('rideshare',ride))},
 assumptions=dict(rate=rate,om=om,life=life,learning=learn,dev=dev,contingency=cont,fx=dict(EUR=EUR,CHF=CHF,KRW=KRW)))
json.dump(out,open('cost.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    for k,v in direct.items(): print(k,[round(x) for x in v[:3]],v[3])
    print('직접비',[round(x) for x in ds],'총 투자',[round(x) for x in capex])
    for N in (12,50,300): print(N,{k:[round(x) for x in v] for k,v in out['usd_per_kg'][str(N)].items()})
    print(out['breakeven_per_year'],'electron $/kg',round(electron))
