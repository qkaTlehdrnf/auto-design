"""누설 비용 세 안 x 보통 고장 숙박비 (회사가 냄 / 안 냄). 실행: python3 -B leak_stay.py. 서비스 e31_switch.py, stay_normal.py 값 (모두 가정). 2번 줄 위에 쌓음, 와이파이 유지, 절감 17 $."""
import json, os, stack_base as B, latest_pnl as L
V = B.V; MS = B.MS; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'service', 'out10')
st = json.load(open(H + '/stay_normal.json')); E = json.load(open(H + '/e31_switch.json')); Q0 = dict(미국=4900, 캐나다=590, 한국=1310, 호주=1050, 유럽=450, 영국=1640); N = dict(US='미국', CA='캐나다', KR='한국', AU='호주', EU='유럽', UK='영국')
def stay(c):   # 대당 $; 시장 몫은 stay_normal 의 비율
    a, b = st['E31 ' + c], st['E50 ' + c]; t = E[c + ' (선 끊김을 따로 가림)']['만달러']['숙박']; s = sum(a['시장'].values())
    return {m: (t * a['시장'][N[m]] / s + b['시장'][N[m]]) * 1e4 / Q0[N[m]] for m in MS}
NL = (.8, 11.7)   # 누설이 아니었던 E31 집 (인증 155-6절, 법률 44-7절, 서비스 e31_switch.py): 모듈·공임·냉매 점검, 선 고침, 보증 안, 업체 회수를 회사가 냄. 한 해분 9,940대 만 $. 보증 안 .19 는 2번 줄 LPONE 과 겹침 (바닥 연 약 .1, 반올림 안)
# 보증 뒤 E31 집의 모듈 값 받는 방식. 샌 집만 세므로 NL 과 안 겹침. 검사 = 검사 뒤 청구, 그자리 = 스위치 닫힘 + 가스 0 이면 그날 무료 (법률 44-8절, 기본), 모두 = 까닭과 상관없이 무료
PAY = {'검사': (0, 0), '그자리': (3.9, 25.2), '모두': (11.1, 35.9)}; W = PAY[os.environ.get('PAY', '그자리')]; FIRE = (0, 14.9 if os.environ.get('FIRE') == '1' else 0)   # 소방 출동비 청구를 회사가 냄 (법률 45절, 서비스). 보통 .2 는 2번 줄 LPONE 에 이미 있음. 24시간 전화가 신고를 30 % 로 줄이면 나쁨 4.5
OFF = (.6, 2.4)   # 수리를 미루는 E31 집의 모듈만 떼기 (서비스; 막이 판 묶음 값 포함, 구매의 판 묶음 줄을 또 더하지 말 것)
FALSE = tuple(map(sum, zip(NL, W, FIRE, OFF)))
FO3 = (18.2 + (3.3 if FIRE[1] else 0), 23.3) if os.environ.get('FO3') == '1' else (0, 0)   # 헛열림이 나쁨 (해마다 .10 %, 84집, 22.4만) 의 세 배 (250집, 67.3만) 일 때 더 드는 것: 숙박 아닌 것, 숙박 (한 해분 만 $). 기본은 안 넣음
OPT = {'가': (20.0, 56.0), '가+': (22.2, 67.0), '나': (23.7, 72.6)}
if __name__ == '__main__':
    S = [stay('보통'), stay('나쁨')]; print('숙박 대당', [{m: round(x, 1) for m, x in s.items()} for s in S])
    for lab, K in (('바닥', B.keep(1)), ('쌓기', B.ONE)):
        r = B.rng(1, [K]); print(lab, '2번 줄', [round(-x) for x in r[::-1]])
        for n, v in OPT.items():
            for h in (0, 1):
                o = []
                for z in (0, 1):
                    per = {m: L.LK10[m] * (v[z] + FALSE[z] + z * (FO3[0] + h * FO3[1])) / L.LEAK10 + h * S[z][m] for m in MS}
                    y = [B.Y(1, K, u=u, e=e) - x - sum(V.Q[u, e][m] * K[m] * per[m] for m in MS) / 1e4 for u, e in B.C4 for x in B.F2(1)]
                    d = B.unit(1, K)[1]['US'] - per['US']; o.append(f'{-max(y):.0f}~{-min(y):.0f} 미국 {d:.0f} (늘어남 연 {sum(V.Q[1399, 2][m] * K[m] * per[m] for m in MS) / 1e4:.1f}, 미국 {per["US"]:.1f})')
                print('  ', n, '숙박 냄' if h else '안 냄', '| 보통', o[0], '| 나쁨', o[1])
