"""서비스 부서 12) 보증 조건별 3배 충당금 $/대 (10 kg 어림: 모듈·제품 변동비 +10 %)와 압축기 부품만 장기 보증, 쌓은 제품의 두 번째 사람 비용. python3 -B terms.py
압축기 부품만: 모듈 고장의 절반, 청구율 60 %, 모듈값만 (공임 고객). 둘째 사람 = 방문비 한 번 더 (가정), 쌓은 제품 비율 30 % (가정)."""
import json, os, sys
sys.dont_write_bytecode = True
import warranty as W
H = os.path.dirname(os.path.abspath(__file__)); K = "히트펌프 모듈"; P0 = W.P[K]; W.P[K] = (P0[0], P0[1], P0[2]*1.1, *P0[3:]); W.VAR *= 1.1
base = dict(미국="미국", 캐나다="미국", 한국="한국", 유럽="유럽", 영국="유럽", 호주="유럽"); T = dict(미국=1, 캐나다=2, 한국=2, 유럽=2, 영국=2, 호주=2)
TAKE = ["히트펌프 모듈", "주 기판", "드럼 모터", "드럼 베어링", "송풍기 모터·임펠러", "보조 팬", "방열판 팬"]; share = sum(W.P[n][0] for n in TAKE)
out = {"내려야 하는 고장 몫": round(share, 2)}; print(out)
for m, b in base.items():
    r = W.R[b]; o0 = dict(r); now = W.per_unit(b, 1, 1, 3)[0]
    r["yrs"] = T[m]; r["hp_yrs"] = max(T[m], o0["hp_yrs"]); new = W.per_unit(b, 1, 1, 3)[0]
    comp = {y: 3*W.A["rate1"]*W.P[K][0]*.5*W.A["y2"]*(y-r["hp_yrs"])*.6*W.P[K][2]*r["pk"] for y in (5, 10)}
    q = 3*W.A["rate1"]*(1+W.A["y2"]*(T[m]-1))*share*.30*r["visit"]
    out[m] = dict(지금=round(now, 1), 전체연수=T[m], 새값=round(new, 1), 압축기5년=round(comp[5], 1), 압축기10년=round(comp[10], 1), 둘째사람=round(q, 1)); print(m, out[m]); r.clear(); r.update(o0)
json.dump(out, open(os.path.join(H, "out/terms.json"), "w"), ensure_ascii=False, indent=1)
# 법정 책임이 2년보다 긴 나라 (인증 부서 12-26): 3년째부터 고객이 실제로 청구하는 비율 c 를 30 %, 100 % 로 봄 (가정). 유럽 값 기준, 해마다 고장 y2
b2 = W.per_unit("유럽", 1, 1, 3)[0]; per = b2*W.A["y2"]/(1+W.A["y2"])      # 한 해 몫
for n, y in (("3년 (스페인·스웨덴)", 3), ("5년 (노르웨이)", 5), ("6년 (영국·아일랜드)", 6)):
    x = [round(per*(y-2)*c, 1) for c in (.3, 1.)]; out["추가 "+n] = x; print("2년 42.2 에 더할 값", n, x)
json.dump(out, open(os.path.join(H, "out/terms.json"), "w"), ensure_ascii=False, indent=1)
