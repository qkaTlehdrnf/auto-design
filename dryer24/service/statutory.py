"""서비스 부서 15) 회사 보증 (2년) 뒤 법정 기간에 무상으로 고치는 비용, 시장별 대당 $ (12-31, 마케팅 요청). SVC_OUT=out10 python3 -B statutory.py -> out10/statutory.json
기간 = 법률 표 "자동 적용" (부서 제안): 호주 3~5년째, 영국·아일랜드·스페인·포르투갈·스웨덴 3년째, 네덜란드·핀란드 3~5년째, 독일·프랑스·이탈리아·오스트리아 없음.
가정 (자료 없음): 고장률은 warranty.py (2년째부터 첫해의 70 %), 해마다 4 % 잃음, 청구율 보통 50 %, 높음 100 %. 모듈은 고쳐 줌 (15 % 는 끝내 교환). 고장 아닌 방문은 고객 부담이라 뺌.
누설 = 모듈 고장의 절반 (높은 쪽) 을 빼고 셈. 유통사가 나눠 내면 절반을 유통사가 낸다고 봄.
유럽 안의 나라별 몫: 우리 판매 계획에 없어 인구 비율로 가정 (백만 명 어림)."""
import json, os, sys
sys.dont_write_bytecode = True
import comp10 as C, warranty as W
POP = dict(독일=(83, 0), 프랑스=(68, 0), 이탈리아=(59, 0), 오스트리아=(9, 0), 스페인=(49, 1), 포르투갈=(10.6, 1), 스웨덴=(10.6, 1), 아일랜드=(5.3, 1), 네덜란드=(18, 3), 핀란드=(5.6, 3))   # (인구, 법정으로 더 주는 해)
def per(n, m, claim, leak=False):
    r = W.R["유럽"]; t = 0
    one = sum(W.A["rate1"]*v[0]*(.5 if k == C.K else 1)*W.call(k, r, 1, 0) for k, v in W.P.items()) if not leak else W.A["rate1"]*W.P[C.K][0]*.5*W.call(C.K, r, 1, 0)
    return sum(one*W.A["y2"]*.96**(y-1)*m*claim for y in range(3, 3+n))
if __name__ == "__main__":
    tot = sum(p for p, _ in POP.values()); w = {n: sum(p for p, k in POP.values() if k == n)/tot for n in (0, 1, 3)}; out = {"유럽 몫 %": {f"{2+n}년": round(100*v, 1) for n, v in w.items()}}
    F = dict(호주={3: 1}, 영국={1: 1}, 유럽=w); s = {}
    for lab, m, c in (("보통 (2배, 50 %)", 2, .5), ("높음 (3배, 100 %)", 3, 1.)):
        for k, d in F.items():
            a = sum(v*per(n, m, c) for n, v in d.items()); l = sum(v*per(n, m, c, True) for n, v in d.items())
            out.setdefault(k, {})[lab] = dict(우리가_모두=round(a, 1), 유통사_절반=round(a/2, 1), 따로_누설_수리비=round(l, 1)); s[lab] = s.get(lab, 0)+C.Q[k]*a/1e4
    out["유럽 나라별 보통"] = {f"{2+n}년 나라": round(per(n, 2, .5), 1) for n in (1, 3)}; out["연 만$ 우리가 모두"] = {k: round(v, 2) for k, v in s.items()}
    json.dump(out, open(os.path.join(W.H, W.O, "statutory.json"), "w"), ensure_ascii=False, indent=1); [print(k, v) for k, v in out.items()]
