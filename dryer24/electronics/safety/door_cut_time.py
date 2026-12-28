"""문 열림에서 IPM 15 V 저전압 차단까지. safety_split.cir 를 공차로 돌림 (ngspice, 부품 모형은 어림, 측정 없음). 문 1.5 m/s, 합격 75 mm, 목표 60 mm"""
import subprocess, re, os
D = os.path.dirname(os.path.abspath(__file__)); s0 = open(D + '/safety_split.cir').read()
def run(cc, cp, rb, uv, k):
    s = s0
    for a, b in (("Cc com 0 47u", f"Cc com 0 {cc}u"), ("Cp cmp 0 22u", f"Cp cmp 0 {cp}u"), ("Rc com 0 4.7k", f"Rc com 0 {rb}"), ("Rp cmp 0 4.7k", f"Rp cmp 0 {rb}"), ("V(com)>1 ? 4m", f"V(com)>1 ? {4*k}m"), ("V(cmp)>1 ? 2m", f"V(cmp)>1 ? {2*k}m")):
        assert s.count(a) == 1, a; s = s.replace(a, b)
    s = s.replace("=10.4", f"={uv}"); open('/tmp/q.cir', 'w').write(s)
    o = subprocess.run(['ngspice', '-b', '/tmp/q.cir'], capture_output=True, text=True).stdout
    return max(float(re.search(k2 + r"\s*=\s*([\d.e+-]+)", o)[1]) * 1000 - 20 for k2 in ('com_uv', 'cmp_uv'))
if __name__ == "__main__":
    for nm, cc, cp, rb in (("지금 47u + 22u, 4.7k", 47, 22, 4700), ("22u + 10u, 4.7k", 22, 10, 4700), ("22u + 10u, 2.2k", 22, 10, 2200)):
        a = run(cc, cp, rb, 10.4, 1); b = run(cc * 1.2, cp * 1.2, rb * 1.05, 10.0, .5)
        print(f"{nm}: 공칭 {a:.0f} ms -> 문 끝 {20+1.5*a:.0f} mm | 최악 (콘덴서 +20 %, 차단 10.0 V, 구동 전류 절반) {b:.0f} ms -> {20+1.5*b:.0f} mm | 방전 저항 소비 {2*15**2/rb:.2f} W")
