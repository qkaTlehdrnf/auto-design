"""바닥 설치 전용일 때 와이파이를 뺄 값어치. 실행: python3 -B wifi_nostack.py. 부품 0.5~1.2 $/대, 판매 중 보안 연 3만, 온 비용은 구매 값. 모두 가정."""
import stack_base as B, latest_levers as V
C=B.C4
def be(open_, cut, ON, us_only):
    r=[]; gains=[]
    K=B.ONE if open_ else B.keep(1)
    for u,e in C:
        q=V.Q[u,e]
        for part,on,rest in ((.5,ON[0],1),(1.2,ON[1],0)):
            n=sum(q[m]*K[m] for m in V.MS); g=part*n/1e4+3+on-rest
            c={m:q[m]*K[m]*V.con(m,V.P0(m,u),cut+part,0)/1e4 for m in V.MS}
            d=sum(c[m] for m in (('US','CA') if us_only else V.MS)); gains.append(g); r.append(g/d if d>0 else None)
    x=[a for a in r if a is not None]; return f'이득 {min(gains):.0f}~{max(gains):.0f}만, 같아지는 감소 {min(x):.0%}~{max(x):.0%}' if x else f'이득 {min(gains):.0f}~{max(gains):.0f}'
for o in (1,0):
    for cut in (V.t.CONF,V.t.CANDC,75):
        for nm,ON in (('2032',(4.2,11.8)),('2037',(5.0,13.4))): print('쌓기 '+('됨' if o else '없음'),'절감',cut,nm,'북미만',be(o,cut,ON,1),'| 모두',be(o,cut,ON,0))
