"""구매 검토 (12-27 oh_contract_review.md) 를 넣은 다시 계산. 실행: python3 -B full_cost.py -> full_cost.md
위탁: 가공비 39 $/대 + 관리 20만 + 셋업 7.5만/5년 + 공장 심사 1.5만. 빠졌던 비용: 본사·개발 50만/80만, 이자 6.6만 (물량 비례), 제조물 책임 보험 4만.
간이 금형: 금형값 37.5 %, 금형 부품값 +7.5 % (금형으로 만드는 부품을 대당 140 $ (구매 12-27) 로 가정)."""
import os, breakeven as b
v = b.v
def fix(n, make='위탁', hq=500000, soft=0, bn=1):
    if make == '위탁': c = 39 * n + 200000 + 15000 + 15000 + v.CERT / 5 + v.TOOL_PARTS / 5 + v.SERVICE_FIX_YR + 48000 + 40000   # +4.0만/년 = 위탁 때 우리 소유 설비 20.1만 (예비 20 % 포함) / 5년, 39 $ 가공비에는 없음 (구매·생산기술 12-27, mfg/dryer24_process_pack.xlsx)
    else: c = v.fix_yr(n) - v.OH_FIX_YR + 840000      # 우리 공장 (구매 어림 84만)
    if soft: c += -v.TOOL_PARTS * .625 / 5 + 140 * .075 * n
    return c + hq + 66000 * n / 14800 + 40000 + (b.SALES if bn else 0)
def run(cut=15, make='위탁', hq=500000, soft=0, **k):
    T, n, g, _, _ = b.mix(cut, **k); return n, round(g - fix(n, make, hq, soft, k.get('bn', 0)) / 1e4)
if __name__ == '__main__':
    o = []
    def pr(*a): print(*a); o.append(' '.join(map(str, a)))
    pr('연 만 $, 3년째. [본사·개발 0 / 50만 / 80만]')
    H3 = (0, 500000, 800000)
    for nm, k in {'우리 공장, 건물 3000': dict(make='우리', bn=3000), '위탁, 건물 3000': dict(bn=3000), '위탁 + 간이 금형, 건물 3000': dict(bn=3000, soft=1), '위탁 + 간이 금형, 건물 0': dict(soft=1),
                  '위탁 + 간이 금형, 건물 5000': dict(bn=5000, soft=1), '위탁 + 간이 금형, 건물 3000, 온라인 100 %': dict(bn=3000, soft=1, online=1.0), '위탁 + 간이 금형, 건물 3000, 온라인 50 %': dict(bn=3000, soft=1, online=.5),
                  '위탁 + 간이 금형, 건물 3000, 중국산 판정': dict(bn=3000, soft=1, china=1), '위탁 + 간이 금형, 건물 3000, 가스 센서': dict(bn=3000, soft=1, extra=21.8)}.items():
        for c in (15, 56): pr(f'- {nm}, 절감 {c}:', ' / '.join(f'{run(c, hq=h, **k)[1]:+d}' for h in H3), f'({run(c, **k)[0]:,.0f}대)')
    pr('\n본전이 되는 미국 온라인 대수 (위탁 + 간이 금형, 본사 50만 / 80만)')
    for c in (15, 56):
        for bn in (0, 3000, 5000):
            pr(f'- 절감 {c}, 건물 {bn}:', [next((round(x * 70) for x in range(10, 400) if run(c, hq=h, soft=1, bn=bn, online=x / 100)[1] >= 0), None) for h in H3[1:]])
    pr('\n첫해·2년째·3년째 (위탁 + 간이 금형, 건물 3000, 본사 50만):', {c: [run(c, soft=1, bn=3000, ramp=r)[1] for r in (.4, .7, 1)] for c in (15, 56)})
    pr('본전에 필요한 절감 (위탁 + 간이 금형, 건물 3000), 본사 50만 / 80만:', [next(c for c in range(0, 200) if run(c, hq=h, soft=1, bn=3000)[1] >= 0) for h in H3[1:]])
    open(os.path.join(b.H, 'full_cost.md'), 'w').write('# 빠진 비용까지 넣은 손익\n\n' + '\n'.join(o) + '\n')
