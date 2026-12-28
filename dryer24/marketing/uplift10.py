"""7 -> 10 kg 판매 효과 어림 (마케팅 12-26, 수요 조사 아님). 실행: python3 -B uplift10.py
근거: 같은 시리즈 실판매가. 호주 Haier 500: 8 kg 963, 9 kg 1,116, 10 kg 1,119 AUD (정가 1,099/1,299/1,499; 8 kg 는 10-19 저장본). 영국 Haier X5 Plus: 9 kg 429 (직전 469), 10 kg 499 GBP.
가치 상승을 10 % (낮음 5, 높음 20) 로 두고, 같은 판매가에서 물량 = (1+가치)^4 (구매 모델 탄력성 4, 미확인).
미국은 kg 대신 cu ft 로 팔고, 미국식 측정으로 7 kg 설계가 이미 118 L (4.17 cu ft) 라 시판 24인치 (4.0~4.2) 와 같음 -> 물량 0/0/5 % (판단값). 앞의 3.6 cu ft 비교는 측정법이 달라 폐기 (12-26 23:30 KST)."""
import json, os, target_pnl3 as a
t = a.t
non = {k: (1 + x) ** 4 - 1 for k, x in dict(낮음=.05, 보통=.10, 높음=.20).items()}
us = dict(낮음=0, 보통=0, 높음=.05)
Q = t.Q["보통"]            # 이 물량은 이미 10 kg 목표 제품의 가정
out = {"비미국 물량 증가": {k: round(x, 2) for k, x in non.items()}}
for k in us:
    q7 = {m: n / (1 + (us[k] if m in ("US", "CA") else non[k])) for m, n in Q.items()}
    q7 = {m: round(n) for m, n in q7.items()}
    lift = sum(Q.values()) / sum(q7.values()) - 1
    pr = dict(t.PRICE, US=1499); V7 = a.VAR - 10 - 36
    p10 = a.full(a.VAR - 36, Q, pr); p7 = a.full(V7, q7, pr) + 50000 / 5
    u10 = a.full(a.VAR - 36, {"US": Q["US"]}, pr); u7 = a.full(V7, {"US": q7["US"]}, pr) + 50000 / 5
    out[k] = dict(물량_7kg=q7, 합계_증가=round(lift, 2), 전세계_10kg_빼기_7kg_만달러=round((p10 - p7) / 1e4, 1), 미국만_10kg_빼기_7kg_만달러=round((u10 - u7) / 1e4, 1))
out["미국 1,399 -> 1,499 손익 (전 세계, 36/55 절감, 만 달러)"] = {}
for e in (0, 1, 2, 4):
    q = dict(Q, US=round(7000 * (1499 / 1399) ** -e)); pr = dict(t.PRICE, US=1499)
    out["미국 1,399 -> 1,499 손익 (전 세계, 36/55 절감, 만 달러)"][f"탄력성 {e}"] = [q["US"]] + [round(a.full(a.VAR - c, q, pr) / 1e4) for c in (36, 55)]
out["1,399 기준"] = [7000] + [round(a.full(a.VAR - c, Q, t.PRICE) / 1e4) for c in (36, 55)]
if __name__ == "__main__":
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "uplift10.json"), "w"), ensure_ascii=False, indent=1)
    for k, x in out.items(): print(k, x)
