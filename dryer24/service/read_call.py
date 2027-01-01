"""서비스 부서) 와이파이를 뺄 때 읽기 메뉴로만 상담하는 비용. 지금 계획과의 차이만. python3 read_call.py. 모두 가정, 자료 없음.
원격을 켠 집만 묶음을 보낼 수 있고 나머지는 지금 계획에서도 전화로 부르므로, 늘어나는 것은 켠 집 몫뿐."""
import os
os.environ.setdefault("SVC_OUT", "out10")
import warranty as W
MIN = dict(미국=.6, 캐나다=.6, 한국=.3, 호주=.6, 유럽=.5, 영국=.5)   # 상담 1분 $
Q = dict(미국=4900, 캐나다=590, 한국=1310, 호주=1050, 유럽=450, 영국=1640); B = dict(미국="미국", 캐나다="미국", 한국="한국", 호주="유럽", 유럽="유럽", 영국="유럽")
#   10년 동안 고장 상담 (대당), 원격 켠 집, 더 걸리는 분, 잘못 불러 느는 헛방문
C = dict(보통=(.5, .4, 6, .01), 나쁨=(1., .5, 10, .03)); tot = {}
for c, (n, on, m, bad) in C.items():
    for k in Q:
        r = W.R[B[k]]; v = r["visit"] + r["lab"]*W.A["diag"]; a, b = n*on*m*MIN[k], n*on*bad*v
        tot[c] = tot.get(c, 0) + Q[k]*(a+b); print(c, k, "대당 통화 %.2f + 헛방문 %.2f = %.2f $" % (a, b, a+b))
    print(c, "합 대당 %.2f $, 판매 한 해분 %.1f만 $" % (tot[c]/sum(Q.values()), tot[c]/1e4))
