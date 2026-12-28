"""여섯 시장의 소매가 계단 표 (마케팅 12-27, 사용자: "저런 자료들 항상 구체적으로 알고 있어야 해").
원가나 가격이 바뀌면 다시 실행: python3 -B waterfall.py  -> waterfall.md, waterfall.json
가격은 world_target.FIGHT (유럽은 확인된 10 kg 중간값 524 유로), 비용 조건은 구매 volume_scn / sales_model, 원가는 module_cost.json 에서 바로 읽음.
유럽·영국·호주는 보증까지 맡는 유통사라 유통 몫에 보증이 들어 있음. 고정비는 3년째 1만 4,800대로 나눔."""
import json, os
import world_target as w
s, v, t = w.s, w.v, w.t
H = os.path.dirname(os.path.abspath(__file__))
PRICE = dict(w.FIGHT)
N = dict(US='미국', CA='캐나다', KR='한국', AU='호주', EU='유럽', UK='영국')
def rows(m, P):
    d = s.M[m]; pu = P * s.FX[d['cur']]; net = pu / (1 + d['vat'])
    na = 11.5 if m in ('US', 'CA') else 0
    war = 0 if m in v.DIST else v.WARRANTY[m]
    duty = d['duty'] * (w.VAR + 70 + na) * 1.1
    r = {'소매가': pu, '부가세': -(pu - net), '유통 몫': -net * d['mg'], '판촉': -net * d['mkt'], '배송·설치': -(d['log'] - war), '보증': -war, '해상 운임': -d['fr'], '관세': -duty}
    r['우리 손에 오는 돈'] = sum(r.values())
    r['부품·재료 (북미 추가 포함)'] = -(w.VAR + na)
    r['고정비를 내기 전'] = r['우리 손에 오는 돈'] + r['부품·재료 (북미 추가 포함)']
    r['고정비'] = -(w.FULL14 - w.VAR)
    r['대당 손익'] = r['고정비를 내기 전'] + r['고정비']
    assert abs(r['고정비를 내기 전'] - (w.recv(m, P) - w.VAR)) < 1, m
    return r
if __name__ == '__main__':
    T = {m: rows(m, PRICE[m]) for m in N}
    L = ['| 항목 (달러/대) | ' + ' | '.join(N.values()) + ' |', '|---|' + '---|' * 6,
         '| 현지 소매가 | ' + ' | '.join(f"{PRICE[m]:,} {s.M[m]['cur']}" for m in N) + ' |']
    for k in T['US']: L.append(f'| {k} | ' + ' | '.join(f'{T[m][k]:,.0f}'.replace('-0', '0') if abs(T[m][k]) < .5 else f'{T[m][k]:,.0f}'.replace('-', '−') for m in N) + ' |')
    q = t.Q['보통']; L.append('| 3년째 판매 대수 (가정) | ' + ' | '.join(f'{q[m]:,}' for m in N) + ' |')
    L.append('| 고정비 전 연 합계 (만 달러) | ' + ' | '.join(f"{T[m]['고정비를 내기 전'] * q[m] / 1e4:,.0f}".replace('-', '−') for m in N) + ' |')
    tot = sum(T[m]['대당 손익'] * q[m] for m in N) / 1e4
    md = '\n'.join(L); print(md); print('합계 연 만$', round(tot), 'VAR', round(w.VAR), 'FULL14', round(w.FULL14))
    open(os.path.join(H, 'waterfall.md'), 'w').write('# 여섯 시장 소매가 계단 표\n\n' + md + f'\n\n전체 연 손익 약 {tot:,.0f}만 달러.\n')
    json.dump(dict(가격=PRICE, 표={m: {k: round(x, 1) for k, x in T[m].items()} for m in N}, 연손익_만달러=round(tot)), open(os.path.join(H, 'waterfall.json'), 'w'), ensure_ascii=False, indent=1)
