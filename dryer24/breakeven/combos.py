"""조합별 3년째 연 손익 (만 $), 쌓기 풀림 / 쌓기 없음 (바닥 설치 전용). 개선 = 부속 10 $ (쌓기 없으면 6), 모듈 3년 보증 이득은 WAR 1 일 때만. 모두 어림. 실행: python3 -B combos.py -> combos.md
마케팅 latest_levers.py (줄 1~5) 의 식을 시장별 대수로 다시 세고, 쌓기가 없으면 시장별로 LOSS 만큼 판매를 뺌 (marketing/latest_pnl.md 판매 감소 가정)."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(os.path.dirname(H), 'marketing')]
import final as F, latest_levers as V, latest_pnl as L
b, C, MS = F.b, L.C4, V.MS
CF, CD = V.t.CONF, V.t.CANDC   # 본 원가에서 더 뺄 확정 절감 (지금 0) 과 판정 전 후보 합 (구매 module_cost.json cutdown). 5번 줄에는 후보가 이미 들어 있으니 5번 줄에 CD 나 75 를 또 더하지 말 것
half = (650000 + F.c.CS + b.v.SERVICE_FIX_YR) / 2e4 + sum(L.CAFIX) / 4   # 캐나다 직접 수리망이 없어진 몫을 뺌
LOSS = {'풀림': dict.fromkeys(MS, 0), '없음 낮음': dict(US=.20, CA=.20, KR=.15, AU=.10, EU=.10, UK=.075), '없음': dict(US=.42, CA=.42, KR=.35, AU=.245, EU=.245, UK=.175), '없음 높음': dict(US=.63, CA=.63, KR=.54, AU=.36, EU=.36, UK=.27)}
# 인증 150절 조건 (강판 틀, 세탁기 75 kg 이상) 이면 잃은 판매 가운데 되찾는 몫 (marketing/stacking/kit_choice.md, 가정). '일부 끈' 은 55 kg 이상 + 벽 끈, '일부 허용' 은 세탁기 회사가 모두 허용
RE = {'일부': dict(US=.12, CA=.12, AU=.18, EU=.03), '일부 끈': dict(US=.21, CA=.21, KR=.15, AU=.24, EU=.13, UK=.12), '일부 허용': dict(US=.40, CA=.40, AU=.60, EU=.10),
      '틀 낮음': dict(US=.2, CA=.2, KR=.15, AU=.2, EU=.15, UK=.1), '틀': dict(US=.4, CA=.4, KR=.3, AU=.4, EU=.3, UK=.25), '틀 높음': dict(US=.6, CA=.6, KR=.5, AU=.6, EU=.45, UK=.4)}   # 틀 = 바닥에 서는 받침틀 (stacking/floor_frame.md)
for k_, r_ in RE.items(): LOSS[k_] = {m: x * (1 - r_.get(m, 0)) for m, x in LOSS['없음'].items()}
KIT = 4   # 부속 10 $ 가운데 쌓기 키트 몫 (마케팅 어림 2~6 $), 쌓기가 없으면 뺌
# 모듈 공급사 3년 보증 이득 (서비스 2027-01-01, 고장 3배): 미국 7.2 (1번 줄은 압축기 5년 보증비가 없으니 그 몫 1.5 를 뺀 5.7), 한국 11.9. 캐나다·유럽·영국·호주는 보증을 유통사가 맡아 우리 이득 0. 모듈값 +1.25 (1.0~1.5) 는 모든 제품
# WAR 0 이 기본 (서비스 권고: 출시 조건을 이 이득에 기대지 말 것), 1 이면 넣음
WAR = 0
WG = dict(US=7.2, KR=11.9)
# 부속은 우리가 직접 파는 미국만 (캐나다는 2027-01-01 부터 유통사 판매)
IMPU = lambda m, s, i=0: WAR * (WG.get(m, 0) - (1.5 if m == 'US' and i == 0 else 0) - 1.25) + ((10 if s == '풀림' else 10 - KIT) if m == 'US' else 0)
import stack_base as B   # 쌓기 없을 때만: 이미 쌓은 집 내리기 (4·5줄) + 바닥 자리가 없어 되가져오기 (2줄부터)
BK = {'없음 낮음': B.keep(0), '없음': B.keep(1), '없음 높음': B.keep(2)}
for k_ in RE: BK[k_] = {m: 1 - LOSS[k_][m] for m in MS}
# 쌓은 집의 고장 방문 추가 비용 (둘째 사람 + 승강 장비; stacking/floor_frame.py, 서비스 가정), 쌓은 집 한 대당 $. 여섯 시장 모두 우리가 낸다고 봄 (나쁜 쪽)
VW = dict(US=13, CA=13, KR=7, AU=19, EU=19, UK=19)   # 서비스 값, 나쁘면 18 / 9 / 26
def visit(m, s): return VW[m] * (B.S[m][1] if s == '풀림' else (LOSS['없음'][m] - LOSS[s][m]) / (1 - LOSS[s][m]) if s in RE else 0)
def cell(i, cut, q=1, s='없음', two=0, imp=1, us_up=0, up=0, el=0, hq=0):
    """us_up: 미국 값만 $ 더 (물량 그대로), up: 여섯 시장 값 배율, el: 그때 탄력성"""
    r = []
    for u, e in C:
        Q = V.Q[u, e]; per = V.rowpar(i); g = N = 0
        for m in MS:
            n = Q[m] * (1 - LOSS[s][m]) * q * (1 + up) ** -el
            P = V.P0(m, u) * (1 + up) + (us_up if m == 'US' else 0)
            g += n * (V.con(m, P, cut, i) + (IMPU(m, s, i) if imp else 0) - visit(m, s)); N += n
        r.append((g - V.FIX0 - per[1] * 1e4) / 1e4 + two * half + hq - (B.down(i, BK[s]) if s != '풀림' else 0))
    return r
R = lambda r: f'{min(r):+.0f}~{max(r):+.0f}'
units = lambda s, q=1: [round(sum(V.Q[c][m] * (1 - LOSS[s][m]) for m in MS) * q) for c in C]
def first(fn, grid): return [next((x for x in grid if fn(x)[j] >= 0), None) for j in range(4)]
if __name__ == '__main__':
    o = []
    def pr(*a): print(*a); o.append(' '.join(map(str, a)))
    for s in LOSS: pr(s, '대수', units(s), '1.5배', units(s, 1.5), '2배', units(s, 2))
    pr('\n점검 (개선 없음, 절감 확정):', {s: [R(cell(i, CF, 1, s, imp=0)) for i in range(5)] for s in LOSS})
    pr('\n조합 | 1줄 풀림 / 없음 (낮음, 높음) | 3줄 | 4줄')
    for nm, a in {'확정': (CF,), '후보': (CD,), '75': (75,), '75 x1.25': (75, 1.25), '75 x1.5': (75, 1.5), '75 x2': (75, 2), '후보 x1.5': (CD, 1.5), '후보 x2': (CD, 2), '100': (100,), '100 x1.5': (100, 1.5), '후보 둘째': (CD, 1, 1), '75 둘째': (75, 1, 1), '100 둘째': (100, 1, 1), '후보 x1.5 둘째': (CD, 1.5, 1), '75 x1.25 둘째': (75, 1.25, 1), '75 x1.5 둘째': (75, 1.5, 1)}.items():
        c, q, t = (list(a) + [1, 0])[:3] if len(a) < 3 else a
        if len(a) == 2: c, q, t = a[0], a[1], 0
        pr(f'- {nm}: ' + ' | '.join(f'{i + 1}줄 {R(cell(i, c, q, "풀림", t))} / {R(cell(i, c, q, "없음", t))} ({R(cell(i, c, q, "없음 낮음", t))}, {R(cell(i, c, q, "없음 높음", t))})' for i in (0, 2, 3)))
    pr('\n하나만 바꿔 본전, 확정 비용, 개선 없음')
    for s in ('풀림', '없음'):
        pr(s, '절감', first(lambda x: cell(0, x, 1, s, imp=0), range(400)))
        for c in (CF, CD):
            K = [x / 20 for x in range(10, 400)]; k = first(lambda x: cell(0, c, x, s, imp=0), K); U = units(s)
            pr(' ', s, c, '배수', k, '대수', [z and round(z * n, -2) for z, n in zip(k, U)], '값 %', first(lambda x: cell(0, c, 1, s, imp=0, up=x / 100), range(150)), '값, 탄력성2', first(lambda x: cell(0, c, 1, s, imp=0, up=x / 100, el=2), range(150)), '고정비 축소', R(cell(0, c, 1, s, imp=0)))
    pr('\n쌓기 없음에서 개선 포함 본전 물량 (쌓기 없는 예상의 몇 배 / 대수)')
    for i in (0, 2):
        for c in (CD, 75, 100):
            for t in (0, 1):
                k = first(lambda x: cell(i, c, x, '없음', t), [x / 20 for x in range(10, 400)]); pr(f'- {i + 1}줄 절감 {c} 둘째 {t}:', k, [z and round(z * n, -2) for z, n in zip(k, units('없음'))])
    for i in (0, 2): pr(f'{i + 1}줄 개선 포함 본전 절감, 없음: 둘째 없이', first(lambda x: cell(i, x), range(400)), '둘째', first(lambda x: cell(i, x, 1, '없음', 1), range(400)))
    for nm, a in {'후보 x1.5 둘째 미국+100': (CD, 1.5), '75 x1.5 둘째 미국+100': (75, 1.5), '75 x1 둘째 미국+100': (75, 1)}.items(): pr('-', nm, {s: [R(cell(i, *a, s, 1, us_up=100)) for i in (0, 2, 3)] for s in ('풀림', '없음', '없음 낮음')})
    for s in ('풀림', '없음'):
        for c in (CF, CD, 31.0, 64, 83):   # 마케팅 04:55 KST 표: 뒤 롤러 합격 31, 이번 세대 모두 64, 다음 세대까지 83 (구매 66·85 에서 본 원가로 옮긴 베어링 잔 2.2 를 뺌). 원가가 바뀌면 손으로 고칠 것
            z = [cell(0, c, q, s, imp=0) for q in (.4, .7, 1)]; pr(s, c, '첫해·2년째·3년째', [R(x) for x in z], '3년 합', R([sum(x) for x in zip(*z)]))
        pr(s, '위험: 70 %, 절감 50', R([a - d for a, d in zip(cell(0, 50, .7, s), cell(0, 50, 1, s))]), '중국산', R([-162 * V.Q[c]['US'] * (1 - LOSS[s]['US']) / 1e4 for c in C]), '가스', R([-21.8 * 1.05 * n / 1e4 for n in units(s)]))
    pr('\n모듈 공급사 3년 보증 이득 뺌 -> 넣음')
    for nm, a, up in (('75 x1.5', (75, 1.5), {}), ('후보 x1.5 둘째', (CD, 1.5), dict(two=1)), ('75 x1.5 둘째', (75, 1.5), dict(two=1)), ('75 x1.5 둘째 미국+100', (75, 1.5), dict(two=1, us_up=100))):
        for s in ('없음', '풀림'):
            z = []
            for WAR in (0, 1): z.append([cell(i, *a, s, **up) for i in (0, 2, 3)])
            WAR = 0; pr('-', nm, s, [f'{R(x)} -> {R(y)} (+{min(q - p for p, q in zip(x, y)):.1f}~{max(q - p for p, q in zip(x, y)):.1f})' for x, y in zip(*z)])
    s = '\n'.join(o); open(os.path.join(H, 'combos.md'), 'w').write('# 조합별 연 손익 (만 $)\n\n' + s + '\n')
