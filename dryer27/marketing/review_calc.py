import sys,io,contextlib,json
sys.path.insert(0,'/mnt/project-files/dryer27/cost')
import builtins
import pnl27 as p
# base
print('27 base',round(p.tot()/1e4,1),{m:round(p.row(m)[0]['한대남는돈']) for m in p.M})
def s27(price,q,cut=0,fix=p.FIX,cann=None):
    t=0;o={}
    for m,(a) in q.items():
        v=p.row(m,price.get(m))[0]['한대남는돈']+cut; o[m]=round(v); t+=v*a
    return round((t-fix)/1e4,1),o
B={'미국':1399,'캐나다':1499,'한국':1190000,'호주':1899}
print('no EU/UK, same',s27(B,{'미국':2000,'캐나다':250,'한국':900,'호주':500}))
MK={'미국':1299,'캐나다':1399,'한국':990000,'호주':1899}
for nm,q in [('보통',{'미국':1500,'캐나다':150,'한국':500,'호주':300}),('낮음',{'미국':800,'캐나다':80,'한국':250,'호주':150}),('3국',{'미국':1500,'캐나다':150,'호주':300})]:
  for pr in (MK,dict(MK,미국=1399)):
    r=s27(pr,q); n=sum(q.values()); print(nm,pr['미국'],n,r,'본전 절감',round(-r[0]*1e4/n),'50$',s27(pr,q,50)[0])
# washer
d=json.load(open('/mnt/project-files/washer/cost.json')); mt=json.load(open('/mnt/project-files/washer/market_terms.json')); VAR=d['VAR'];tool=d['tool'];M=mt['M'];FX=mt['FX'];W=mt['WAR']
def w(PR,Q,FIX,var=VAR):
  t=0;o={}
  for k,P in PR.items():
    a=M[k];pu=P*FX[a['cur']];net=pu/(1+a['vat']);war=0 if k in('EU','UK','AU') else W[k];na=6 if k in('US','CA') else 0;fr=a['fr']*1.05
    v=net*(1-a['mg']-a['mkt'])-(a['log']-war)-war-fr-a['duty']*(var+fr+na)*1.1-var-na
    o[k]=round(v);t+=v*Q[k]
  n=sum(Q.values());return o,round((t-FIX)/1e4,1),n,round((FIX-t)/n)
P0=dict(US=1049,CA=1249,KR=690000,AU=899,EU=499,UK=399);Q0=dict(US=5000,CA=800,KR=2000,AU=1000,EU=1500,UK=1500)
P1=dict(US=949,CA=949,KR=550000,AU=699,EU=399,UK=319)
Q1=dict(US=2500,CA=600,KR=1000,AU=500,EU=800,UK=800)
F0=tool/5+95e4
print('VAR',VAR,tool,F0)
for nm,P,Q in(('설계값',P0,Q0),('시장값 설계대수',P1,Q0),('시장값 보통대수',P1,Q1)):
  for fn,F in(('전부',F0),('더하는 몫 50',tool/5+50e4),('더하는 몫 30',tool/5+30e4),('금형 나눔',(tool-70e4)/5+30e4)):
    print(nm,fn,w(P,Q,F))
