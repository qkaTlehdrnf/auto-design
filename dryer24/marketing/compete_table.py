"""여섯 시장 손익 표, 새 기준 (12-27): 겨루는 값, 미국·캐나다·한국 온라인 직접, 유럽·영국·호주 유통사, 국내 위탁 조립 + 간이 금형, 본사·개발 65만·상담·창고 15만 $ 포함.
실행: python3 -B compete_table.py -> compete_table.md. 물량·고정비는 breakeven/compete.py 와 full_cost.py 를 그대로 읽는다. 원가가 바뀌면 다시 돌릴 것."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(H), 'breakeven'), H]
import compete as k, breakeven as b, full_cost as f, plans3 as p
NM = dict(US='미국', CA='캐나다', KR='한국', AU='호주', EU='유럽', UK='영국'); MS = list(NM)
SHIFT = 2.0  # 절감은 평면 유리 전 원가 (531.6, 변동비 452.6) 에서 센다. 평면 유리 2.0 (QA 유리 조건 뒤, 12-27) 은 구매 원가에 이미 들어가 두 번 세지 않게 뺌 (적자 보고서 final.py 와 같은 방식)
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
    for c in (2.0, 16.7, 56, 100): o.append(table(c) + '\n')
    o.append('## 고정비를 내기 전 손해가 없는 부품·재료비 (북미 전용 부품 11.5 $ 뺀 공통 기준)\n')
    for m in MS:
        P = 1399 if m == 'US' else k.b.UP[m] if m in b.OWN else k.W[m]
        c = next((x for x in range(-300, 400) if b.con(m, P, '직접' if m in b.OWN else '매장', x) >= 0), None)
        o.append(f'- {NM[m]} {P:,}: {b.w.VAR - c:.0f} (지금 {b.w.VAR:.0f} 와 차이 {-c:+d})')
    o.append('\n## 전체 본전에 필요한 절감 -> 목표 부품·재료비\n')
    for us in (1399, 1499):
        for e in (2, 4): x = k.need(us=us, e=e); o.append(f'- 미국 {us:,}, 탄력성 {e}: 절감 {x + SHIFT:.0f} -> {b.w.VAR - x:.0f} $')
    s = '\n'.join(o) + '\n'; open(os.path.join(H, 'compete_table.md'), 'w').write(s); print(s)
