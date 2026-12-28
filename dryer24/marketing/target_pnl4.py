"""10 kg 연 손익 재계산 (마케팅 12-27 01:55 KST, target_pnl3 의 원가만 바꿈). 실행: python3 -B target_pnl4.py
변동비 = 구매 volume_scn.VAR (12-27 00:46 부터 10 kg 증분 7 $ 포함) - Wi-Fi 2.2 $ (뺀다고 가정, 사용자 답 대기).
절감 36 = 처음 목표, 절감 53.6 = 구매 후보 전부 (조건부·견적 전 포함). 물량은 가정, 수리망 비용 ±50 % 가정."""
import json, os
import target_pnl3 as x
t, v, p = x.t, x.v, x.p
VAR = v.VAR - 2.2
Q = t.Q["보통"]; CUTS = (0, 36, 53.6)
sub = lambda ms, k=1.0: {m: (Q[m] * k if m == "US" else Q[m]) for m in ms}
E4 = (1399 / 1499) ** 4      # 값을 1,499 로 올릴 때 탄력성 4 면 남는 미국 물량
out = {"변동비": [round(VAR - c, 1) for c in CUTS]}
for us in (1399, 1499):
    pr = dict(t.PRICE, US=us)
    cases = {"전 세계": Q, "미국만": sub(["US"]), "미국+캐나다+한국": sub(["US", "CA", "KR"]), "유럽·영국·호주 뺀 차이용 미국+캐나다": sub(["US", "CA"]), "미국만 10,000": {"US": 10000}, "미국만 2,800": {"US": 2800}}
    if us == 1499: cases.update({"전 세계 (탄력성 4)": sub(list(Q), E4), "미국만 (탄력성 4)": sub(["US"], E4)})
    for n, q in cases.items():
        b = x.be(q, pr)
        out[f"{us} {n}"] = dict(연손익_만달러=[round(x.full(VAR - c, q, pr) / 1e4) for c in CUTS], 손익분기_변동비=b, 줄일폭=round(VAR - b, 1))
if __name__ == "__main__":
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "target_pnl4.json"), "w"), ensure_ascii=False, indent=1)
    for k, r in out.items(): print(k, r)
    for us in (1399,1499):
        for c in CUTS:
            p.VAR, p.FULL = VAR - c, VAR - c + 70
            print(us, c, {m: round(p.unit(m, P)) for m, P in dict(t.PRICE, US=us).items()})
