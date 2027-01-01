"""판매가·판매 방식·물량을 함께 바꾸는 세 안 (마케팅 12-27, 코디네이터 요청). 여섯 시장 모두 포함. 실행: python3 -B plans3.py -> plans3.md
절감 세 경우 (구매 확인 12-27 06:22 KST, 견적 전): 15 = 판정 끝난 것, 56 = 후보 전부 (조건부 41 포함), 75 = 목표 (19 는 받쳐 주는 후보 없음). 표는 CUT 56.
처음 쓴 '기대 절감 75' 는 마케팅이 후보 범위를 더해 만든 값이라 폐기.
값에 따른 물량: 가)는 탄력성 2 와 4 를 함께 냄 (확인된 값 아님)."""
import os
import world_target as w, waterfall as wf
v, s, t = w.v, w.s, w.t
Q0 = t.Q['보통']; BASE = w.FIGHT; CUT = 56; CUTS = (0, 15, 56, 75); N = wf.N
UP = dict(US=1499, CA=1299, KR=949000, AU=1249, EU=779, UK=749)
WAR10 = {}   # 2027-01-01: 구매 volume_scn.WARRANTY 가 10 kg 확정 값 (서비스, 고장 3배) 이 되어 그대로 읽음
DUE = {m: .1 * v.WARRANTY[m] for m in ("AU", "EU", "UK")}   # 유통사에서 못 돌려받는 몫: 10 kg 충당금의 10 % (가정)
LAWX = dict(AU=16.7, EU=2.3, UK=5.1)   # 2년 보증 뒤 법정 기간에 우리가 낼 몫 (서비스 statutory.py 2027-01-01, 고장률 2배, 청구 50 %, 우리가 모두 낼 때): 누설 AU 6.0, EU 0.6, UK 1.4 + 그 밖 무상 수리 10.7, 1.7, 3.7
QC = dict(CA=10.0)   # 퀘벡 5년 법정 보증 (부품·공임·운송, 2026-10-05 시행): 퀘벡 대당 순증 44 $ (서비스 12-28, 고장률 2배) x 캐나다 물량의 22 % (인구 비율 가정). 직접 판매일 때만
def rows(m, P, kind, cut, fixu):
    d = s.M[m]; b = w.x.BASE[m]; pu = P * s.FX[d['cur']]; net = pu / (1 + d['vat']); na = 11.5 if m in ('US', 'CA') else 0; V = w.VAR - cut
    duty = d['duty'] * (V + 70 + na) * 1.1
    if kind == '매장': mg, ad, log, war = net * d['mg'], net * d['mkt'], d['log'] - (0 if m in v.DIST else v.WARRANTY[m]), (LAWX.get(m, 0) + DUE.get(m, 0) if m in v.DIST else WAR10.get(m, v.WARRANTY[m]))
    else: mg, ad, log, war = net * .10, net * .12, w.DELIV[m] + net * .03, WAR10.get(m, v.WARRANTY[m]) + QC.get(m, 0)
    r = {'소매가': pu, '부가세': net - pu, '유통 몫·판매 수수료': -mg, '광고·판촉': -ad, '배송·설치·반품': -log, '보증': -war, '운임·관세': -d['fr'] - duty}
    r['우리 손에 오는 돈'] = sum(r.values()); r['부품·재료'] = -(V + na); r['고정비'] = -fixu
    r['대당 손익'] = r['우리 손에 오는 돈'] + r['부품·재료'] + r['고정비']
    return r
def fixed(n, kind): return v.fix_yr(n) + (200000 if kind == '직접' else 0)
def plan(price, kind, q, cut):
    n = sum(q.values()); f = fixed(n, kind) / n; T = {m: rows(m, price[m], kind, cut, f) for m in N}
    return T, sum(T[m]['대당 손익'] * q[m] for m in N) / 1e4
sc = lambda q, k: {m: x * k for m, x in q.items()}
el = lambda e: {m: Q0[m] * (UP[m] * 1.0 / BASE[m]) ** -e for m in Q0}
def need(price, kind, q):
    a, b = plan(price, kind, q, 0)[1], plan(price, kind, q, 100)[1]; return a / (a - b) * 100
def bev(price, kind, cut):   # 본전이 되는 물량 배수
    for k in [i / 100 for i in range(30, 601)]:
        if plan(price, kind, sc(Q0, k), cut)[1] >= 0: return k
PL = {'가. 값을 경쟁품 위쪽으로 올리고 매장에서 팔기': (UP, '매장', Q0), '나. 값을 경쟁품 위쪽으로 올리고 온라인으로 직접 팔기 (물량은 70 %)': (UP, '직접', sc(Q0, .7)), '다. 물량을 3만 대로 늘려 매장에서 팔기': (BASE, '매장', sc(Q0, 30000 / 14800))}
if __name__ == '__main__':
    out = [f'원가 {w.FULL30:.1f}, 변동비 {w.VAR:.1f}, 공통 절감 {CUT} 달러']
    for n, (p, k, q) in PL.items():
        T, y = plan(p, k, q, CUT); out += ['', f'## {n}', f'{sum(q.values()):,.0f}대: 절감 0/15/56/75 달러 = {"/".join(f"{plan(p, k, q, c)[1]:.0f}" for c in CUTS)}만 달러/년, 본전까지 필요한 절감 {need(p, k, q):.0f} 달러, 절감 {CUT} 에서 본전 물량 {(bev(p, k, CUT) or 0) * 14800:,.0f}대, 고정비 연 {fixed(sum(q.values()), k) / 1e4:.0f}만', '', '| 달러/대 | ' + ' | '.join(N.values()) + ' |', '|---|' + '---|' * 6, '| 현지 소매가 | ' + ' | '.join(f"{p[m]:,} {s.M[m]['cur']}" for m in N) + ' |']
        for r in T['US']: out.append(f'| {r} | ' + ' | '.join(f'{T[m][r]:,.0f}'.replace('-', '−') for m in N) + ' |')
    F = lambda p, k, q: ' / '.join(f'{plan(p, k, q, c)[1]:.0f}' for c in CUTS)
    out += ['', '## 흔들어 보기 (연 만 달러, 절감 0 / 15 / 56 / 75)', f'- 지금 계획 (지금 값, 매장, 14,800대): {F(BASE, "매장", Q0)}']
    for e in (2, 4): q = el(e); out.append(f'- 가, 값 탄력성 {e}: {sum(q.values()):,.0f}대 {F(UP, "매장", q)}')
    out.append(f'- 가, 유럽이 524 유로에만 팔리면: {F(dict(UP, EU=524), "매장", Q0)}')
    for k in (.5, .7, .8, .9, 1.0): out.append(f'- 나, 물량 {14800 * k:,.0f}대: {F(UP, "직접", sc(Q0, k))}; 지금 값이면 {F(BASE, "직접", sc(Q0, k))}')
    for k in (1.35, 30000 / 14800): out.append(f'- 다, {14800 * k:,.0f}대: {F(BASE, "매장", sc(Q0, k))}')
    out.append(f'- 다, 3만 대에서 간접비 비율 −12 달러까지 넣으면 (15+12 / 56+12): {plan(BASE, "매장", sc(Q0, 30000 / 14800), 27)[1]:.0f} / {plan(BASE, "매장", sc(Q0, 30000 / 14800), 68)[1]:.0f}')
    out.append(f'- 나 본전 물량: 절감 15 {(bev(UP, "직접", 15) or 0) * 14800:,.0f}대, 56 {(bev(UP, "직접", 56) or 0) * 14800:,.0f}대; 가: 15 {(bev(UP, "매장", 15) or 0) * 14800:,.0f}, 56 {(bev(UP, "매장", 56) or 0) * 14800:,.0f}; 다: 56 {(bev(BASE, "매장", 56) or 0) * 14800:,.0f}')
    out.append('- 유럽 폐가전 분담금 (인증 12-27, 세전 유로/대: 오스트리아 9.70 또는 0.47, 프랑스 12.85, 이탈리아 6.00, 독일 미조사): 가·다는 수입자인 유통사 몫이라 유통 몫 안에 있다고 봄. 나는 우리 몫인데 위 표에 안 들어 있음: 대당 최대 약 15 달러 (12.85 유로), 유럽 700대면 연 약 1만 달러와 등록비 연 수백 유로 추가')
    out.append(f'- 미국이 중국산으로 판정: 가 연 −113만, 나 연 −79만, 다 연 −230만 추가')
    md = '\n'.join(out); print(md); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plans3.md'), 'w').write('# 세 안 비교\n\n' + md + '\n')
    assert abs(plan(BASE, '매장', Q0, 0)[1] - w.year('매장', BASE)) < 2 and abs(plan(BASE, '직접', Q0, 0)[1] - w.year('직접', BASE, 0, 1, .12)) < 2
