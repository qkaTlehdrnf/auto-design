# 2027-01-01 고침: 아래 띠 17 $ 는 거둠. 띠 부품만은 1.4 (단가표) ~ 5.1 $ (구매 손 계산 d2_10kg_hand.md) 이고 둘째 앞면이 연 2.0만~3.2만 $ 라 손해.
"""시장별 사양안 계산. 24인치 건조기는 latest_levers/stack_base (3번 줄, 바닥 전용), 나머지는 pnl27·washer 식. 모두 어림."""
import sys,json
sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else '/mnt/project-files/dryer24/marketing')
import latest_levers as V, stack_base as S
MS=V.MS;K=S.keep(1);C=V.t.CONF
q={m:V.Q[1399,2][m]*K[m] for m in MS}; con=lambda m,P,cut=0,i=2:V.con(m,P,C+cut,i)
base={m:con(m,V.P0(m)) for m in MS}
print('24 건조기 대수',{m:round(x) for m,x in q.items()},'한 대 더',{m:round(x) for m,x in base.items()},'시장 합 만$',{m:round(base[m]*q[m]/1e4,1) for m in MS})
for e in(2,4):
  q2=q['US']*(1499/1399)**-e; print('미국 1,499 탄력성',e,round(q2),round((con('US',1499)*q2-base['US']*q['US'])/1e4,1))
FX=dict(EU=1.16,UK=1.33,AU=.66,CA=.72)
for wp in(0,40,110):
  g={m:con(m,V.P0(m)+wp/FX[m],-4*1.0)-base[m] for m in('EU','UK','AU')}
  print('자동 세척 웃돈',wp,{m:round(x) for m,x in g.items()},round(sum(g[m]*q[m] for m in g)/1e4-.3,1))
for m0 in(('EU','UK','AU','CA'),('EU','UK')):
  print('띠 없는 앞면 -17$',m0,round(sum(17*q[m] for m in m0)/1e4,1))
# 미국만 와이파이
for cost in(4.6,10.6): print('미국 와이파이 필요 판매 증가',cost,round(cost*1e4/base['US']/q['US']*100),'%')
# 세탁기
mt=json.load(open('/mnt/project-files/washer/market_terms.json'));M=mt['M'];F=mt['FX'];W=mt['WAR']
def w(k,P,var,fk=1.05,logx=0):
  a=M[k];net=P*F[a['cur']]/(1+a['vat']);war=0 if k in('EU','UK','AU') else W[k];na=6 if k in('US','CA') else 0;fr=a['fr']*fk
  return net*(1-a['mg']-a['mkt'])-(a['log']-war)-logx-war-fr-a['duty']*(var+fr+na)*1.1-var-na
for var in(330,370):
  print('27 세탁기 원가',var,{(k,p):round(w(k,p,var,1.52,10 if k!='KR' else 5)) for k,ps in dict(US=(949,1049),CA=(1099,1299),KR=(840000,890000,940000),AU=(1299,1499)).items() for p in ps})
