"""원가 밖의 길 (12-27). 기준: compete.py 전제 + 절감 60 (구매 기대값 50~70 의 가운데). 실행: python3 -B beyond_cost.py -> beyond_cost.md
각 방법의 크기는 가정이며 하나씩, 그리고 겹쳐서 계산."""
import os, breakeven as b, full_cost as f, compete as c
CASES = [(us, e) for us in (1399, 1499) for e in (2, 4)]
S = (4900 + 592 + 1307)                                   # 직접 판매 대수 (참고)
def run(cut=60, us=1499, e=2, k=1.0, hq=650000, war=0, fee=0, acc=0, extra=0, make='위탁'):
    """war: 공급사 3년 보증 (서비스 12-27, 3배 고장: US -7.2, KR -11.9, CA -5 가정; 모듈값 +1.25 모든 대수). 기준 보증비도 서비스 값으로 (US 42.4->37.6, KR 26.8->29.9); fee: 직접 판매 가운데 자기 매장 비율 (수수료 10 -> 3 %); acc: 미국·캐나다 대당 부속·연장보증 벌이 $ (한국 0, 서비스 권고)"""
    n, y, T = c.run(cut - extra, us=us, e=e, k=k, hq=hq, make=make, detail=1); g = 0
    for m, w in dict(US=7.2, CA=5, KR=11.9).items():
        P, q, _ = T[m]; net = P * b.s.FX[b.s.M[m]['cur']] / (1 + b.s.M[m]['vat'])
        g += q * (war * w + fee * .07 * net + acc * (m != 'KR') + dict(US=0.0, CA=0, KR=0.0)[m])   # 01-01: 미국 보증비를 마케팅 최신 손익과 같은 42 $ 로 통일 (4.8 보정 뺌); 12-27 구매: KR −3.1 (26.8→29.9 보정) 은 volume_scn.WARRANTY KR 이 10 kg 값 29.6 으로 바뀌어 겹침 → 0
    g -= war * 1.25 * n
    return n, c.run(cut - extra, us=us, e=e, k=k, hq=hq, make=make) + g / 1e4
def rng(**k):
    r = [run(us=u, e=e, **k)[1] for u, e in CASES]; return f'{min(r):+.0f} ~ {max(r):+.0f}'
def vol(**k):
    k.pop('k', None); r = []
    for u, e in CASES:
        x = next((i / 100 for i in range(20, 1500) if run(us=u, e=e, k=i / 100, **k)[1] >= 0), None); r.append(x and run(us=u, e=e, k=x, **k)[0])
    return ' ~ '.join(f'{round(z, -2):,.0f}' for z in (min(r), max(r)))
if __name__ == '__main__':
    o = []
    def pr(*a): print(*a); o.append(' '.join(map(str, a)))
    L = {'기준': {}, '본사·개발 65 -> 50만': dict(hq=500000), '공급사 3년 보증': dict(war=1), '자기 온라인 매장 절반': dict(fee=.5), '부속·연장보증 대당 14.5 $': dict(acc=14.5), '물량 1.25배': dict(k=1.25),
         '앞의 네 가지 함께': dict(hq=500000, war=1, fee=.5, acc=14.5), '네 가지 + 물량 1.25배': dict(hq=500000, war=1, fee=.5, acc=14.5, k=1.25), '네 가지, 물량 0.7배': dict(hq=500000, war=1, fee=.5, acc=14.5, k=.7),
         '네 가지, 가스 감지 +21.8': dict(hq=500000, war=1, fee=.5, acc=14.5, extra=21.8)}
    for nm, k in L.items(): pr(f'- {nm}: 절감 50/60/70 =', ' | '.join(rng(cut=x, **k) for x in (50, 60, 70)), '; 15:', rng(cut=15, **k), '; 본전 대수 (50, 60, 70):', vol(cut=50, **k), '|', vol(cut=60, **k), '|', vol(cut=70, **k))
    A = dict(hq=500000, war=1, fee=.5, acc=14.5)
    pr('\n네 가지 + 절감 100:', rng(cut=100, **A)); pr('네 가지, 본전 절감:', [next(x for x in range(200) if run(cut=x, us=u, e=e, **A)[1] >= 0) for u, e in CASES])
    pr('중국산 판정이면 추가 (만 $):', [round(-162 * c.run(60, us=u, e=e, detail=1)[2]['US'][1] / 1e4) for u, e in CASES])
    pr('\n미국 값 (절감 60, 기준, e2 / e4):', {u: [round(run(us=u, e=e)[1]) for e in (2, 4)] for u in (1299, 1399, 1499, 1599, 1699)})
    pr('다른 상표에 넘기는 공장도 값 (운임·판매·보증 없음, 본사 50만, 절감 60):', {n: round(b.w.VAR - 60 + (f.fix(n, hq=500000, soft=1, bn=0) - b.v.SERVICE_FIX_YR) / n) for n in (10000, 20000, 30000)})
    pr('예상 대수:', [round(run(us=u, e=e)[0]) for u, e in CASES])
    open(os.path.join(b.H, 'beyond_cost.md'), 'w').write('# 원가 밖의 길\n\n' + '\n'.join(o) + '\n')
