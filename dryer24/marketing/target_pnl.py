"""목표 제품(10 kg) 연 손익 어림 (마케팅 12-26). 실행: python3 -B target_pnl.py
물량 = 마케팅 3년째 가정(수요 조사 아님). 고정비 = 구매 volume_scn 의 부품 금형·인증·간접비 + 10 kg 금형 5만 + 생산기술 셀 (6,000대 27.4 / 15,000대 22.0 $/대, 설비 37만 $)."""
import json, os, sys
import price_check as p
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "purchasing"))
import volume_scn as v
VAR10 = v.VAR + 21
Q = dict(낮음=dict(US=2800, CA=400, AU=400, KR=800, EU=200, UK=600), 보통=dict(US=7000, CA=1000, AU=1300, KR=2500, EU=1000, UK=2000), 높음=dict(US=10000, CA=1500, AU=2500, KR=5000, EU=3000, UK=5000))
PRICE = dict(US=1399, CA=1299, AU=1249, KR=949000, EU=779, UK=679)
def pnl(var, q, price):
    p.VAR, p.FULL = var, var + 70
    n = sum(q.values()); lab = 27.4 if n < 10000 else 22.0
    fix = lab * n + (370000 + v.TOOL_PARTS + 50000 + v.CERT) / 5 + v.OH_FIX_YR
    return sum(p.unit(m, price[m]) * q[m] for m in q) - fix, n
def be(q, price):
    lo, hi = 200, 600
    for _ in range(50):
        x = (lo + hi) / 2; lo, hi = (x, hi) if pnl(x, q, price)[0] > 0 else (lo, x)
    return lo
if __name__ == "__main__":
    out = {"변동비": dict(지금_10kg=round(VAR10, 1), 절감_46=round(VAR10 - 46, 1), 절감_36=round(VAR10 - 36, 1))}
    for us in (1399, 1499):
        pr = dict(PRICE, US=us)
        for k, q in Q.items(): out[f"미국 {us} / {k}"] = dict(대수=sum(q.values()), 지금=round(pnl(VAR10, q, pr)[0]), 절감_36=round(pnl(VAR10 - 36, q, pr)[0]), 절감_46=round(pnl(VAR10 - 46, q, pr)[0]), 손익분기_변동비=round(be(q, pr), 1))
    p.VAR, p.FULL = VAR10, VAR10 + 70; out["대당_지금"] = {m: round(p.unit(m, x)) for m, x in PRICE.items()}
    p.VAR, p.FULL = VAR10 - 36, VAR10 + 34; out["대당_절감36"] = {m: round(p.unit(m, x)) for m, x in PRICE.items()}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "target_pnl.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
