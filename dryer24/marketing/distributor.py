"""유통사 매입(수리·보증·광고·현지 배송까지 유통사 부담) 방식의 공장 출고가 상한 (마케팅 12-26, 추정). 실행: python3 -B distributor.py
출고가 = 세전 판매가 x (1 - 소매 마진) x (1 - 유통사 마진) - 현지물류 - 보증 - 광고 - 운임.  유통사 마진 10/15/20 % 는 가정, 확인한 견적 아님."""
import json, os
import price_check as p
s = p.s
PR = dict(CA=(1299, 1195), AU=(1249, 1016), KR=(949000, 820000), EU=(779, 524), UK=(679, 749))
def exw(m, price, dm):
    d = s.M[m]; net = price * s.FX[d["cur"]] / (1 + d["vat"])
    return net * (1 - d["mg"]) * (1 - dm) - net * (d["war"] + d["mkt"]) - d["log"] - d["fr"] - (11.5 if m == "CA" else 0)
out = {m: {f"{x}": [round(exw(m, x, dm)) for dm in (.10, .15, .20)] for x in xs} for m, xs in PR.items()}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "distributor.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False)); print("비교: 변동비+조립 인건비 지금 455, 절감 뒤 419, 384(목표 변동비 364 일 때 386)")
