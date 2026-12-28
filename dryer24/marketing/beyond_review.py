"""적자 스레드 beyond_cost.py '원가 밖 네 가지' 검토 (마케팅 12-27). 실행: python3 -B beyond_review.py -> beyond_review.md
ad: 자체 매장 판매분의 광고비 비율 (기준 12 %). 근거는 md 아래쪽. 연장보증 수수료 40 %, 부착률, 쌓기 키트 마진은 마케팅 가정."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'breakeven'))
import beyond_cost as x, breakeven as b, compete as c
def adj(us, e, k, fee, ad):
    _, _, T = c.run(50, us=us, e=e, k=k, detail=1)
    return sum(T[m][1] * fee * (ad - .12) * T[m][0] * b.s.FX[b.s.M[m]['cur']] / (1 + b.s.M[m]['vat']) for m in b.OWN) / 1e4
def r(cut, ad=.12, **kw):
    v = [x.run(cut=cut, us=u, e=e, **kw)[1] - adj(u, e, kw.get('k', 1), kw.get('fee', 0), ad) for u, e in x.CASES]; return f'{min(v):+.0f} ~ {max(v):+.0f}'
def vol(cut, ad, **kw):
    L = []
    for u, e in x.CASES:
        k = next(i / 100 for i in range(20, 1500) if x.run(cut=cut, us=u, e=e, k=i / 100, **kw)[1] - adj(u, e, i / 100, kw.get('fee', 0), ad) >= 0); L.append(x.run(cut=cut, us=u, e=e, k=k, **kw)[0])
    return f'{min(L):,.0f} ~ {max(L):,.0f}대'
o = []; P = lambda *a: (print(*a), o.append(' '.join(map(str, a))))
_, _, T = c.run(50, detail=1); P('- 직접 판매 매출 (세금 뺀, 만 $):', round(sum(T[m][1] * T[m][0] * b.s.FX[b.s.M[m]['cur']] / (1 + b.s.M[m]['vat']) for m in b.OWN) / 1e4))
A = dict(war=1)
for nm, ad, kw in [('기준', .12, {}), ('자체 매장 50 %, 광고 12 %', .12, dict(fee=.5)), ('자체 매장 50 %, 광고 19 %', .19, dict(fee=.5)), ('자체 매장 50 %, 광고 25 %', .25, dict(fee=.5)), ('자체 매장 20 %, 광고 12 %', .12, dict(fee=.2)),
    ('부속 20 $', .12, dict(acc=20)), ('부속 10 $', .12, dict(acc=10)),
    ('적자 스레드의 네 가지', .12, dict(hq=500000, war=1, fee=.5, acc=20)), ('마케팅 두 항목만 고침 (매장 20 %·광고 19 %, 부속 10 $)', .19, dict(hq=500000, war=1, fee=.2, acc=10)),
    ('위에 본사 65만', .19, dict(hq=650000, war=1, fee=.2, acc=10))]: P(f'- {nm}: 절감 50 / 70 = {r(50, ad, **kw)} | {r(70, ad, **kw)}, 본전 {vol(50, ad, **kw)} | {vol(70, ad, **kw)}')
w = 1399 * .12 * .4; P(f'- 부속 벌이 어림: 연장보증 3년 1,399 x 12 % = 168 $, 수수료 40 % = {w:.0f} $ x 온라인 부착 5~12 % = {w*.05:.0f}~{w*.12:.0f} $; 쌓기 키트 60 $, 남는 돈 약 25 $ x 부착 10~25 % = {2.5:.0f}~{6.25:.0f} $; 합 약 {w*.05+2.5:.0f}~{w*.12+6.25:.0f} $')
P(f'- 20 $ 가 되려면: 키트 6 $ 를 빼고 연장보증 부착률 {14/w*100:.0f} % 필요')
src = '''
## 출처 (12-27 확인)
- 광고비 비율: https://eightx.co/blog/ad-spend-percent-revenue-by-stage-2026 (재무 대행사 자료, 매출 500만~1,000만 $ 직접 판매 상표 15~25 %, 건전 12~20 %; 가구·생활 12~20 %, 전자 15~25 %)
- iRobot 2023: 자체 판매 매출의 20.4 % (2021 12.0, 2022 16.4), 판매·마케팅비 매출의 22.6 %: https://investor.irobot.com/static-files/b73d6538-f81c-4682-ab1c-ddf0b550f56e
- SharkNinja 2023 광고비 4.092억 $, 매출의 약 9.6 % (이미 큰 상표): https://sec.gov/Archives/edgar/data/1957132/000195713224000008/sharkninja-20231231.htm
- 연장보증 값: 세탁기 평균 판매가의 14 %, 3년 12 %: https://www.warrantyweek.com/archive/ww20260115.html
- 부착률: 가전 매장 평균 18~28 % (보증 판매 대행사 글이라 높게 볼 수 있음, 온라인 값 없음): https://www.cpscentral.com/?p=32085
- 24인치 쌓기 키트 36~84 $ (Samsung 36~40, Electrolux 60~84, GE 79): https://www.abt.com/Washer-Dryer-Stacking-Kits/c/1190.html?start_index=0
'''
open(os.path.join(H, 'beyond_review.md'), 'w').write('# 원가 밖 네 가지 검토 (연 만 $, 3년째)\n\n' + '\n'.join(o) + '\n' + src)
