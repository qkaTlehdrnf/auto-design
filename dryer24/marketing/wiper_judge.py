"""보풀 필터 자동 청소 시장별 본전 웃돈. python3 -B wiper_judge.py. 어림, 견적 없음.
대당 비용 5.5~7.3 (구매 wiper_0102.md, 간접비 포함), 금형 10.5만~14.5만 $ 를 넣는 시장의 5년 대수로 나눔. 판매 증가는 이득으로 안 셈."""
import latest_levers as V, stack_base as S
K=S.keep(1); M=list(V.Q[1399,2]); q={m:V.Q[1399,2][m]*K.get(m,1) for m in M}
FX=dict(US=1,CA=.72,KR=1/1400,AU=.66,EU=1.16,UK=1.33)
s={}
for m in M:
    p=V.P0(m); s[m]=(V.con(m,p+50/FX[m],0,2)-V.con(m,p,0,2))/50
print({m:(round(q[m]),round(s[m],2)) for m in M}, round(sum(q.values())))
for nm,ms in [('여섯',M),('AU EU UK',['AU','EU','UK']),('EU UK',['EU','UK']),('US',['US'])]+[(m,[m]) for m in M if m!='US']:
    n=sum(q[m] for m in ms); R=sum(q[m]*s[m] for m in ms)
    c=[(u*n+t*1e4/5) for u,t in((5.5,10.5),(7.3,14.5))]
    print(nm,round(n),'금형/대',[round(t*1e4/5/n,1) for t in(10.5,14.5)],'연 비용 만$',[round(x/1e4,1) for x in c],'본전 웃돈 $',[round(x/R) for x in c],'웃돈 40',[round((40*R-x)/1e4,1) for x in c])
