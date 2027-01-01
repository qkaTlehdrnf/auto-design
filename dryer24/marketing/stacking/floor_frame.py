"""바닥에 서는 받침틀이 쌓기 가치를 얼마나 되찾나. 실행: python3 -B stacking/floor_frame.py. 되찾는 비율은 모두 가정."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stack_base as B
R = dict(US=(.2,.4,.6), CA=(.2,.4,.6), KR=(.15,.3,.5), AU=(.2,.4,.6), EU=(.15,.3,.45), UK=(.1,.25,.4))
K = B.keep(1); q = B.V.Q[1399, 2]
def KK(j): return {m: 1 - (1 - K[m]) * (1 - R[m][j]) for m in B.MS}
for i in (0, 2, 3):
    print('줄', i+1, [round(B.Y(i, KK(j)) - B.Y(i, K), 1) for j in range(3)], '미국만', [round(B.Y(i, {**K, 'US': KK(j)['US']}) - B.Y(i, K), 1) for j in range(3)])
for j in range(3): d = {m: round(q[m]*(KK(j)[m]-K[m])) for m in B.MS}; print('대수', d, sum(d.values()))
print('잃은 몫 100% 되찾음', round(B.Y(0, B.ONE)-B.Y(0, K), 1))
for c in (16.7, 75): print('절감', c, '적자/이익', [tuple(round(x) for x in B.rng(0, [k], cut=c, kq=1.5 if c==75 else 1)) for k in (K, KK(1), KK(2))])
# 틀 한 개의 돈 (달러): 소매가, 유통·결제 몫, 배송 (14 kg 상자), 원가 18~25, 관세는 원가의 25 % 가정
for p in (99, 129, 149): print(p, [round(p*(1-s) - ship - c*1.25) for s, ship, c in ((.3,40,25),(.25,30,21.5),(.2,22,18))])
# 틀 설치 집의 고장 방문 추가, 대당 $ (서비스 service/floor_frame_visit.py, 고장 3배; BAD = 벨트·롤러·펠트도 내려야 할 때)
W = dict(US=13, CA=13, KR=7, AU=19, EU=19, UK=19); BAD = dict(US=18, CA=18, KR=9, AU=26, EU=26, UK=26)
print('틀 집 한 대당 추가 방문비', {m: round(x,1) for m,x in W.items()})
for j in range(3):
    c = sum(q[m]*(KK(j)[m]-K[m])*W[m] for m in B.MS)/1e4
    print('추가 방문비 연 만', round(c,2), '뺀 값 1/3/4줄', [round(B.Y(i, KK(j))-B.Y(i, K)-c,1) for i in (0,2,3)])
for i in (0, 2, 3):
    for j in (0, 1):
        c = sum(q[m]*(KK(j)[m]-K[m])*W[m] for m in B.MS)/1e4
        print('줄', i+1, '벽장 불합격·확정 전' if j == 0 else '벽장 합격', {x: [round(y - c*(1.5 if x == 75 else 1)) for y in B.rng(i, [KK(j)], cut=x, kq=1.5 if x == 75 else 1)] for x in (16.7, 75)}, '틀 없음', {x: [round(y) for y in B.rng(i, [K], cut=x, kq=1.5 if x == 75 else 1)] for x in (16.7, 75)})
print('쌓기 됨 표에 빠진 방문비 연 만', {k: round(sum(q[m]*B.S[m][1]*W[m] for m in ms)/1e4, 1) for k, ms in (('미국·한국 (우리 몫)', ['US','KR']), ('여섯 시장', B.MS))})
for j in range(3):
    c = sum(q[m]*(KK(j)[m]-K[m])*BAD[m] for m in B.MS)/1e4; print('나쁜 경우 뺀 값', [round(B.Y(i, KK(j))-B.Y(i, K)-c,1) for i in (0,2,3)])
print('쌓기 됨, 나쁜 경우', {k: round(sum(q[m]*B.S[m][1]*BAD[m] for m in ms)/1e4, 1) for k, ms in (('미국·한국', ['US','KR']), ('여섯', B.MS))})
