"""서비스 부서 13) EU 보증 뒤 대표 수리 예상 가격표 초안 (€, 부가세 20 % 포함, 1 € = 1.16 $). 방문 93 $ + 공임 1.2 $/분 x (진단 20 + 현장 1.5 x 분해·조립) + 부품 권장 상한가(spare_parts.csv). 7 kg 구조. python3 -B repair_price.py"""
import csv, json, os, sys
sys.dont_write_bytecode = True
import warranty as W
H = os.path.dirname(os.path.abspath(__file__)); r = W.R["유럽"]
S = {x["부품"].split(" (")[0]: x for x in csv.DictReader(open(os.path.join(H, "spare_parts.csv"), encoding="utf-8-sig"))}; out = {}
for n in ("응축수 펌프", "드럼 벨트", "주 기판", "조작부 기판", "드럼 모터 120 W 급", "송풍기 모터·임펠러", "히트펌프 모듈"):
    t = W.T0[W.P[n.replace(" 120 W 급", "")][1]]["minutes"]; cost = float(S[n]["원가_USD"]); cap = float(S[n]["권장_상한가_USD"]); visits = 2 if n == "히트펌프 모듈" else 1
    f = lambda part: (r["visit"]*visits + r["lab"]*(W.A["diag"] + W.A["field"]*t) + part)*1.2/1.16
    out[n] = dict(원가USD=cost, 부품상한_EUR=round(cap*1.2/1.16), 합계_EUR=round(f(cap)), 원가130퍼센트로_EUR=round(f(cost*1.3)), 소매779대비=round(100*f(cap)/779)); print(n, out[n])
json.dump(out, open(os.path.join(H, "out/repair_price.json"), "w"), ensure_ascii=False, indent=1)
