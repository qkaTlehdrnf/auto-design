"""여섯 시장의 시장별 목표 원가 (마케팅 12-27). 실행: python3 -B world_target.py
우리 손에 오는 돈 = 소매가 - 부가세 - 유통 몫 - 판촉 - 배송·설치 - 보증 - 운임 - 관세 - 북미 전용 부품.
이것이 곧 '원가가 이보다 낮아야 이익' 인 목표 원가. 비교 원가: 연 3만 대 전부 포함, 1만 4,800대 전부 포함, 부품·재료만.
경쟁값은 market_peers.json 에서 읽은 24인치 폭 제품. 유통 마진·판촉·운임·관세·물량은 가정.
직접 = 온라인 직접 판매 가정: 수수료 10 %, 배송·설치 추가 DELIV, 반품 충당 소매가 3 %, 보증은 우리가 부담 (수리망 고정비는 안 넣음)."""
import json, os
import target_pnl3 as x
t, v, p = x.t, x.v, x.p
s = p.s
VAR = v.VAR
FULL14 = v.full(14800); FULL30 = v.FULL30
PEER = dict(US=(1169, 1699), CA=(780, 1195), KR=(580000, 1060200), AU=(1352, 1791), EU=(380, 850), UK=(499, 799))   # 10 kg (북미는 24인치 전부) 최저~최고; 호주는 이름 있는 상표
MID = dict(US=1549, CA=853, KR=820000, AU=1119, EU=524, UK=749)
FIGHT = dict(US=1399, CA=1195, KR=820000, AU=1119, EU=524, UK=679)   # 겨룰 값: 같은 급 10 kg 의 중간값, 캐나다는 LG 값, 미국·영국은 우리 제안가 (중간값보다 낮음)
DELIV = dict(US=100, CA=100, KR=25, AU=70, EU=60, UK=60)
def recv(m, P): 
    p.VAR, p.FULL = VAR, VAR + 70
    return p.unit(m, P) + VAR
def direct(m, P, ad=None, var0=None):
    b = x.BASE[m]; pu = P * s.FX[b['cur']]; net = pu / (1 + b['vat'])
    var = 11.5 * 1.25 if m == 'US' else 11.5 if m == 'CA' else 0
    return net * (1 - .10 - .03 - (b['mkt'] if ad is None else ad)) - DELIV[m] - v.WARRANTY[m] - b['fr'] - b['duty'] * ((var0 or VAR) + 70) * 1.1 - var
def year(kind, price, cut=0, k=1.0, ad=None):
    """연 손익 만 $. kind: 매장(유통) / 직접(온라인). 직접이면 유럽·영국·호주 수리망 연 20만 $ 를 더함 (서비스 어림 EU 8, UK 6, AU 6)."""
    q = {m: n * k for m, n in t.Q['보통'].items()}; n = sum(q.values()); c = 0
    for m in q:
        r = direct(m, price[m], ad, VAR - cut) if kind == '직접' else recv(m, price[m]) + (cut * 1.1 * .25 if m == 'US' else 0)
        c += (r - (VAR - cut)) * q[m]
    fix = v.fix_yr(n) + (200000 if kind == '직접' else 0)
    return round((c - fix) / 1e4)
if __name__ == '__main__':
    print('연 손익 만$: 방식 값 물량배수 (절감0, 절감53.6)')
    for kind, ad in (('매장', None), ('직접', None), ('직접', .12), ('직접', .15)):
        for nm, pr in (('우리값', t.PRICE), ('경쟁중간값', MID)):
            print(kind, '판촉', ad or '기본', nm, {k: (year(kind, pr, 0, k, ad), year(kind, pr, 53.6, k, ad)) for k in (.6, 1.0, 1.5, 2.03)})
    print('직접 12% 대당 (우리값, 중간값) 절감0:', {m: (round(direct(m, t.PRICE[m], .12)-VAR), round(direct(m, MID[m], .12)-VAR)) for m in MID})
    print('VAR %.0f FULL30 %.0f FULL14 %.0f' % (VAR, FULL30, FULL14))
    out = {}
    for m in t.PRICE:
        r = {k: (P, round(recv(m, P)), round(direct(m, P))) for k, P in (('우리', t.PRICE[m]), ('최저', PEER[m][0]), ('중간', MID[m]), ('최고', PEER[m][1]))}
        out[m] = r; print(m, r)
    json.dump(dict(VAR=round(VAR,1), FULL30=round(FULL30,1), FULL14=round(FULL14,1), 시장=out), open('world_target.json','w'), ensure_ascii=False, indent=1)
    print('겨룰 값에서 목표 원가 (매장, 직접 판촉 12 %):', {m: (FIGHT[m], round(recv(m, FIGHT[m])), round(direct(m, FIGHT[m], .12))) for m in FIGHT})
    for kind, ad in (('매장', None), ('직접', .12)):
        for c in (0, 53.6, 120, 155): print('겨룰 값', kind, '절감', c, {k: year(kind, FIGHT, c, k, ad) for k in (.6, 1.0, 1.5, 2.03)})
