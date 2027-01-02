"""27인치 건조기 (지금 pnl27) 와 27인치 세탁기 (구매 345 $, 금형 280~300만) 연 손익. 대수는 가정. 어림.
쓰는 법: dryer27/cost 를 /tmp/w 에 복사한 뒤 그 폴더에서 돌릴 것."""
import sys,json
sys.path.insert(0,'/tmp/w')
import pnl27 as p
def d(pr,q,cut=0):
  o={m:p.row(m,pr.get(m))[0]['한대남는돈']+cut for m in q}
  t=sum(o[m]*q[m] for m in q)-p.FIX; n=sum(q.values()); return round(t/1e4,1),{m:round(x) for m,x in o.items()},'절감',round(-t/n)
print('새 금형',p.c.NEWTOOL,'고정',p.FIX,'DV',p.DV)
for us in(1299,1399):
  for cut in(0,24,41):
    print('건조기27 미·캐·호',us,'깎기',cut,d({'미국':us,'캐나다':1399,'호주':2199},{'미국':1500 if us==1299 else 1300,'캐나다':150,'호주':200},cut))
  print(' 호주 없이',d({'미국':us,'캐나다':1399},{'미국':1500 if us==1299 else 1300,'캐나다':150}))
mt=json.load(open('/mnt/project-files/washer/market_terms.json'));M=mt['M'];F=mt['FX'];W=mt['WAR']
def w(k,P,var):
  a=M[k];net=P*F[a['cur']]/(1+a['vat']);war=0 if k in('EU','UK','AU') else W[k];na=6 if k in('US','CA') else 0;fr=a['fr']*1.52
  return net*(1-a['mg']-a['mkt'])-(a['log']-war)-(5 if k=='KR' else 10)-war-fr-a['duty']*(var+fr+na)*1.1-var-na
PR=dict(US=949,CA=1299,KR=840000,AU=1299)
for var in(330,345,360): print('세탁기27',var,{k:round(w(k,P,var)) for k,P in PR.items()},'US1049',round(w('US',1049,var)))
Q=dict(US=1500,CA=300,KR=1500,AU=300)
for nm,q in(('네 시장',Q),('한국·캐나다·호주',{k:Q[k] for k in('CA','KR','AU')})):
  for mul in(1,3):
    c=sum(w(k,PR[k],345)*q[k]*mul for k in q); n=sum(q.values())*mul
    print(nm,n,'금형 전',round(c/1e4,1),[round((c-t/5-5e4)/1e4,1) for t in(280e4,300e4)],'대당 모자람',[round((t/5+5e4-c)/n) for t in(280e4,300e4)])
