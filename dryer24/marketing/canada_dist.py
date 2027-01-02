"""캐나다를 유통사가 사서 수입해 파는 길로 옮기면 (인증 124절, 법률 30절, 구매 volume_scn.IOR). 실행: python3 -B canada_dist.py. 모두 어림, 견적 없음.
비교 기준 = 지금 표의 캐나다 직접 판매 (우리 이름 수입). 값은 1,299 CAD 그대로, 물량도 그대로 둔 것."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import stack_base as B
V = B.V; p, b, L = V.p, V.b, V.L; P = V.P0('CA'); R = P * p.s.FX['CAD']; CUT = V.t.CONF - V.S; WAR = p.v.WARRANTY['CA']; QC = p.QC['CA']
D, M = b.con('CA', P, '직접', CUT), b.con('CA', P, '매장', CUT)       # 고정비 전 대당. 매장 = 유통 30 %, 광고 6 %, 배송 50, 보증 우리
NET = 3.0                                                         # 캐나다 직접 수리망 연 만 $ (volume_scn SERVICE_FIX_YR). 유통사가 보증을 맡으면 없어짐
HOME = (60, 80, 100)                                              # 두 사람 방 안 배송 110~150 - 이미 든 50. 유통사가 자기 몫에서 안 맡을 때, 4번 줄
q0 = V.Q[1399, 2]['CA']; Q = {'바닥': q0 * B.keep(1)['CA'], '쌓기': q0}
# 이름: (대당 변화 좋은 쪽, 나쁜 쪽), (연 만 $ 비용 좋은 쪽, 나쁜 쪽; - 는 절약). 압축기 5년 3.1 은 우리가 보증할 때만 2번 줄에 그대로
OP = {
 '가. 캐나다 법인을 세워 직접 판매': ((-.7, -1.5), (6.2 + .1, 12.0 + .2)),
 '나-1. 유통사가 사서 수입, 보증은 우리 (몫 30 + 10 %p)': ((M - .10 * R - QC - D,) * 2, (.2, .5)),
 '나-2. 유통사가 보증·수리까지 (몫 30 + 10~13 %p)': ((M - .10 * R + .9 * WAR - D, M - .13 * R + .9 * WAR - QC - D), (.2 - NET, .5 - NET)),
 '나-3. 구매 어림 그대로 (직접 판매 비용 + 80~95 $)': ((-80, -95), (.2, .5))}
def table():
    base = D - V.VAR_N; o = [f'지금 직접: 고정비 전 {D:.1f}, 한 대 더 팔 때 {base:.0f}. 소매 {R:.0f} $. 물량 ' + str({k: round(x) for k, x in Q.items()})]
    for n, (u, f) in OP.items():
        o.append(f'{n}: 대당 변화 {u[0]:.0f}~{u[1]:.0f}, 한 대 더 {base + u[0]:.0f}~{base + u[1]:.0f}; 연 손익 변화 ' + ', '.join(f'{k} {u[0] * q / 1e4 - f[0]:+.1f}~{u[1] * q / 1e4 - f[1]:+.1f}만' for k, q in Q.items()))
    return o
if __name__ == '__main__':
    print('\n'.join(table()))
    a, c = OP['가. 캐나다 법인을 세워 직접 판매'], OP['나-2. 유통사가 보증·수리까지 (몫 30 + 10~13 %p)']
    print('가 = 나-2 가 되는 대수', [round((a[1][i] - c[1][i]) * 1e4 / (a[0][i] - c[0][i])) for i in (0, 1)])
    s = {k: [h * q / 1e4 for h in HOME] for k, q in Q.items()}; print('4번 줄 배송 추가', s, '2~4번 줄에서 빠지는 계단·압축기 5년', {k: round((L.STAIR['CA'] + 3.1) * q / 1e4, 2) for k, q in Q.items()})
    print('캐나다를 안 팔 때 잃는/얻는 돈 1번 줄 (비교용)', {k: round(-(D - V.VAR_N) * q / 1e4 + NET, 1) for k, q in Q.items()})
