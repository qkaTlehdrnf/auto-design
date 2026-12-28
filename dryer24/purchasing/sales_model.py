"""최적 판매조건 모델 (구매 부서, 2026-12-23). 추정치. 견적·시장조사 아님.
시장별: 기준 소매가(비슷한 시판품) -> 우리 소매가 P (그리드)
수요 Q = Q0 * (P/Pref)^-e  (Q0 = 새 브랜드가 기준가에서 얻을 수 있다고 본 연간 대수)
회사 순수입 = P/(1+VAT) * (1-유통마진) - 현지 물류·설치 - 보증 - 마케팅%
변동원가 = 제조 변동비 + 압축기 변형 + 해상 운임 + 관세(세관가 = 공장 출하가 * 관세율)
고정비(금형·인증·간접)는 시장과 무관 -> 판매 대수로 나눠 마지막에 뺌.
"""
import json, itertools, os
H = os.path.dirname(os.path.abspath(__file__))
FX = dict(USD=1.0, EUR=1.16, GBP=1.33, AUD=0.66, KRW=1/1340, CAD=0.72)
MFG_FULL = 406.3            # out/module_cost.json (한국, 정속, 변형 관리비 제외)
# 변동비: 간접 12 % 와 금형 상각(약 10 $), 인증(2.7 $)을 뺀 몫
MFG_VAR = MFG_FULL / 1.12 - 10.2 - 2.7
FIXED_YR = (MFG_FULL - MFG_VAR) * 30000   # 연 3만 대 기준 고정비 (간접+금형+인증)
VARIANT = dict(fixed=10.6, inverter=23.6)
M = {  # cur, Pref(현지 통화, 비슷한 시판품), VAT, 유통마진, 현지물류·설치 $, 보증 %, 마케팅 %, 운임 $, 관세, Q0, 전압
 'US':   dict(cur='USD', Pref=1399, vat=0.0,  mg=0.30, log=45, war=0.03, mkt=0.06, fr=70, duty=0.25, Q0=7000, v='115V60'),
 'CA':   dict(cur='CAD', Pref=1799, vat=0.0,  mg=0.30, log=50, war=0.03, mkt=0.06, fr=75, duty=0.0,  Q0=1500, v='115V60'),
 'KR':   dict(cur='KRW', Pref=1100000, vat=0.10, mg=0.20, log=25, war=0.02, mkt=0.08, fr=0,  duty=0.0,  Q0=6000, v='220V60'),
 'EU':   dict(cur='EUR', Pref=549, vat=0.20, mg=0.25, log=20, war=0.03, mkt=0.06, fr=42, duty=0.0,  Q0=15000, v='230V50'),
 'UK':   dict(cur='GBP', Pref=449, vat=0.20, mg=0.25, log=20, war=0.03, mkt=0.06, fr=45, duty=0.0,  Q0=5000, v='230V50'),
 'AU':   dict(cur='AUD', Pref=799, vat=0.10, mg=0.25, log=25, war=0.03, mkt=0.06, fr=40, duty=0.0,  Q0=3000, v='230V50'),
}
def unit(m, P, comp='fixed'):
    d = M[m]; Pu = P * FX[d['cur']]
    net = Pu / (1 + d['vat']) * (1 - d['mg'])
    net -= d['log'] + Pu / (1 + d['vat']) * (d['war'] + d['mkt'])
    fob = MFG_FULL * 1.10                    # 세관가: 공장 출하가 (원가 + 10 %)
    cost = MFG_VAR + VARIANT[comp] + d['fr'] + d['duty'] * fob
    return net, cost, net - cost
CAP = dict(US=100, CA=100, KR=80, EU=100, UK=100, AU=100)  # 기준가 대비 최고 % (브랜드·용량·등급 열세)
def best(m, e, comp='fixed'):
    d = M[m]; out = []
    for k in range(60, CAP[m] + 1):
        P = d['Pref'] * k / 100
        net, cost, c = unit(m, P, comp)
        Q = d['Q0'] * (k / 100) ** (-e)
        out.append((c * Q, P, Q, c, net))
    return max(out)
if __name__ == '__main__':
    res = {}
    for e in (3, 4, 6):  # 가격 탄력성 (새 브랜드 가전 3~6 가정, 기준 4)
        for comp in ('fixed', 'inverter'):
            rows = {}
            for m in M:
                prof, P, Q, c, net = best(m, e, comp)
                rows[m] = dict(price=round(P), price_usd=round(P*FX[M[m]['cur']]), pct_ref=round(P/M[m]['Pref']*100), units=round(Q), contrib_unit=round(c,1), contrib=round(prof))
            # 이익 나는 시장만, 용량 3만 대
            pos = {m: r for m, r in rows.items() if r['contrib_unit'] > 0}
            tot_u = sum(r['units'] for r in pos.values()); tot_c = sum(r['contrib'] for r in pos.values())
            fixed = FIXED_YR
            res[f'e{e}_{comp}'] = dict(markets=rows, sell=list(pos), units=tot_u, contrib=tot_c, fixed=round(fixed), profit=round(tot_c-fixed))
    # 기준가에서 대당 공헌이익 (가격 그대로 따라갈 때)
    parity = {m: [round(x,1) for x in unit(m, M[m]['Pref'])] for m in M}
    out = dict(assump=dict(MFG_FULL=MFG_FULL, MFG_VAR=round(MFG_VAR,1), FIXED_YR=round(FIXED_YR), FX=FX), parity_net_cost_contrib=parity, results=res)
    os.makedirs(os.path.join(H,'out'), exist_ok=True)
    json.dump(out, open(os.path.join(H,'out','sales.json'),'w'), indent=1, ensure_ascii=False)
    print(json.dumps(parity, ensure_ascii=False))
    for k, v in res.items():
        print(k, v['sell'], v['units'], v['contrib'], v['profit'])
        for m, r in v['markets'].items(): print('   ', m, r)
