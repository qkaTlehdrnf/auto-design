"""27인치 세탁기 시장별 손익 (마케팅, 2027-01-02 r19 원가, 한국 2~3등급 값). 어림, 견적 없음."""
import json
M=json.load(open('/mnt/project-files/washer27/market_terms.json')); VAR=dict(US=374,CA=374,KR=368,AU=368); WAR=dict(US=33.8,CA=30.6,KR=28.6,AU=43.7); FIX=314.5e4/5+5e4
Q=dict(US=1500,CA=200,KR=800,AU=250)
def row(k,P,cut=0):
    d=M['M'][k]; pu=P*M['FX'][d['cur']]; net=pu/(1+d['vat']); V=VAR[k]-cut; fr=d['fr']*1.45
    r=dict(소매가=pu,부가세=net-pu,유통몫=-net*d['mg'],판촉=-net*d['mkt'],배송설치=-d['log'],보증=-WAR[k],해상운임=-fr,관세=-d['duty']*(V+fr)*1.1)
    r['우리 손에']=sum(r.values()); r['부품·조립']=-V; r['한 대 남는 돈']=r['우리 손에']-V; return r
def tot(P,q=Q,cut=0): return sum(row(k,P[k],cut)['한 대 남는 돈']*q[k] for k in q)-FIX
if __name__=='__main__':
    OLD=dict(US=949,CA=1299,KR=840000,AU=1299); NEW=dict(US=899,CA=949,KR=740000,AU=1299)
    for n,P in (('옛',OLD),('겨룰',NEW)):
        R={k:row(k,P[k]) for k in P}; print(n,P)
        for x in R['US']: print('|',x,'|',' | '.join(f'{R[k][x]:,.0f}' for k in P),'|')
        for m in (1,3):
            q={k:v*m for k,v in Q.items()}; t=tot(P,q); print(m,sum(q.values()),round(t/1e4,1),round(-t/sum(q.values())))
        q={k:Q[k] for k in Q if k!='US'}; print('미국 뺌',round(tot(P,q)/1e4,1))
    for k in Q:   # 한 대 본전 소매가, 겨룰 값에서 한 대 본전 원가
        lo,hi=100,5e6
        for _ in range(80):
            m=(lo+hi)/2; lo,hi=(lo,m) if row(k,m)['한 대 남는 돈']>0 else (m,hi)
        c0,c1=-400,400
        for _ in range(60):
            c=(c0+c1)/2; c0,c1=(c0,c) if row(k,NEW[k],c)['한 대 남는 돈']>0 else (c,c1)
        print(k,'본전 소매',round(hi),'본전 원가',round(VAR[k]-c))
    # 북미를 보는 길 (설계가 받는 깎기 −14, 간이 금형 118만·부품 +8; 북미 조립은 관세 0·운임 절반 가정, 현지 라인 투자는 안 셈)
    F2=118e4/5+5e4; c=14-8
    a={k:row(k,NEW[k],c) for k in Q}; d={k:round(v['한 대 남는 돈']) for k,v in a.items()}; loc={k:round(v['한 대 남는 돈']-v['관세']-v['해상운임']/2) for k,v in a.items()}
    t=lambda u,q:round((sum(u[k]*q[k] for k in q)-F2)/1e4,1)
    print('깎고 간이 금형',d,'네 시장',t(d,Q),'한국·호주',t(d,dict(KR=800,AU=250)),'| 북미 조립',loc,'북미만',t(loc,dict(US=1500,CA=200)),'네 시장',t({**d,'US':loc['US'],'CA':loc['CA']},Q),'미국만 본전 대수',round(F2/loc['US']) if loc['US']>0 else None)
