"""여섯 시장 손익 표, 새 기준 (12-27): 겨루는 값, 미국·캐나다·한국 온라인 직접, 유럽·영국·호주 유통사, 국내 위탁 조립 + 간이 금형, 본사·개발 65만·상담·창고 15만 $ 포함.
실행: python3 -B compete_table.py -> compete_table.md. 물량·고정비는 breakeven/compete.py 와 full_cost.py 를 그대로 읽는다. 원가가 바뀌면 다시 돌릴 것."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(H), 'breakeven'), H]
import compete as k, breakeven as b, full_cost as f, plans3 as p
NM = dict(US='미국', CA='캐나다', KR='한국', AU='호주', EU='유럽', UK='영국'); MS = list(NM)
import json as _j, os as _o
_C = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'purchasing', 'out', 'module_cost.json')))['cutdown']
CONF = 0.0   # 본 원가 (total) 에서 더 뺄 확정 절감. 와이파이 1.55 와 송풍 1.25 는 total 530.33 에 이미 들어 있어 빼지 않음
CAND, CANDC = -_C['countable_parts'], -_C['countable_cost']   # 판정 전 후보, 부품 $ / 원가 $
SHIFT = 0.0   # 절감은 지금 본 원가 (module_cost.json total) 에서 바로 셈. 앞의 2.0 (평면 유리) 은 없앰
def table(cut0, us=1399, e=2):
    cut = cut0 - SHIFT
    n, y, T = k.run(cut, us=us, e=e, detail=1); fx = (f.fix(n, '위탁', 650000, 1, 0) + k.CS) / n
    R = {m: p.rows(m, T[m][0], '직접' if m in b.OWN else '매장', cut, fx) for m in MS}
    o = [f'### 절감 {cut0} $, 미국 {us:,} $, 탄력성 {e}: {n:,.0f}대, 연 {y}만 $, 고정비 연 {fx * n / 1e4:.0f}만 $ (대당 {fx:.0f})', '',
         '| $/대 | ' + ' | '.join(NM.values()) + ' |', '|' + '---|' * 7]
    for r in R['US']: o.append(f'| {r} | ' + ' | '.join(f'{R[m][r]:,.0f}' if isinstance(R[m][r], (int, float)) else str(R[m][r]) for m in MS) + ' |')
    o.append('| 고정비 내기 전 | ' + ' | '.join(f'{T[m][2]:,.0f}' for m in MS) + ' |')
    o.append('| 연 대수 | ' + ' | '.join(f'{T[m][1]:,.0f}' for m in MS) + ' |')
    chk = sum(R[m]['대당 손익'] * T[m][1] for m in MS) / 1e4; assert abs(chk - y) < 1.5, (chk, y)
    return '\n'.join(o)
if __name__ == '__main__':
    o = [f'# 여섯 시장 손익, 새 기준\n\n원가 {b.w.FULL30:.1f}, 변동비 {b.w.VAR:.1f}. 모두 어림, 견적 없음.\n']
    for c in (CONF, CANDC, 56, 100): o.append(table(c) + '\n')
    o.append('## 고정비를 내기 전 손해가 없는 부품·재료비 (북미 전용 부품 11.5 $ 뺀 공통 기준)\n')
    for m in MS:
        P = 1399 if m == 'US' else k.b.UP[m] if m in b.OWN else k.W[m]
        c = next((x for x in range(-300, 400) if b.con(m, P, '직접' if m in b.OWN else '매장', x) >= 0), None)
        o.append(f'- {NM[m]} {P:,}: {b.w.VAR - c:.0f} (지금 {b.w.VAR:.0f} 와 차이 {-c:+d})')
    o.append('\n## 전체 본전에 필요한 절감 -> 목표 부품·재료비\n')
    for us in (1399, 1499):
        for e in (2, 4): x = k.need(us=us, e=e); o.append(f'- 미국 {us:,}, 탄력성 {e}: 절감 {x + SHIFT:.0f} -> {b.w.VAR - x:.0f} $')
    # 조건부: R290 누설 안전 비용 (서비스 service/out10/recover.json, 2027-01-01, 사용자 결정 전). 만 $/판매 한 해분 (보통, 나쁨). 본 손익에 넣지 않음
    LEAK = {'가+ 누설 의심으로 접수한 방문은 모두 무료, 전화 확인 뒤 (기준, 카드용)': (22.2, 67.0), '가 확인된 때만 무료, H07 두 번 안내로 온 방문도 무료 (법률 조건)': (20.0, 56.0), '나 첫 방문 모두 무료': (23.7, 72.6)}
    Y = [k.run(CONF - SHIFT, us=u, e=e, detail=1)[1] for u in (1399, 1499) for e in (2, 4)]; lo, hi = min(Y), max(Y)
    o.append(f'\n## 조건부: 누설 안전 비용 (확정 절감 {CONF:.0f} $, 지금 연 {lo:.0f}만 ~ {hi:.0f}만 $)\n')
    for n, (x, z) in LEAK.items(): o.append(f'- {n}: 보통 {lo-x:.0f}만 ~ {hi-x:.0f}만' + (f', 나쁨 {lo-z:.0f}만 ~ {hi-z:.0f}만' if z else '') + ' $')
    o.append('- 조건부 고정비, 연 만 $ (위 값에 없음, 구매 어림): 보수 모듈 재고·보관 53개 0.35~0.6, 교환해 줄 완제품 (판매용 안전 재고에서) 약 0.1, 문 방향 재고 0.33~0.98 → 합 0.8~1.7')
    o.append('- 조건부: 교환 대신 절반이 환급을 고르면 연 3.1만 $, 고쳐 되판 값을 빼면 2.0만 $ (대당 US 4.9/2.8, CA 2.2/2.0, KR 1.6/0.9, AU 2.0/2.0, UK 2.9/2.6, EU 0.1/0.1)')
    o.append('- 조건부: 유럽·영국 의무 부품을 한국에서 보내는 값: 달마다 모아 보내기 연 약 0.14만 $ (영국 0.4, 유럽 1.6 $/대), 하나씩 특송 약 0.5만 $ (2.4 $/대)')
    o.append('- 조건부: 2년 뒤 법정 무상 수리가 높음 (고장률 3배, 청구 100 %) 이면 연 약 3.2만 $ 더; 유통사가 절반 내면 약 0.8만 $ 덜 (보통 1.6만 $ 는 본 손익에 있음)')
    o.append('- 조건부: 통신 기능의 온 비용, 웹앱 하나 (판매하는 해의 보안 연 3만 $ 는 고정비에 이미 있음): 2032 로 시작해 해마다 늘리면 연 4.2만~11.8만 $ (대당 4.7~13.2), 2037-12-31 고정이면 5.0만~13.4만 $ (5.6~15.0) → 연 적자 104만~132만 / 105만~133만')
    o.append('- 압축기 10년 부품 보증 (수명 시험 뒤): 유럽·영국·호주 대당 2.5 → 2.9 $, 여섯 시장 합 연 약 1.8만 $ (위 값에 없음)')
    s = '\n'.join(o) + '\n'; open(os.path.join(H, 'compete_table.md'), 'w').write(s); print(s)
