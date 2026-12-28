"""적자를 없애는 조합 계산 (12-27, '건조기 적자 없애는 방법 찾기' 스레드). 실행: python3 -B breakeven.py -> breakeven.md
원가·유통 몫·운임·관세·보증·고정비는 구매 volume_scn 과 마케팅 plans3.rows 를 그대로 읽음 (원가가 바뀌면 다시 돌릴 것).
여기서 새로 넣은 가정: 시장마다 파는 방식을 다르게, 유통사 시장은 바닥값, 미국 건물 단위 판매 (중개 10 %, 영업·견본 2 %), 간접비를 물량에 맞춤."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(H)
sys.path[:0] = [os.path.join(D, 'marketing'), os.path.join(D, 'purchasing')]
import plans3 as p
v, s, w = p.v, p.s, p.w
N, Q0, BASE, UP = p.N, p.Q0, p.BASE, p.UP
DIST = v.DIST; OWN = ['US', 'CA', 'KR']
SALES = 300000   # 건물 단위 판매 전담 약 2명과 출장 (가정)
def con(m, P, kind, cut): return p.rows(m, P, kind, cut, 0)['대당 손익']      # 고정비 내기 전 대당 남는 돈
def floor(m, cut, keep=0, kind='매장'):                                         # keep 달러가 남는 현지 소매가
    lo, hi = 10, 5e6
    for _ in range(80):
        x = (lo + hi) / 2; lo, hi = (x, hi) if con(m, x, kind, cut) < keep else (lo, x)
    return hi
def b2b(P, cut):                                                               # 미국 건물 단위: 중개 10, 영업 2 %, 배송 45, 보증·운임·관세 그대로
    V = w.VAR - cut + 11.5
    return P * .88 - 45 - v.WARRANTY['US'] - 70 - .25 * (V + 70) * 1.1 - V
def oh(n, mode): return v.OH_FIX_YR if mode == '그대로' else max(500000, v.OH_FIX_YR * n / 30000)
def fixed(n, mode='그대로'): return v.fix_yr(n) - v.OH_FIX_YR + oh(n, mode)
def mix(cut, us=UP['US'], online=.7, bn=0, bp=1099, mode='그대로', e=4, extra=0, china=0, keep=20, ramp=1.0):
    """미국·캐나다·한국 온라인 직접, 유럽·영국·호주 유통사에 바닥값 (대당 keep 남음). extra = 추가 원가 $/대."""
    c = cut - extra; T = {}
    for m in OWN:
        P = us if m == 'US' else max(UP[m], floor(m, c, keep, '직접')); q = Q0[m] * online * ((P / UP[m]) ** -e)
        T[m] = (P, q, con(m, P, '직접', c) - (162 if china and m == 'US' else 0))
    for m in DIST:
        P = max(BASE[m], floor(m, c, keep)); T[m] = (P, Q0[m] * (P / BASE[m]) ** -e, con(m, P, '매장', c))
    if bn: T['B2B'] = (bp, bn, b2b(bp, c) - (162 if china else 0))
    T = {m: (a, b * ramp, d) for m, (a, b, d) in T.items()}
    n = sum(t[1] for t in T.values()); g = sum(t[1] * t[2] for t in T.values()); f = fixed(n, mode) + (SALES if bn else 0)
    return T, n, g / 1e4, f / 1e4, (g - f) / 1e4
if __name__ == '__main__':
    o = []; pr = lambda *a: (print(*a), o.append(' '.join(map(str, a))))
    pr(f'원가 {w.FULL30:.1f}, 변동비 {w.VAR:.1f}; 고정비 14,800대 {fixed(14800)/1e4:.0f}만, 그중 간접비 {v.OH_FIX_YR/1e4:.0f}만')
    for c in (0, 15, 56):
        pr(f'\n절감 {c}: 바닥값(대당 0 남음)', {m: round(floor(m, c)) for m in N}, '온라인 직접', {m: round(floor(m, c, 0, "직접")) for m in OWN})
        pr('  대당 남는 돈: 지금 값 매장', {m: round(con(m, BASE[m], "매장", c)) for m in N}, '올린 값 온라인', {m: round(con(m, UP[m], "직접", c)) for m in OWN}, '건물', {P: round(b2b(P, c)) for P in (950, 1000, 1099, 1199)})
    pr('\n조합: 결과 (대수, 벌이, 고정비, 손익 만$)')
    for nm, k in {
        'A 온라인+바닥값, 절감 0': dict(cut=0), 'A 절감 15': dict(cut=15), 'A 절감 56': dict(cut=56),
        'B = A + 간접비 맞춤, 15': dict(cut=15, mode='맞춤'), 'B 56': dict(cut=56, mode='맞춤'),
        'C = B + 건물 3000대@1099, 15': dict(cut=15, mode='맞춤', bn=3000), 'C 56': dict(cut=56, mode='맞춤', bn=3000), 'C 0': dict(cut=0, mode='맞춤', bn=3000),
        'C 56 간접비 그대로': dict(cut=56, bn=3000),'C 15 간접비 그대로': dict(cut=15, bn=3000),
        'C 56 건물 1000달러': dict(cut=56, mode='맞춤', bn=3000, bp=1000), 'C 15 건물 1000달러': dict(cut=15, mode='맞춤', bn=3000, bp=1000),
        'C 56 온라인 50%': dict(cut=56, mode='맞춤', bn=3000, online=.5), 'C 56 온라인 35%': dict(cut=56, mode='맞춤', bn=3000, online=.35),
        'C 15 온라인 50%': dict(cut=15, mode='맞춤', bn=3000, online=.5),
        'C 56 가스센서': dict(cut=56, mode='맞춤', bn=3000, extra=21.8), 'C 15 가스센서': dict(cut=15, mode='맞춤', bn=3000, extra=21.8),
        'C 56 중국산 판정': dict(cut=56, mode='맞춤', bn=3000, china=1), 'C 15 중국산 판정': dict(cut=15, mode='맞춤', bn=3000, china=1),
        'C 56 미국 1399': dict(cut=56, mode='맞춤', bn=3000, us=1399), 'C 15 미국 1399': dict(cut=15, mode='맞춤', bn=3000, us=1399)}.items():
        T, n, g, f, y = mix(**k); pr(f'- {nm}: {n:,.0f}대, {g:.0f}, {f:.0f}, **{y:+.0f}**')
        if nm in ('C 15', 'C 56', 'A 절감 15', 'C = B + 건물 3000대@1099, 15'): pr('   ', {m: (round(a), round(b), round(c)) for m, (a, b, c) in T.items()})
    pr('\n연차 (첫해 40 %, 2년째 70 %, 3년째 100 %), C 간접비 맞춤 / 그대로')
    for c in (15, 56):
        for mode in ('맞춤', '그대로'): pr(f'  절감 {c} {mode}:', [round(mix(c, bn=3000, mode=mode, ramp=r)[4]) for r in (.4, .7, 1)])
    pr('나쁜 것 겹침: 절감 15, 가스 센서, 건물 1000달러, 온라인 50 %, 간접비 그대로 / 맞춤', [round(mix(15, bn=3000, bp=1000, online=.5, extra=21.8, mode=x)[4]) for x in ('그대로', '맞춤')])
    pr('\n본전에 필요한 미국 온라인 대수 (건물 판매 0 / 3000@1099)')
    for c in (0, 15, 56):
        for mode in ('그대로', '맞춤'):
            r = []
            for bn in (0, 3000):
                x = next((k for k in range(20, 400) if mix(c, online=k/100, bn=bn, mode=mode)[4] >= 0), None); r.append(x and round(x/100*7000))
            pr(f'  절감 {c}, 간접비 {mode}: {r}')
    open(os.path.join(H, 'breakeven.md'), 'w').write('# 적자 없애는 조합\n\n' + '\n'.join(o) + '\n')
