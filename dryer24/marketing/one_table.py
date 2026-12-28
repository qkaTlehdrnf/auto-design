"""구매와 맞춘 한 표 (마케팅 12-27). 실행: python3 -B one_table.py -> one_table.md
계획 기준 값 = 판매 페이지에서 확인한 10 kg 값 (유럽 524 유로). 목표 값 = 유럽만 779 유로 (근거 없음).
유통 몫, 판촉, 운임, 물류, 보증은 구매 volume_scn 과 같은 값. 손해 안 나는 변동비는 구매 정의: 관세도 원가에 따라 움직임."""
import os
import world_target as w
v, s, t = w.v, w.s, w.t
g = v.g
def be(m, P):   # 구매 정의: 공헌이익 0 인 변동비
    lo, hi = -200, 1200; na = {'US': 11.5 * 1.25, 'CA': 11.5}.get(m, 0)
    for _ in range(60):
        x = (lo + hi) / 2; s.MFG_VAR = x; s.MFG_FULL = x + 70; s.VARIANT['inverter'] = 0.0
        lo, hi = (x, hi) if s.unit(m, P, 'inverter')[2] - na > 0 else (lo, x)
    return round(lo)
def cut(price, kind='매장', ad=None):
    lo, hi = 0, 300
    for _ in range(12):
        x = (lo + hi) / 2; lo, hi = (x, hi) if w.year(kind, price, x, 1, ad) < 0 else (lo, x)
    return round(hi)
base = w.FIGHT; goal = dict(base, EU=779)
ORIGIN = dict(US=162, EU=10, UK=10)   # 인증 12-27 어림: 해외 반제품 때문에 한국산으로 인정되지 않을 때 대당 추가 관세 $ (US 는 중국산 판정; EU·UK 무관세 기준은 원문 미확인)
if __name__ == '__main__':
    N = dict(US='미국', CA='캐나다', KR='한국', AU='호주', EU='유럽', UK='영국'); q = t.Q['보통']
    ref = dict(US=1399, CA=1195, AU=1199, KR=700000, UK=449, EU=374)
    L = ['| 시장 | 구매 기준가 | 손해 안 나는 변동비 | 마케팅 계획 값 | 손해 안 나는 변동비 | 지금 변동비 %.0f 와의 차이 |' % w.VAR, '|---|---|---|---|---|---|']
    for m in N: b = be(m, base[m]); L.append(f'| {N[m]} | {ref[m]:,} | {be(m, ref[m])} | {base[m]:,} | {b} | {b - w.VAR:+.0f} |')
    L.append(f"| 유럽 (목표 값) | | | 779 | {be('EU', 779)} | {be('EU', 779) - w.VAR:+.0f} |")
    L.append('')
    L.append('**확정 기준** (반제품 해외 구매 뺌)')
    for n, p in (('계획 값 (유럽 524)', base), ('E 등급 값 (유럽 413, 독일 PKM 10 kg 한 제품; QA 가 E 계획 확정, 524 는 여러 등급이 섞인 중간값)', dict(base, EU=413)), ('목표 값 (유럽 779)', goal), ('구매 제안가', dict(g.PRICE))):
        L.append(f"- {n}: 1만 4,800대 연 {w.year('매장', p)}만 달러, 본전까지 {cut(p)} 달러; 온라인 직접 {w.year('직접', p, 0, 1, .12)}만, {cut(p, '직접', .12)} 달러")
    pr, u = v.profit(w.VAR); L.append(f'- 구매 모델 그대로 (물량 탄력성, {u:,.0f}대): 연 {pr/1e4:.0f}만 달러, 본전까지 {w.VAR - v.be_var():.0f} 달러; 제안가 {g.PRICE}')
    ex = sum(ORIGIN[m] * q[m] for m in ORIGIN) / 1e4
    # 해외 구매 1단계를 넣었을 때의 값은 12-27 02:44 KST 구매 원가 (500.5 $) 로 계산해 둔 것: 연 -174만, 본전까지 104 $
    L.append('\n**조건부** (미국 세관 사전 판정 전에는 세지 않음)')
    L.append('- 사용자 결정 (12-27 10:05 KST 카드 "사전 판정까지 보류"): 해외 반제품은 미국 사전 판정까지 0 으로 둠. 판정이 좋으면 전 시장 베트남 + 열교환기 국내로 한 번에, -4~-9 달러/대. "미국행만 한국 부품" 은 절감 연 약 5만 < 비용 5.5만~6.5만 달러라 탈락. 압축기 생산국 위험은 따로 남음')
    L.append(f'- 참고, 처음 안 (중국 포함 1단계, 옛 원가 515 달러로 계산): 한국산으로 인정되면 연 -174만 달러, 본전까지 104 달러. 인정되지 않으면 (미국 대당 +162, 유럽·영국 +10 달러) 연 {-174 - ex:.0f}만 달러, 약 174 달러')
    us = ORIGIN['US'] * q['US'] / 1e4; y0 = w.year('매장', base); k = (sum(q.values()) + .275 * q['US']) / 1e4
    L.append(f'- 압축기가 중국산이면 해외 구매를 하지 않아도 미국의 중국산 판정 위험이 중간 (인증 정정 12-27). 그렇게 되면 확정 기준에서 연 {y0 - us:.0f}만 달러, 본전까지 약 {(us - y0) / k:.0f} 달러')
    L.append(f'- 압축기 생산국 비교 (구매 어림, 견적 아님): 전 시장 비중국 1종은 대당 +3~8 달러 (+5 면 연 {5 * sum(q.values()) / 1e4:.1f}만). 미국행만 비중국은 연 약 5.7만~6만 (압축기가 두 종류가 됨, 사용자 결정 \"인버터 1종\" 과 어긋날 수 있음). 중국 공장품은 미국 위험 연 {us:.0f}만 x 판정 확률: 5 % {us * .05:.1f}만, 10 % {us * .1:.0f}만, 20 % {us * .2:.0f}만. 확률은 가정')
    L.append('- 문 방향을 잘못 산 고객의 비용 (구매 12-27: 북미 2 %, 건당 평균 213 달러, 연 3.4만 달러, 가정) 은 고정비에 들어 있음. 1~3 % 면 연 1.7만~5.1만')
    L.append(f'\n고정비: 1만 4,800대에서 대당 {v.fix_yr(14800)/14800:.0f} 달러. 직접 수리망, 보안 유지, 북미 좌·우 재고 포함 (구매 volume_scn.fix_yr 그대로). 원가 {w.FULL30:.1f} 달러 (3만 대 기준).')
    md = '\n'.join(L); print(md); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'one_table.md'), 'w').write('# 구매·마케팅 공통 표\n\n' + md + '\n')
