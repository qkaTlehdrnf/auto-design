"""구리 비율별로 뜨거운 지점이 54 K에 이르는 감지+차단 시간. quench.py의 층 전체 상한 모델"""
import quench as q
for KC in(.9,.3):
    for tau in(.1,.3):
        r=[]
        for cu in(.2,.3,.4):
            q.CU=cu;lo,hi=0.,1.
            if q.hot(.0002,tau,KC)[0]>54: r.append(0.);continue
            for _ in range(14):
                m=(lo+hi)/2;lo,hi=(m,hi) if q.hot(m,tau,KC)[0]<54 else (lo,m)
            r.append(lo)
        print('KC',KC,'tau',tau,'구리 0.2/0.3/0.4:',' / '.join('%.3f s'%x for x in r))
