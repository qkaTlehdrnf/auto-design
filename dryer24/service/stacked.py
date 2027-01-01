"""서비스 부서) 키트 없이 쌓은 제품을 두 사람이 내려 주는 비용. python3 stacked.py (SVC_OUT=out10)
가정 (자료 없음): 쌓으려는 집 비율은 marketing/stacking/loss.md, 그 가운데 안내를 어기고 쌓는 집 5 % (나쁨 15), 산 지 10년 안에 전화나 방문으로 드러나는 몫 30 % (나쁨 60).
방문 = 출장비 1.5배 (두 사람) + 공임 70분 x 2 + 승강 장비 (임대·나눔, 70 %) 또는 운반 업체 (30 %). 장비와 업체 값은 견적 없는 가정 (인증 119절: 맨손 금지)."""
EQ = {"미국": (50, 300), "한국": (35, 120), "유럽": (50, 250)}
import json, os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W
Q = dict(미국=4900, 캐나다=590, 한국=1310, 호주=1050, 유럽=450, 영국=1640)   # 한 해 대수, loss.md 에서 되돌린 어림
S = dict(미국=(.4, .7), 캐나다=(.4, .7), 한국=(.3, .6), 호주=(.2, .4), 유럽=(.2, .4), 영국=(.15, .3)); B = dict(미국="미국", 캐나다="미국", 한국="한국", 호주="유럽", 유럽="유럽", 영국="유럽")
out = {}; tot = [0, 0, 0, 0]
for k in Q:
    r = W.R[B[k]]; one = r["visit"]*1.5 + r["lab"]*70*2 + .7*EQ[B[k]][0] + .3*EQ[B[k]][1]
    n = [Q[k]*sum(S[k])/2*.05*.3, Q[k]*S[k][1]*.15*.6]
    out[k] = dict(한_건=round(one), 건수=[round(x) for x in n], 만달러=[round(x*one/1e4, 2) for x in n])
    for i in (0, 1): tot[i] += n[i]; tot[2+i] += n[i]*one/1e4
N = sum(Q.values()); out["합"] = dict(건수=[round(x) for x in tot[:2]], 만달러=[round(x, 1) for x in tot[2:]], 대당=[round(x*1e4/N, 2) for x in tot[2:]])
json.dump(out, open(os.path.join(W.H, W.O, "stacked.json"), "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v)
