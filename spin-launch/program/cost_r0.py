"""원형 가속 발사 시스템 개략 비용 (백만 USD, 정확도는 자릿수 수준).
출처 표시: [S]=공개 수치, [A]=가정, [S+A]=공개 수치를 가정으로 환산. 실행: python3 cost.py -> cost_r0.json (r0 보존본)"""
import json, math
EUR,CHF,KRW=1.10,1.15,1/1450.          # [A] 환율 가정 (USD/통화)
INFL=1.5                                # [A] LHC(2009년 발표) -> 2026년 물가 환산
ring=2*math.pi*1.0; tunnel=ring+0.52+0.70   # km: 링 + 30도 곡선 경사로(1 km x 0.524 rad) + 직선 발사관/분기 [A]
fcc=6000*CHF/97                         # [S] FCC 토목 약 60억 CHF / 97 km (안지름 5.5 m, 토지와 버력 처리 제외)
kr=3181600*KRW/46.4                     # [S] 평택~오송 2복선 3.1816조원 / 46.4 km (터널 외 구간 포함한 철도 전체 사업비)
lhc_mag=1190*EUR*INFL/26.7              # [S+A] LHC 자석 약 11.9억 유로 / 26.7 km
At=4*1.7e6                              # 트랙 도체 총 암페어턴 (baseline)
At_lhc=4*80*11850                       # [A] LHC 쌍극자 단면 총 암페어턴: 구멍당 80턴, 2구멍 왕복 (기억에 의존, 재확인 필요)
trk_kAm=At*ring*1e3/1e3                 # kA-m
sled_kAm=1.7e6*4*8.0*1.25/1e3           # 끝부분 25% 추가 [A]
nbti=1.7                                # [S] NbTi 1.7 $/kA-m (6 T, 4.2 K)
rebco=80.                               # [S] REBCO 약 80 $/kA-m (6 T, 4.2 K)
trk=lhc_mag*ring*At/At_lhc
cryo=264*EUR*INFL/26.7*ring             # [S+A] LHC 저온 설비 약 2.6억 유로를 길이로 환산
storage=50*4*0.125                      # [S+A] 50 MW x 4 h x 125 $/kWh
direct={ # 항목: (low, mid, high, 근거)
 '터널 토목(%.1f km)'%tunnel:(40*tunnel,fcc*tunnel,120*tunnel,'[S+A] mid=FCC %.0f M$/km, 한국 철도 사업 %.0f M$/km 참고'%(fcc,kr)),
 '트랙 자석(NbTi 케이블, 냉각 용기, 지지)':(trk*.5,trk,trk*2,'[S+A] LHC 자석 단가를 암페어턴 비 %.2f로 환산. 도체 재료만은 약 %.0f M$'%(At/At_lhc,trk_kAm*nbti/1e6)),
 '저온 설비':(cryo,cryo*1.7,cryo*3.5,'[S+A] LHC 길이 환산. 매 발사 전류를 0에서 올리므로 교류 손실 몫을 mid 1.7배로 가정'),
 '진공 용기와 펌프':(60,110,220,'[A] 지름 3.5 m, 두께 20 mm 강관 약 1.3만 t 기준'),
 '분기 구간과 전류 전환 전원':(20,50,150,'[A] 선례 없음'),
 '전력 저장, 변환기, 선형 모터':(storage*1.5,storage+65,200,'[S+A] 저장 %.0f M$ + 변환기/고정자 65 [A]'%storage),
 '경사로 말단, 발사관, 고속 셔터':(40,100,250,'[A]'),
 '썰매 2대(REBCO)':(30,2*sled_kAm*rebco*2/1e6+40,150,'[S+A] 도체 1대 %.0f M$(20 K 성능 저하 2배 가정) + 제작 [A]'%(sled_kAm*rebco*2/1e6)),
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
out=dict(tunnel_km=tunnel,direct_MUSD={k:dict(low=v[0],mid=v[1],high=v[2],basis=v[3]) for k,v in direct.items()},
 direct_total=ds,capex_total=capex,vehicle_at_50=veh50,payload_kg=PL,
 usd_per_kg={str(N):dict(all=[per(i,N)*1e6/PL for i in range(3)],no_capital=[per(i,N,False)*1e6/PL for i in range(3)],vehicle_only=[veh(i,N)*1e6/PL for i in range(3)]) for N in (12,50,300)},
 benchmarks=dict(electron_usd_kg_full_load=electron,rideshare_usd_kg=ride),
 breakeven_per_year={n:dict(with_capital=[breakeven(i,p) for i in range(3)],no_capital=[breakeven(i,p,False) for i in range(3)]) for n,p in (('electron',electron),('rideshare',ride))},
 assumptions=dict(rate=rate,om=om,life=life,learning=learn,dev=dev,contingency=cont,fx=dict(EUR=EUR,CHF=CHF,KRW=KRW)))
json.dump(out,open('cost_r0.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    for k,v in direct.items(): print(k,[round(x) for x in v[:3]],v[3])
    print('직접비',[round(x) for x in ds],'총 투자',[round(x) for x in capex])
    for N in (12,50,300): print(N,{k:[round(x) for x in v] for k,v in out['usd_per_kg'][str(N)].items()})
    print(out['breakeven_per_year'],'electron $/kg',round(electron))
