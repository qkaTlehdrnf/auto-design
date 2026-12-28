"""전 세계 동시 출시 시나리오 (구매, 2026-12-26). 마케팅 제안가, 물량 = Q0*(P/시판 기준가)^-e. 추정치.
실행: python3 -B global_scn.py"""
import json, os, sales_model as s
H = os.path.dirname(os.path.abspath(__file__))
PRICE = dict(US=1399, CA=1195, AU=1119, KR=820000, EU=524, UK=679)   # 12-26 17:42 마케팅 기준: 확인한 판매가 (10 kg 같은 급). 예전 제안가 CA 1299 AU 1249 KR 94.9만 EU 779
SHELF = dict(US=1399, CA=1195, AU=1119, KR=820000, EU=524, UK=679)   # 12-26 17:42 마케팅 10 kg 같은 급 기준가로 통일 (예전 EU 374·UK 449 는 7~8 kg 값)        # 비교 시판가 중간 (AU: Haier 999 ~ Westinghouse 1,449)
EU_CERT = 0   # 12-26: EU·호주 인증은 module_cost extras 로 옮김
def run(full, e, lift=1.0):
    s.MFG_FULL = full
    s.MFG_VAR = full / 1.12 - 13.7 - 2.3 - 0.93   # 금형 상각·인증 빼기 (12-26 금형 약 238만 $ / 15만 대)
    fixed = (full - s.MFG_VAR) * 30000 + EU_CERT
    rows = {}; tc = tu = 0
    for m, P in PRICE.items():
        s.M[m]['Pref'] = SHELF[m]
        q = s.M[m]['Q0'] * (P / SHELF[m]) ** (-e) * lift
        s.VARIANT['inverter'] = 0.0
        c = s.unit(m, P, 'inverter')[2] - (11.5 * 1.25 if m == 'US' else 11.5 if m == 'CA' else 0)   # 북미 화재 봉쇄 변형 (+관세)
        rows[m] = dict(price=P, units=round(q), contrib_unit=round(c, 1), contrib=round(c * q))
        tc += c * q; tu += q
    return dict(full=full, e=e, lift=lift, markets=rows, units=round(tu), contrib=round(tc), fixed=round(fixed), profit=round(tc - fixed))
if __name__ == '__main__':
    res = [run(f, e, l) for f in (486.3, 422.0) for e in (3, 4, 6) for l in (1.0, 1.15)]
    json.dump(res, open(os.path.join(H, 'out', 'global_scn.json'), 'w'), indent=1, ensure_ascii=False)
    for r in res:
        print(r['full'], 'e', r['e'], 'lift', r['lift'], r['units'], r['contrib'], r['fixed'], r['profit'])
        if r['e'] == 4 and r['lift'] == 1.0: print('  ', {m: (v['units'], v['contrib_unit']) for m, v in r['markets'].items()})
