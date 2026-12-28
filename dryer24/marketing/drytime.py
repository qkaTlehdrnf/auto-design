"""10 kg 건조 336분(느린 모델)이 여섯 시장 값·대수·손익에 주는 영향 어림. 실행: python3 -B drytime.py -> drytime.md
방법: 느린 시간 -> 별점 손실(가정) -> 구매 실험(Trinity 2021)의 별 1점 값 -> 소매가를 그만큼 올린 것과 같다고 보고 탄력성으로 대수 감소.
별점 손실 0.3/0.5 는 마케팅 가정이며 시간과 별점을 잇는 실측은 없다."""
import os, sys, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(H), 'breakeven'), H]
import compete as k, breakeven as b, full_cost as f
PEER = {'Haier HD100-D357AU1 (영국)': (193, 110), 'Haier HD100-CQ387 (영국)': (204, 125), 'PKM WPT10-14A++ (독일)': (222, 121),
        'Hisense DH5I104BBAB (영국)': (227, 133), 'Beko BM3T31023NW (영국)': (239, None), 'LG V9A2XT (독일)': (278, 142), 'LG RHX5010THB (영국)': (308, 180)}
STAR = dict(US=274/1399, CA=317/1299, UK=178/749, EU=182/779); STAR['KR'] = STAR['AU'] = sum(STAR.values()) / 4  # 한국·호주는 연구가 없어 평균
MS = ['US', 'CA', 'KR', 'AU', 'EU', 'UK']; NM = dict(zip(MS, ['미국', '캐나다', '한국', '호주', '유럽', '영국']))
def year(cut, s, e, drop=(), mul={}):
    cut -= 2.0  # 평면 유리 2.0 $ 는 구매 원가에 이미 들어감 (절감은 531.8 $ 기준)
    _, y0, T = k.run(cut, e=e, detail=1)
    q = {m: 0 if m in drop else T[m][1] * (1 + s * STAR[m]) ** -e * mul.get(m, 1) for m in MS}; n = sum(q.values())
    return n, (sum(q[m] * T[m][2] for m in MS) - f.fix(n, '위탁', 650000, 1, 0) - k.CS) / 1e4, {m: q[m] / T[m][1] - 1 for m in MS}
if __name__ == '__main__':
    o = ['# 건조 시간 336분의 시장 영향 (어림, 견적·시제품 없음)\n']; t = [v[0] for v in PEER.values()]
    o += [f'- {a}: {x}분' + (f', 절반 {y}분' if y else '') for a, (x, y) in PEER.items()]
    o.append(f'- 경쟁품 가운데값 {st.median(t)}분, 가장 느린 것 {max(t)}분. 우리 ' + ', '.join(f'{x}분은 가운데값보다 {100*(x/st.median(t)-1):+.0f} %, 가장 느린 것보다 {100*(x/max(t)-1):+.0f} %' for x in (244, 316, 336)) + '\n')
    P = dict(US=1399, CA=1299, KR=949000, AU=1249, EU=779, UK=749)
    o.append('별점 손실을 값으로 바꾼 것 (현지 돈, 별 0.3 / 0.5): ' + ', '.join(f'{NM[m]} {P[m]*STAR[m]*.3:,.0f} / {P[m]*STAR[m]*.5:,.0f}' for m in MS) + '\n')
    for s in (.3, .5):
        for e in (2, 4): o.append(f'- 별 {s}, 탄력성 {e} 대수: ' + ', '.join(f'{NM[m]} {100*v:.0f} %' for m, v in year(50, s, e)[2].items()))
    o.append('\n| 경우 (탄력성 2 / 4) | 연 대수 | 절감 17 연 만 $ | 절감 50 | 절감 100 |\n|---|---|---|---|---|')
    for nm, s, d in (('영향 없음', 0, ()), ('별 0.3 손실', .3, ()), ('별 0.5 손실', .5, ()), ('유럽·영국 판매 불가만', 0, ('EU', 'UK')), ('별 0.5 + 유럽·영국 판매 불가', .5, ('EU', 'UK'))):
        o.append(f'| {nm} | ' + ' / '.join(f'{year(15, s, e, d)[0]:,.0f}' for e in (2, 4)) + ' | ' + ' | '.join(' / '.join(f'{year(c, s, e, d)[1]:.0f}' for e in (2, 4)) for c in (16.7, 50, 100)) + ' |')
    o.append('\n## 등급 영향 (절감 50, 연 만 $, 탄력성 2 / 4)\n가정: ENERGY STAR 2.0 이 확정되고 우리가 미달이면 미국·캐나다 구매자 5~15 % 를 잃음 (보조금을 쓰는 비율 자료 없음). 한국은 1등급 10 % 환급이 다시 열린 해에만 값 10 % 차이 만큼 잃음 (2025년 사업은 끝남).\n')
    for nm, s in (('시간 영향 없음', 0), ('별 0.3', .3), ('별 0.5', .5)):
        for g, f1 in (('등급 영향 없음', lambda e: {}), ('ES 2.0 미달 5 %', lambda e: dict(US=.95, CA=.95)), ('ES 2.0 미달 15 %', lambda e: dict(US=.85, CA=.85)), ('한국 환급 해', lambda e: dict(KR=1.1 ** -e)), ('ES 15 % + 한국 환급 해', lambda e: dict(US=.85, CA=.85, KR=1.1 ** -e))):
            r = [year(50, s, e, (), f1(e)) for e in (2, 4)]; o.append(f'- {nm}, {g}: ' + ' / '.join(f'{x[1]:.0f}' for x in r) + ', 대수 ' + ' / '.join(f'{x[0]:,.0f}' for x in r))
    s = '\n'.join(o) + '\n'; open(os.path.join(H, 'drytime.md'), 'w').write(s); print(s)
