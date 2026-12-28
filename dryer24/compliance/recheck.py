"""설계가 바뀔 때 규제 등급·한도를 다시 판정. python3 recheck.py 용량kg 전부하kWh 반부하kWh 드럼L 냉매g 북미냉매g 응축% 버스W
숫자를 모르면 - 를 넣는다. 한도 출처: 한국 고시 2026-137, EU 2023/2533·2534, 미국 DOE 2028 (FR 2024-04766)."""
import sys
def kr(c, f, h): return 1000*(f/c**.8 + 2*h/(c/2)**.8)/3
def eei(c, f, h): return 100*(.24*f+.76*h)/(.46*c**.63)
def cls(v, lim): return next((k for k, x in lim if v <= x), "한도 밖")
KR = ((1, 230), (2, 253), (3, 413), (4, 573), (5, 733)); EU = (("A", 43), ("B", 50), ("C", 60), ("D", 70), ("E", 85))
def targets(c, ratio=1.92):
    """전부하/반부하 비를 고정하고 등급 경계의 전부하·반부하 kWh 를 돌려줌 (ratio 는 7 kg QA 결과 1.445/0.747 근처)"""
    r = {}
    for n, l, fn in [(f"한국 {g}등급", x, kr) for g, x in KR[:3]] + [(f"EU {g}", x, eei) for g, x in EU]:
        h = l/fn(c, ratio, 1.0); r[n] = (round(ratio*h, 2), round(h, 3), round(.24*ratio*h+.76*h, 3))
    return r
if __name__ == "__main__":
    a = [None if x == "-" else float(x) for x in sys.argv[1:]] + [None]*8
    c, f, h, drum, ref, ref_na, cond, bus = a[:8]
    if c: print("등급 경계 (전부하 kWh, 반부하 kWh, 가중 kWh):", *[f"\n  {k}: {v}" for k, v in targets(c).items()])
    if f and h: print(f"한국 R {kr(c,f,h):.0f} -> {cls(kr(c,f,h),KR)}등급, EEI {eei(c,f,h):.1f} -> {cls(eei(c,f,h),EU)}")
    if drum: print(f"드럼 {drum/28.3168:.2f} cu ft ->", "미국 소형 (4.4 미만), 3 lb, CEF 4.33 (120 V)" if round(drum/28.3168, 1) < 4.4 else "미국 표준형, 8.45 lb, CEF 3.93")
    if ref: print("냉매", ref, "g:", "150 g 이하 (가정 한도, 본문 미확인)" if ref+5 <= 150 else "공차 5 g 더하면 150 g 초과")
    if ref_na: print("북미 냉매", ref_na, "g:", "130 g 이하" if ref_na+5 <= 130 else "공차 5 g 더하면 130 g 초과")
    if cond: print("응축", cond, "%:", "EU 하한 80 통과" if cond >= 80 else "EU 하한 80 미달")
    if bus: print("98 V 입력 전류 약", round(bus/850*9.36, 1), "A (electronics/size_10kg.json 850 W 9.36 A 비례)")
