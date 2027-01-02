"""시장 기준에 맞춘 누설 약속의 값. python3 -B leak_market.py. 서비스 recover.py 의 식 (W 길) 을 다시 씀, 모두 가정.
Y = 누설 약속 기간(산 날부터 해). first=1 이면 보증 뒤에는 안전 확인 방문만 회사, 떼기·회수·수리는 고객."""
import os, sys
sys.dont_write_bytecode = True; os.environ.setdefault('SVC_OUT', 'out10'); os.environ.setdefault('FIRE', '1')
sys.path.insert(0,'/mnt/project-files/dryer24/marketing')
import leak_stay as S, stack_base as B, latest_pnl as L
sys.path.insert(0, os.path.join('/mnt/project-files/dryer24/marketing', '..', 'service'))
import warranty as W
from recover import leak, B as RB, HP, FEE, Q
HAUL = dict(미국=125, 캐나다=105, 한국=0, 호주=60, 유럽=25, 영국=30)
def cost(Y, first, i):      # 판매 한 해분 만 $, 시장별
    m, sh, f = ((2, .3, 1.6), (3, 1., 4.5))[i]; o = {}   # 가+ 헛출동 (H07 몫 포함)
    for k in FEE:
        r = W.R[RB[k]]; fee = FEE[k][1] if i else sum(FEE[k])/2; a = leak(HP[k], m); b = max(0, leak(max(Y, HP[k]), m)-a)
        one = r['visit']+r['lab']*90+f*(r['visit']+r['lab']*20); two = r['visit']+r['lab']*120+fee
        out = .3*(r['visit']+r['lab']*60+fee)+.7*(r['lab']*20+HAUL[k])
        o[k] = a*fee+b*(one+(0 if first else sh*two+(1-sh)*out))
    return o
_c=cost
def cost(Y,first,i):
    if Y!='H': return _c(Y,first,i)
    a,b,c=_c(5,0,i),_c(10,1,i),_c(5,1,i); return {k:a[k]+b[k]-c[k] for k in a}
tot = lambda o: sum(Q[k]*v for k, v in o.items())/1e4
b10 = [cost(10, 0, i) for i in (0, 1)]; print('10년 가+ 셈', [round(tot(x), 1) for x in b10], '(카드 22.2/67.0)')
print('보증 안 몫 누설률', {k: HP[k] for k in HP})
V = B.V; MS = B.MS; K = B.keep(1); st = [S.stay('보통'), S.stay('나쁨')]
CASE = {'5년 가+ 뒤 10년까지 확인 방문 무료': ('H', 0), '보증 기간만 (시장 보통)': (0, 0), '보증 뒤 10년까지 확인 방문만 무료': (10, 1), '가+ 5년': (5, 0), '가+ 10년 (지금 권고)': (10, 0)}
for n, (Y, fi) in CASE.items():
    for h in (0, 1):
        o = []
        for z in (0, 1):
            c = cost(Y, fi, z); w = S.W[z]*(0 if fi or (Y!='H' and Y < 2) else (sum(.96**y for y in range(1, 10 if Y=='H' else Y))/sum(.96**y for y in range(1, 10)))); off = S.OFF[z]*(w > 0)
            per = {}
            for m in MS:
                rat = c[S.N[m]]/b10[z][S.N[m]]; per[m] = L.LK10[m]*(S.OPT['가+'][z]*rat+S.NL[z]+w+S.FIRE[z]+off)/L.LEAK10+h*st[z][m]
            y = [B.Y(1, K, u=u, e=e)-x-sum(V.Q[u, e][m]*K[m]*per[m] for m in MS)/1e4 for u, e in B.C4 for x in B.F2(1)]
            o.append((round(-max(y)), round(-min(y)), round(B.unit(1, K)[1]['US']-per['US']), round(sum(V.Q[1399, 2][m]*K[m]*per[m] for m in MS)/1e4, 1)))
        print(n, '| 숙박', '냄' if h else '안 냄', '|', o, '| 한 해분', [round(tot(cost(Y, fi, i)), 1) for i in (0, 1)])
r = [cost(5, 0, i) for i in (0, 1)]
print('시장별 대당 (가+ 5년)', {m: round(L.LK10[m]*r[0][S.N[m]]/b10[0][S.N[m]], 1) for m in MS}, '합', round(22.2*tot(r[0])/tot(b10[0]), 1), round(67*tot(r[1])/tot(b10[1]), 1))
