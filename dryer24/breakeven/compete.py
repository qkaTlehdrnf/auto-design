"""여섯 시장에서 겨루는 값으로 팔 때 (마케팅 검토 12-27 반영). 실행: python3 -B compete.py -> compete.md
미국 온라인은 1,399 $ 때 4,900대에서 값에 따라 줄임 (탄력성 e). 유럽·영국·호주 779/749/1,249, 한국 94.9만, 캐나다 1,299. 물량은 같은 탄력성으로 지금 값 기준에서 줄임.
비용은 full_cost.fix (위탁, 본사·개발, 이자, 보험) + 상담·창고 15만 (가정)."""
import os, breakeven as b, full_cost as f
CS = 150000
W = dict(EU=779, UK=749, AU=1249)
def run(cut, us=1399, e=2, bn=0, bp=925, hq=650000, soft=1, dist=W, k=1.0, china=0, make='위탁', detail=0):
    T = {}
    for m in b.OWN:
        P = us if m == 'US' else b.UP[m]
        T[m] = (P, b.Q0[m] * .7 * (P / b.BASE[m]) ** -e * k, b.con(m, P, '직접', cut) - (162 if china and m == 'US' else 0))
    for m in b.DIST: T[m] = (dist[m], b.Q0[m] * (dist[m] / b.BASE[m]) ** -e * k, b.con(m, dist[m], '매장', cut))
    if bn: T['건물'] = (bp, bn, b.b2b(bp, cut) - (162 if china else 0))
    n = sum(t[1] for t in T.values()); g = sum(t[1] * t[2] for t in T.values())
    y = (g - f.fix(n, make, hq, soft, bn) - CS) / 1e4
    return (n, round(y), T) if detail else y
def need(**k): return next((c for c in range(0, 260) if run(c, **k) >= 0), None)
if __name__ == '__main__':
    o = []
    def pr(*a): print(*a); o.append(' '.join(map(str, a)))
    pr('연 만 $, 3년째; 본사·개발 65만, 상담·창고 15만; 위탁 + 간이 금형')
    for e in (2, 4):
        for us in (1399, 1499):
            pr(f'- 탄력성 {e}, 미국 {us}: 절감 15/56/75/100/120 =', [round(run(c, us=us, e=e)) for c in (15, 56, 75, 100, 120)], '본전 절감', need(us=us, e=e), '건물 1500@925면', need(us=us, e=e, bn=1500), '물량 1.5배', need(us=us, e=e, k=1.5), '2배', need(us=us, e=e, k=2))
            n, y, T = run(100, us=us, e=e, detail=1); pr('   ', round(n), {m: (t[0], round(t[1]), round(t[2])) for m, t in T.items()})
    pr('본전 물량 (전체 대수), 미국 1399 / 1499, 탄력성 2 / 4')
    for c in (15, 56, 75, 90, 100):
        r = []
        for us in (1399, 1499):
            for e in (2, 4):
                k = next((x / 100 for x in range(30, 1500) if run(c, us=us, e=e, k=x / 100) >= 0), None); r.append(k and round(run(c, us=us, e=e, k=k, detail=1)[0], -2))
        pr(f'  절감 {c}:', r)
    pr('바닥값과의 차이 (절감 15 / 56, e2 / e4, 미국 1399):', [round(run(c, e=e, dist={m: max(b.BASE[m], b.floor(m, c, 20)) for m in b.DIST}) - run(c, e=e)) for c in (15, 56) for e in (2, 4)])
    pr('우리 공장, 절감 100:', [round(run(100, us=us, e=e, make='우리')) for us in (1399, 1499) for e in (2, 4)])
    pr('중국산 판정, 절감 100:', [round(run(100, us=us, e=e, china=1)) for us in (1399, 1499) for e in (2, 4)])
    pr('조건부: 미국산 금속 87 % 로 관세 10 % (구매 어림, 미국 대당 순 +35~+50 $), 미국 1399 / 1499, e2 / e4')
    for c in (15, 56, 75, 100):
        pr(f'  절감 {c}:', [[round(run(c, us=us, e=e, detail=1)[1] + d * run(c, us=us, e=e, detail=1)[2]['US'][1] / 1e4) for d in (35, 50)] for us in (1399, 1499) for e in (2, 4)])
    pr('지금 시세 값 (524/679/1119) 이면 본전 절감:', [need(e=2, dist=b.BASE), need(e=4, dist=b.BASE)])
    pr('중국산 판정이면:', [need(e=2, china=1), need(e=4, china=1)])
    pr('바닥값 대신: e2, e4 (절감 56 바닥값)', [round(run(56, e=e, dist={m: b.floor(m, 56, 20) for m in b.DIST})) for e in (2, 4)], '유럽 등 대수', [{m: round(b.Q0[m]*(b.floor(m,56,20)/b.BASE[m])**-e) for m in b.DIST} for e in (2, 4)])
    open(os.path.join(b.H, 'compete.md'), 'w').write('# 겨루는 값으로 팔 때\n\n' + '\n'.join(o) + '\n')
