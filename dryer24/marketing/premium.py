"""값을 더 받을 수 있는 기능 (마케팅 12-27): 소매 웃돈이 연 손익에 주는 효과. 실행: python3 -B premium.py -> premium.json
절감 50 $ (531.8 기준, 이미 들어간 평면 유리 2.0 을 빼 48 로 넣음), 물량은 그대로 둠 (기능 값만큼 올려 판매가 줄지 않는다는 좋은 쪽 가정). 추가 원가 5 $ 는 구매 어림 3~5 의 위쪽 (12-27, 견적 아님), 금형 1.5만 $ 는 5년 상각 연 0.3만이라 뺌."""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'breakeven'))
import compete as c, breakeven as b
MS = ['US', 'CA', 'KR', 'AU', 'EU', 'UK']
def gain(up, cost):          # up: 시장별 소매 웃돈 ($, 세금 포함), cost: 대당 추가 원가 $
    r = []
    for us in (1399, 1499):
        for e in (2, 4):
            _, _, T = c.run(48, us=us, e=e, detail=1); g = 0
            for m in MS:
                k = '직접' if m in b.OWN else '매장'; P = T[m][0]; fx = b.s.FX[b.s.M[m]['cur']]
                g += T[m][1] * (b.con(m, P + up[m] / fx, k, 50 - cost) - b.con(m, P, k, 50))
            r.append(g / 1e4)
    return [round(min(r)), round(max(r))]
o = {'우리 몫 (소매 +100 $)': {m: round(b.con(m, (1399 if m == 'US' else b.UP[m] if m in b.OWN else c.W[m]) + 100 / b.s.FX[b.s.M[m]['cur']], '직접' if m in b.OWN else '매장', 50) - b.con(m, 1399 if m == 'US' else b.UP[m] if m in b.OWN else c.W[m], '직접' if m in b.OWN else '매장', 50)) for m in MS}}
A = lambda x: {m: x for m in MS}
for nm, u, k in [('여섯 시장 모두 +100, 원가 0', A(100), 0), ('자동 세척 낮음 +40, 원가 5', A(40), 5), ('자동 세척 높음 +110, 원가 5', A(110), 5), ('자동 세척 +110, 한국·미국 0', dict(A(110), KR=0, US=0), 5), ('원가만 +5', A(0), 5)]: o[nm] = gain(u, k)
o['기준 절감 50'] = sorted(round(c.run(48, us=u, e=e)) for u in (1399, 1499) for e in (2, 4))
for kk in (1.1, 1.2): o[f'물량 {kk}배 효과'] = sorted(round(c.run(48, us=u, e=e, k=kk) - c.run(47.5, us=u, e=e)) for u in (1399, 1499) for e in (2, 4))
json.dump(o, open(os.path.join(H, 'premium.json'), 'w'), ensure_ascii=False, indent=1); print('\n'.join(f'{a}: {v}' for a, v in o.items()))
fx = b.s.FX; print({'UK 신규상표': 70.61 * fx['GBP'], 'CA': 180.71 * fx['CAD'], '별1 UK': 178.45 * fx['GBP'], '별1 CA': 317.21 * fx['CAD'], '독일 +110유로': 110 * fx['EUR'], '한국 LG10': 736890 * fx['KRW'], 'LG UK 499': 499*fx['GBP']})
# 세탁기 사 오는 값 상한 (배송은 건조기와 함께 가서 절반, 보증·운임은 건조기와 같다고 둠)
for m, P in (('US', 849), ('CA', 1095), ('UK', 399)):
    n = P * fx[b.s.M[m]['cur']] / (1 + b.s.M[m]['vat'])
    h = n * .75 - 64 - 42 - 70 if m != 'UK' else n * .56 - 20 - 45
    print(m, '세탁기 우리 손', round(h), '관세 뺀 사 오는 값 상한', round(h / (1.275 if m == 'US' else 1)))
