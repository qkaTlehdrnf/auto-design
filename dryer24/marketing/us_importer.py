"""미국인이 지배하는 회사가 사서 수입할 때의 미국 대당 값 (법률 28절). 실행: python3 -B us_importer.py. 그 회사 몫은 가정 (소매가의 %), 견적 없음.
그 회사가 우리에게 내는 값 P = (1,399 - 판매 수수료·광고·배송·보증·운임 - 회사 몫) / 1.25. 관세 25 % 는 그 회사가 실제로 산 값 P 에 매긴다고 봄."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import stack_base as B, latest_levers as V, plans3 as p
r = p.rows('US', 1399, '직접', V.t.CONF - V.S, 0); duty = -r['운임·관세'] - 70; pool = r['우리 손에 오는 돈'] + duty
f1, s1 = B.unit(0, B.keep(1))[1]['US'], B.unit(0, B.ONE)[1]['US']; m1 = V.con('US', 1399, V.t.CONF, 0)
q = V.Q[1399, 2]['US']; qf = q * B.keep(1)['US']; own = lambda n, a: a[0] + a[1] * n / 1e4   # 우리가 수입할 때 드는 미국 몫 (만 $): 고정 + 대당 수수료
print('지금 관세', round(duty), '대수', round(q), round(qf), '한 대 더', round(m1), '1번 줄 쌓기 됨/바닥', s1, f1)
for w in (.05, .08, .10, .15):
    M = 1399 * w; P = (pool - M) / 1.25; d = P - (pool - duty)
    print(f'{w:.0%}', '몫', round(M), '사는 값', round(P), '관세', round(P * .25), '대당 변화', round(d), '1번 줄 쌓기 됨/바닥', round(s1 + d), round(f1 + d), '한 대 더 17/75', round(m1 + d), round(V.con('US', 1399, 75, 0) + d),
          '연 만 $ 쌓기 됨/바닥', round(d * q / 1e4), round(d * qf / 1e4), '자기 수입 비용을 안 내는 몫 빼면', [f'{(-d) * n / 1e4 - own(n, (13, 3)):.0f}~{(-d) * n / 1e4 - own(n, (5, 2)):.0f}' for n in (q, qf)])
