"""서비스 부서 14) 실내 35 °C 초과로 생기는 '고장 아닌 방문' 비용, 대당 $ (보증 기간). 노출 비율·접수 비율은 모두 가정, 근거 자료 없음. python3 -B heat_calls.py"""
import json, os, sys
sys.dont_write_bytecode = True
import warranty as W
H = os.path.dirname(os.path.abspath(__file__)); out = {}
EXP = dict(미국=(.05, .15), 호주=(.10, .30))      # 여름에 35 °C 를 넘는 곳에 놓인 제품 비율 (차고, 세탁실)
CALL = dict(안내없음=.10, 안내있음=.02); PHONE = 8  # 노출된 제품 한 대가 한 해에 방문까지 가는 비율, 전화 한 건 $ (방문 1건당 전화 4건)
for m, b, y in (("미국", "미국", 1), ("호주", "유럽", 2)):
    r = W.R[b]; v = r["visit"] + r["lab"]*W.A["diag"]
    out[m] = {k: [round(e*q*y*(v + 4*PHONE), 2) for e in EXP[m]] for k, q in CALL.items()}; out[m]["방문 1건"] = round(v); print(m, out[m])
json.dump(out, open(os.path.join(H, "out/heat_calls.json"), "w"), ensure_ascii=False, indent=1)
