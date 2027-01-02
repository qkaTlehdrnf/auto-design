"""[결정 끝 2027-01-02: 빼기. 그 뒤 원가·고정비가 이미 와이파이 없는 값이라 다시 돌리면 틀림] 와이파이 세 안의 연 적자 (만 $, 3년째, 절감 16.7). 실행: python3 -B wifi_three.py. 비용은 구매 wifi_three_cost.md (판매 5년에 나눈 연 값), 판매 감소는 가정. 다 에는 읽기 메뉴 상담 대당 0.9 $ (나쁨 4.6, 서비스) 가 들어 있음.
본 손익 1번 줄에서 이미 든 보안 연 3만과 통신 부품 (0.5~1.2 $/대) 을 먼저 빼고, 안마다 온 비용을 넣는다. 나·다 는 원격 시작과 끝 알림이 없으므로 같은 판매 감소를 준다."""
import stack_base as B, latest_levers as V
NAC = ('US', 'CA'); PART = (.5, 1.2)
# 구매 wifi_three_cost.md (법률 26절 반영). 가1 EU 만 2037·나머지 2032 시작, 가2 모두 2037. 다 = EU 사이버복원력법이 남을 때, 다' = 빠질 때. 다 에는 읽기 메뉴 상담 대당 .9~4.6 $ 를 더함
COST = {1: {'가1': (10.2, 23.9), '가2': (10.5, 26.1), '나': (7.9, 17.1), '다': (1.8, 5.8), "다'": (.9, 4.3)}, 0: {'가1': (9.8, 22.0), '가2': (10.1, 23.4), '나': (7.6, 15.9), '다': (1.6, 4.7), "다'": (.7, 3.2)}}
def loss(op, plan, x=0, ms=NAC, cut=V.t.CONF, ck=None):
    K = B.ONE if op else B.keep(1); K = {m: K[m] * (1 - (x if m in ms else 0)) for m in V.MS}; r = []
    for j in (0, 1):
        for u, e in B.C4:
            q = V.Q[u, e]; g = sum(q[m] * K[m] * V.con(m, V.P0(m, u), cut + PART[j], 0) for m in V.MS)
            r.append(-((g - V.FIX0) / 1e4 + 3 - (ck or COST[op][plan])[j]))
    return r
def be(op, plan, ref='가1', ms=NAC, cut=V.t.CONF, ck=None):   # 같은 비용 쪽끼리 견줌
    a = loss(op, ref, 0, ms, cut); out = []
    for i in range(8): out.append(next((x / 200 for x in range(0, 200) if loss(op, plan, x / 200, ms, cut, ck)[i] >= a[i]), None))
    return out
s = lambda r: f'{min(r):.0f}~{max(r):.0f}'
if __name__ == '__main__':
    for op in (0, 1):
        print('쌓기 됨' if op else '바닥 전용')
        for p in ('가1', '가2'): print(' ', p, s(loss(op, p)))
        for p in ('나', '다', "다'"): print(' ', p, {f'{x:.0%}': s(loss(op, p, x)) for x in (0, .1, .2, .3)}, '모든 시장', {f'{x:.0%}': s(loss(op, p, x, V.MS)) for x in (.1, .2)}, '| 가1 과 같아지는 북미 감소', be(op, p), '모든', be(op, p, ms=V.MS))
        print('  절감 75 다', be(op, '다', cut=75))
        print('  이득 가1-다', s([a - b for a, b in zip(loss(op, '가1'), loss(op, '다'))]), '가1-나', s([a - b for a, b in zip(loss(op, '가1'), loss(op, '나'))]), '나-다', s([a - b for a, b in zip(loss(op, '나'), loss(op, '다'))]))
