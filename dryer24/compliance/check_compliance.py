"""인증·규제 부서 대조 계산 (2026-12-25). 입력은 부서 메모리·hp2/out 값, 측정값 아님. 실행: python3 check_compliance.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); out = {}
# 1. 한국 등급 (기후에너지환경부고시 제2026-137호 별표 1, 2026-10-01 제조분부터): R = (R1 + 2*R2)/3, R = Wh / kg^0.8
def R(E7, E35): return (E7*1000/7**.8 + 2*E35*1000/3.5**.8)/3
def grade(r): return next((g for g, m in ((1, 230), (2, 253), (3, 413), (4, 573), (5, 733)) if r <= m), "판매 불가")
# 전부하·반부하 비율은 손실 추가 전 값에서, 크기는 최신 EU 가중값에서 맞춤 (0.24 전부하 + 0.76 반부하)
for n, e7, e35, w in (("QA 모델 B안", 1.445, .747, .933), ("설계 sim2 단열 후", 1.74, 1.05, 1.121)):
    k = w/(.24*e7+.76*e35); r = R(e7*k, e35*k)
    out["KR "+n] = dict(R=round(r), grade=grade(r), cut_for_2=f"{100*(1-253/r):.0f} %", cut_for_1=f"{100*(1-230/r):.0f} %")
# 2. EU 수리성 (2025/1353): 0.450 SDD + 0.225 SF + 0.225 ST + 0.100 SRI. 단계 수는 조립 순서를 거꾸로 센 어림 (좋은 경우, 나쁜 경우)
P = dict(pump=(.14, 16.1, 5, 9), bearing=(.09, 18.9, 10, 16), belt=(.25, 40.9, 14, 20), door=(.08, 3, 1, 4), motor=(.05, 49.4, 20, 32), pcb=(.28, 13.7, 5, 9), fan=(.05, 7.7, 6, 10))
W = sum(p[0] for p in P.values())            # 모터 콘덴서 없음 -> 나머지 합으로 나눔
def pt(d, m): return next((s for f, s in ((.7, 10), (.9, 7), (1.1, 4), (1.3, 1)) if d <= f*m), 0)
def idx(i, tool_bearing, fast_bearing):
    dd = sum(p[0]*pt(p[2+i], p[1]) for p in P.values())/W
    st = 10-(10-tool_bearing)*P["bearing"][0]/W; sf = 10-(10-fast_bearing)*P["bearing"][0]/W
    return round(.45*dd+.225*sf+.225*st+.1*10, 2)
out["EU_repair"] = dict(good=idx(0, 0, 10), bad=idx(1, 0, 0), bad_with_door_fixed=None, limits="A > 9.00, B 7.00~9.00")
P["door"] = (.08, 3, 1, 2); out["EU_repair"]["bad_with_door_fixed"] = idx(1, 0, 0)
# 3. 냉매량을 줄였을 때 제습량 (hp2/out/cap_7inv/sw7.json, 1.4 x 1.8 m, 45 Hz, 6조건 중 3조건)
S = json.load(open(os.path.join(H, "../hp2/out/cap_7inv/sw7.json")))
def g(ch, k): return {(r["hz"], r["air"]): r[k] for r in S if r["D"] == 1.4 and r["L"] == 1.8 and r["ch"] == ch}
for ch in (120, 130):
    a, b, sh = g(ch, "dehum"), g(140, "dehum"), g(ch, "SH")
    out[f"R290 {ch} g vs 140 g"] = dict(dehum_change_pct=[round(100*(a[k]/b[k]-1), 1) for k in b], SH_K=[min(sh.values()), max(sh.values())])
# 4. 대기전력 (chip_calc.json)
sb = json.load(open(os.path.join(H, "../electronics/chip_calc.json")))["standby_W"]["items"]
wifi = [v for k, v in sb.items() if "WiFi" in k][0]; t = sum(sb.values())
out["standby_W"] = dict(networked=round(t, 2), networked_limit=2.0, off=round(t-wifi, 2), off_limit_EU_from_2027_05_09=.30)
json.dump(out, open(os.path.join(H, "check_compliance.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
