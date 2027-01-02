"""인증 237절 조건의 누설 안. python3 -B leak_safe.py. 보증 뒤: 첫 안전 방문 + 집 밖으로 옮기거나 냉매 비우기까지 회사, 모듈·수리 공임은 고객. 제품째 실어 가기는 회사 (2027-01-02 더함).
아직 새는 집 (보통 30 %, 나쁨 100 %) 의 안전 조치: 보통 = 절반은 기사 한 명이 더 와 밖으로 옮김 (출장 + 60분), 절반은 비우기 (기사 120분 + 업체), 나쁨도 반반 (모두 비우기면 나쁨 한 해분이 더 듦: 10년 그자리 무료·숙박 안 냄 225~284). 다 샌 집은 가스가 없어 0. 모두 가정.
헛것이면 모두 무료 (NL), 그 자리에서 닫힘 + 가스 0 이면 무료 (S.W, 법률 44-8절), 미룬 집의 모듈 떼기 (S.OFF), 소방 출동비를 10년 모두 넣음."""
import leak_market as M
import os
HAUL = os.environ.get('HAUL', '1') == '1'; HF = .3
S, L, B, V, MS, K = M.S, M.L, M.B, M.V, M.MS, M.K
def cost(Y, i):
    m, sh, f = ((2, .3, .6), (3, 1., 2.))[i]; o = {}   # 헛출동: "덜 마른다" (H07) 만으로 부른 방문은 고객 몫이라 1.0 / 2.5 를 뺌
    for k in M.FEE:
        r = M.W.R[M.RB[k]]; fee = M.FEE[k][1] if i else sum(M.FEE[k])/2; a = M.leak(M.HP[k], m); b = M.leak(Y, m)-a
        one = r['visit']+r['lab']*90+f*(r['visit']+r['lab']*20); emp = r['visit']+r['lab']*120+fee; mv = r['visit']+r['lab']*60
        sw = {**r, **M.W.M6[k][1]}['swap']; haul = sh*((1+HF)*sw+.5*fee) if HAUL else 0   # 가스가 남은 집의 제품째 무료 실어 가기 (인증 164·243절: 부품만 떼는 길이 풀리기 전). 고치는 집 30 % 는 왕복. 비우지 않은 절반의 업체 회수비도
        o[k] = a*fee+b*(one+sh*(emp+mv)/2+haul)
    return o
print('\n== 안전 방문 안 ==')
for Y in (10, 15):
    c = [cost(Y, i) for i in (0, 1)]; print(Y, '년 한 해분', [round(M.tot(x), 1) for x in c], '카드 잣대', [round(S.OPT['가+'][i]*M.tot(c[i])/M.tot(M.b10[i]), 1) for i in (0, 1)], '시장별 보통', {m: round(L.LK10[m]*c[0][S.N[m]]/M.b10[0][S.N[m]], 1) for m in MS})
    g = 1 if Y == 10 else sum(.96**y for y in range(1, 15))/sum(.96**y for y in range(1, 10))
    for w1 in (1, 0):
        for h in (0, (.2, .3), 1):
            o = []
            for z in (0, 1):
                per = {m: L.LK10[m]*(S.OPT['가+'][z]*c[z][S.N[m]]/M.b10[z][S.N[m]]+g*(S.NL[z]+w1*S.W[z]+S.FIRE[z]+S.OFF[z]))/L.LEAK10+(h[z] if isinstance(h, tuple) else h)*g*M.st[z][m] for m in MS}
                y = [B.Y(1, K, u=u, e=e)-x-sum(V.Q[u, e][m]*K[m]*per[m] for m in MS)/1e4 for u, e in B.C4 for x in B.F2(1)]
                o.append((round(-max(y)), round(-min(y)), round(B.unit(1, K)[1]['US']-per['US'])))
            print('  그자리 무료' if w1 else '  모듈 값 늘 고객', {0: "안 냄", 1: "숙박 냄"}.get(h, "갈 곳 없는 집만 (20 / 30 %, 가정)"), o)
c = cost(10, 0); ex = S.NL[0]+S.W[0]+S.FIRE[0]+S.OFF[0]
per = {m: round(L.LK10[m]*(S.OPT['가+'][0]*c[S.N[m]]/M.b10[0][S.N[m]]+ex)/L.LEAK10+.2*M.st[0][m], 1) for m in MS}
print('결정된 안의 대당 (본 표 3번 줄, 숙박 20 % 포함)', per, '한 해분', round(sum(M.Q[S.N[m]]*per[m] for m in MS)/1e4, 1))
