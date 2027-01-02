"""바닥 설치 전용 (쌓기 없음) 을 기본으로 한 손익과 쌓기를 풀 가치. 실행: python3 -B stack_base.py. 쌓는 집 비율과 안 사는 몫은 모두 가정, 견적 없음."""
import latest_levers as V
NM = V.NM; MS = V.MS; C4 = V.L.C4
S = dict(US=(.4, .6, .7), CA=(.4, .6, .7), KR=(.3, .5, .6), AU=(.2, .35, .4), EU=(.2, .35, .4), UK=(.15, .25, .3)); G = (.5, .7, .9)   # 낮음, 가운데, 높음
ONE = {m: 1 for m in MS}; DOWN = 3.0   # 이미 쌓은 집 내리기 방문, 처음 한 번 무료 (서비스 2027-01-01, 연 만 $; 나쁘면 23.1; 승강 장비 포함). 쌓기가 될 때는 0
# 바닥 자리가 없어 되가져오는 비용 (법률 25절: 사기 전 안내가 안 보였으면 전액 환불 + 왕복 운송 우리 부담). 세 번 확인 뒤에도 남는 몫 0.5 % (0.2~2), 한 건 = 배송비 x 2 + 다시 포장·검사 30 $. 모두 가정
TRIP = dict(US=100, CA=100, KR=25, AU=70, EU=60, UK=60); NOFLOOR = (.002, .005, .02)
def back(K, k=1): return sum(V.Q[1399, 2][m] * K[m] * NOFLOOR[k] * (2 * TRIP[m] + 30) for m in MS) / 1e4
down = lambda i, K: 0 if K is ONE else (DOWN if i >= 3 else 0) + (back(K) if i >= 1 else 0)
def keep(j, open_=0): return {m: 1 - S[m][j] * G[j] * (1 - open_) for m in MS}
def Y(i, K, cut=V.t.CONF, u=1399, e=2, F=None, kq=1):
    q = V.Q[u, e]; g = sum(q[m] * K[m] * kq * V.con(m, V.P0(m, u), cut, i) for m in MS)
    return (g - V.FIX0 - V.rowpar(i)[1] * 1e4) / 1e4 - down(i, K)
def F2(i): F = V.L.ST[i][2]; return (F[0] - sum(F) / 2, F[1] - sum(F) / 2)   # 비용 폭
def rng(i, Ks, **a):
    r = [Y(i, K, u=u, e=e, **a) - x for K in Ks for u, e in C4 for x in F2(i)]; return min(r), max(r)
def need(i, K):
    r = [next(c for c in range(0, 700) if Y(i, K, cut=c, u=u, e=e) - x >= 0) for u, e in C4 for x in F2(i)]; return min(r), max(r)
def unit(i, K):
    q = {m: V.Q[1399, 2][m] * K[m] for m in MS}; n = sum(q.values()); fx = (V.FIX0 + V.rowpar(i)[1] * 1e4 + down(i, K) * 1e4) / n
    return n, {m: round(V.con(m, V.P0(m), V.t.CONF, i) - fx) for m in MS}
if __name__ == '__main__':
    K = [keep(j) for j in range(3)]
    print('잃는 몫', {m: [f'{1-k[m]:.0%}' for k in K] for m in MS}, '대수', {m: [round(V.Q[1399, 2][m] * k[m]) for k in K] for m in MS}, [round(sum(V.Q[1399, 2][m] * k[m] for m in MS)) for k in K])
    print('계획 범위 대수(가운데)', [round(sum(V.Q[c][m] * K[1][m] for m in MS)) for c in C4])
    for i in range(5):
        n, d = unit(i, K[1]); f = lambda t: f'{-t[1]:.0f}~{-t[0]:.0f}'
        print(i + 1, d, '적자 가운데', f(rng(i, [K[1]])), '전체 범위', f(rng(i, K)), '쌓기 됨', f(rng(i, [ONE])), '본전 절감', need(i, K[1]))
    print('되가져오기 연 만 $', [round(back(K[1], k), 2) for k in range(3)], '건수', [round(sum(V.Q[1399, 2][m] * K[1][m] for m in MS) * x) for x in NOFLOOR])
    print('풀 가치 (연 만 $): 다 되찾음 / 조건표 30 % 만')
    for i in (0, 2, 4):
        for c in (V.t.CONF, V.t.CANDC, 75):
            r = [[Y(i, ONE, cut=c, u=u, e=e) - Y(i, k, cut=c, u=u, e=e) for u, e in C4] for k in K]
            h = [[Y(i, keep(j, .3), cut=c, u=u, e=e) - Y(i, K[j], cut=c, u=u, e=e) for u, e in C4] for j in range(3)]
            print(' ', i + 1, c, [f'{min(x):.0f}~{max(x):.0f}' for x in r], [f'{min(x):.0f}~{max(x):.0f}' for x in h])
    print('1번 본전 대수배 (쌓기 없는 지금 물량 기준)', {c: [next((x / 20 for x in range(10, 400) if Y(0, K[1], cut=c, u=u, e=e, kq=x / 20) >= 0), None) for u, e in C4] for c in (V.t.CONF, V.t.CANDC, 75)})
    print('조합 1번/3번 75x1.5', [rng(i, [K[1]], cut=75, kq=1.5) for i in (0, 2)])
    for d in (1, 3, 5, 10):   # 모든 제품에 대당 d $ 를 더 써서 다 푸는 경우 순이익
        print('대당', d, [round(min(Y(0, ONE, cut=V.t.CONF - d, u=u, e=e) - Y(0, k, u=u, e=e) for u, e in C4)) for k in K])
