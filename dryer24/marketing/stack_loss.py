"""쌓기 키트를 못 팔 때 잃는 판매와 돈. 실행: python3 -B stack_loss.py. 쌓는 집 비율과 잃는 몫은 모두 가정 (공개 자료를 여섯 시장에서 못 찾음)."""
import latest_levers as V
S = dict(US=(.4, .7), CA=(.4, .7), KR=(.3, .6), AU=(.2, .4), EU=(.2, .4), UK=(.15, .3))   # 살 사람 가운데 세탁기 위에 놓으려는 집 (가정)
G = (.5, .9)        # 그 가운데 쌓을 수 없으면 안 사는 몫 (가정)
OPEN = (.2, .4)     # 키트가 열린 뒤 설치 조건표를 채우는 집의 몫 (가정; Miele·Bosch 는 자기 제품끼리만)
def loss(end, op=0): return {m: S[m][end] * G[end] * (1 - op) for m in S}
def money(L, cut, i=0):
    r = []
    for u, e in V.L.C4:
        q = V.Q[u, e]; r.append({m: -q[m] * L[m] * V.con(m, V.P0(m, u), cut, i) / 1e4 for m in S})
    return r
for nm, op in (('키트 없음', (0, 0)), ('조건표로 연 뒤', (OPEN[1], OPEN[0]))):
    for end in (0, 1):
        L = loss(end, op[end]); q = V.Q[1399, 2]
        print(nm, '낮음' if not end else '높음', {m: f'{x:.0%} {q[m]*x:.0f}대' for m, x in L.items()}, '합', round(sum(q[m] * L[m] for m in S)))
        for c in (V.t.CONF, 75):
            M = money(L, c); print('   절감', c, '미국', [round(x['US'], 1) for x in M], '나머지', [round(sum(x.values()) - x['US'], 1) for x in M], '합', [round(sum(x.values()), 1) for x in M])
print('미국 1 % =', [round(V.Q[u, e]['US'] * .01 * V.con('US', V.P0('US', u), V.t.CONF, 0) / 1e4, 2) for u, e in V.L.C4])
