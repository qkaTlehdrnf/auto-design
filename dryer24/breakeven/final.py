"""(2027-01-01: 캐나다 유통사 판매와 새 비용 줄은 여기 없음. 최신 값은 combos.py) 보고서용 기준 하나 (12-27): 구매·마케팅·서비스·인증 검토를 모두 넣음. 실행: python3 -B final.py -> final.md
기준 = beyond_cost.run (여섯 시장 겨루는 값, 위탁 + 간이 금형, 본사·개발 65만, 서비스 보증비 3배 고장), 추가 판매 벌이 0.
개선 = 부속 10 $ (미국·캐나다) + 모듈 공급사 3년 보증. 자체 매장 20 % 는 광고비 19 % 와 상쇄돼 0 으로 둠 (마케팅)."""
import os, copy, breakeven as b, compete as c, beyond_cost as y, full_cost as f
SHIFT = 2.0   # 절감은 원가 531.8 $ 에서 센 값. 평면 유리 2.0 $ (사용자 결정 12-27) 는 이미 구매 원가에 들어가 그만큼 뺌
Y = lambda x, **k: y.run(x - SHIFT, **k)
R = lambda a, d=0: f'{min(a):+.{d}f} ~ {max(a):+.{d}f}'
IMP = dict(war=1, acc=10)
def al(cut, **k): return [Y(cut, us=u, e=e, **k)[1] for u, e in y.CASES]
def first(fn, rg): return next((x for x in rg if fn(x) >= 0), None)
def price(cut, up, e_eff, us, e, **k):
    """여섯 시장 값을 모두 up 배. e_eff 0 이면 물량 그대로"""
    o_up, o_w = dict(b.UP), dict(c.W)
    try:
        for m in b.UP: b.UP[m] = o_up[m] * up
        for m in c.W: c.W[m] = o_w[m] * up
        n, _, T = c.run(cut - SHIFT, us=us * up, e=e, detail=1)
        _, _, T0 = 0, 0, None
        if e_eff == 0:
            pass
        q = {m: T[m][1] * (up ** e if e_eff == 0 else 1) for m in T}
    finally: b.UP.update(o_up); c.W.update(o_w)
    N = sum(q.values()); g = sum(q[m] * T[m][2] for m in T)   # 01-01: 미국 보증비도 마케팅과 같은 42 $ 로 통일 (4.8 보정 뺌). 12-27 구매: KR 보정 3.1 은 volume_scn.WARRANTY KR 29.6 (10 kg) 과 겹쳐 0
    return (g - f.fix(N, '위탁', 650000, 1, 0) - c.CS) / 1e4
if __name__ == '__main__':
    o = []
    def pr(*a): print(*a); o.append(' '.join(map(str, a)))
    n = [Y(50, us=u, e=e)[0] for u, e in y.CASES]; pr('대수', [round(x) for x in n])
    for cut in (0, 16.7, 50, 75, 100): pr(f'(가) 절감 {cut}: 기준', R(al(cut)), '| 개선', R(al(cut, **IMP)), '| 첫해·2년째', R(al(cut, k=.4)), ',', R(al(cut, k=.7)))
    for cut in (16.7, 50): pr(f'  절감 {cut}: 3년 합 (40·70·100 %)', R([a + d + g for a, d, g in zip(al(cut, k=.4), al(cut, k=.7), al(cut))]))
    pr('(나) 하나만 바꿔 본전')
    pr('  절감', [first(lambda x: Y(x, us=u, e=e)[1], range(250)) for u, e in y.CASES], '개선 뒤', [first(lambda x: Y(x, us=u, e=e, **IMP)[1], range(250)) for u, e in y.CASES])
    for cut in (16.7, 50): pr(f'  대수, 절감 {cut}', y.vol(cut=cut - SHIFT), '| 개선', y.vol(cut=cut - SHIFT, **IMP))
    for cut in (16.7, 50):
        pr(f'  값 인상 %, 절감 {cut}: 물량 그대로', [first(lambda x: price(cut, 1 + x / 100, 0, u, e), range(80)) for u, e in y.CASES], '물량 줄면', [first(lambda x: price(cut, 1 + x / 100, 1, u, e), range(80)) for u, e in y.CASES], '10 % 올리고 물량 줄면', [round(price(cut, 1.1, 1, u, e)) for u, e in y.CASES], '점검', [round(price(cut, 1, 1, u, e)) for u, e in y.CASES])
    fx = [f.fix(x, '위탁', 650000, 1, 0) + c.CS for x in n]; pr('  고정비 (위탁 가공비 포함)', R([x / 1e4 for x in fx]), '가공비 뺀 것', R([(a - 39 * x - 10.5 * x) / 1e4 for a, x in zip(fx, n)]))
    pr('절감 x 물량 표 (개선 포함):'); 
    for cut in (16.7, 50, 75, 100): pr(f'  {cut}:', [R(al(cut, k=k, **IMP)) for k in (.7, 1, 1.25, 1.5, 2)])
    pr('(라) 공장도 공급 필요 값, 절감 50:', {N: round(b.w.VAR + SHIFT - 50 + (f.fix(N, hq=650000, soft=1, bn=0) - b.v.SERVICE_FIX_YR) / N) for N in (10000, 20000, 30000)})
    pr('  기술 사용료 3 / 5 % x 500 $ x 1만 / 3만대 (만 $):', [round(p * 500 * N / 1e4) for p in (.03, .05) for N in (10000, 30000)])
    pr('  둘째 제품이 본사·상담·서비스 (만 $)', (650000 + c.CS + b.v.SERVICE_FIX_YR) / 1e4, '의 절반을 나누면 절감 50 개선', R([a + (650000 + c.CS + b.v.SERVICE_FIX_YR) / 2e4 for a in al(50, **IMP)]))
    pr('  차별 기능: 물량 그대로 미국 값 +100 $ 면', [round(4900 * (1399 / u) ** 0 * 0) for u in ()], [round(.75 * 100 * x / 1e4) for x in (4900, 4268, 3718)], '만 $')
    pr('  중국산 판정', [round(-162 * c.run(50 - SHIFT, us=u, e=e, detail=1)[2]['US'][1] / 1e4) for u, e in y.CASES], '가스 감지 +21.8, 절감 50 개선', R(al(50, extra=21.8, **IMP)))
    open(os.path.join(b.H, 'final.md'), 'w').write('# 적자 보고서 계산\n\n' + '\n'.join(o) + '\n')
