"""와이파이·앱 세 안의 손익 (연 만 $, 3년째, 절감 16.7). 실행: python3 -B wifi_case.py. 비용은 구매·서비스 어림 (2026-12-31), 견적 없음."""
import compete_table as t
k, S = t.k, t.SHIFT
C = [(u, e) for u in (1399, 1499) for e in (2, 4)]
def rng(part=0, kk=1.0): return [k.run(t.CONF - S + part, us=u, e=e, k=kk) for u, e in C]
import sys
PART = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2   # 실제로 빠지는 부품·인증 0.5~1.2 $/대 (구매 12-31: ESP32-S3 가 화면도 맡아 모듈이 다 안 빠짐)
SEC = 3.0                  # 이미 고정비에 있는 판매 중 보안 (연 만 $)
OPT = float(sys.argv[2]) if len(sys.argv) > 2 else 2032
B = (4.2, 11.8) if OPT == 2032 else (5.0, 13.4)        # 웹앱 하나, 2032 로 시작해 해마다 늘림: 빠진 몫 21만~59만 (2037 은 24.8만~66.8만) $ 를 5년 판매로 나눔 (구매·서비스 맞춤 2027-01-01, 도구 옮기기 포함)
A = (B[0] + .5, B[1] + 1)  # 앱 가게 두 곳: 앱 유지 연 0.5만~1만 더
REST = (0, 1)              # 와이파이가 없어도 남는 펌웨어 고침 의무 (가정)
base = rng(); no = rng(PART)
f = lambda v, lo, hi: f'{min(v)-hi:.0f} ~ {max(v)-lo:.0f}'
print('지금 표 (온 비용 빠짐)', f(base, 0, 0)); print('가 앱 두 가게', f(base, *A)); print('나 웹앱 하나', f(base, *B)); print('다 와이파이 없음, 판매 그대로', f([x + SEC for x in no], *REST))
sa = [n + SEC - b for n, b in zip(no, base)]; print('다의 이득: 부품·보안', [round(x, 1) for x in sa], '+ 온 비용', A)
def lost(x, us_only=0):    # 판매가 x 줄 때
    r = []
    for u, e in C:
        n, y, T = k.run(t.CONF - S + PART, us=u, e=e, detail=1); y = k.run(t.CONF - S + PART, us=u, e=e)
        r.append(y + SEC - x * sum(T[m][1] * T[m][2] for m in (('US', 'CA') if us_only else T)) / 1e4)
    return r
for u in (0, 1):
    print('북미만 줄 때' if u else '모든 시장이 같이 줄 때', {f'{x:.0%}': f(lost(x, u), *REST) for x in (.05, .1, .15, .2)})
    for nm, c in (('가', A), ('나', B)):
        be = []
        for ci, ri in ((c[0], REST[1]), (c[1], REST[0])):
            for i, (bb) in enumerate(base):
                be.append(next((x / 1000 for x in range(0, 600) if lost(x / 1000, u)[i] - ri <= bb - ci), None))
        print('  다가 ' + nm + ' 와 같아지는 판매 감소', f'{min(be):.1%} ~ {max(be):.1%}')
n, y, T = k.run(t.CONF - S, detail=1); print({m: (round(v[1]), round(v[2])) for m, v in T.items()})
