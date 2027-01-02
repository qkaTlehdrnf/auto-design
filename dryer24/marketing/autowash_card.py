import sys
sys.path.insert(0,'/mnt/project-files/dryer24/marketing')
LO,HI=2.1+.06,2.9+.2   # 구매 round2 (01-01 20:5x 둘째 고침) + 인증 시험비, 연 만 $
import latest_levers as V, stack_base as S
K=S.keep(1);q={m:V.Q[1399,2][m]*K[m] for m in('AU','EU','UK')};FX=dict(EU=1.16,UK=1.33,AU=.66)
n=sum(q.values());b={m:V.con(m,V.P0(m),0,2) for m in q}
print({m:round(x) for m,x in q.items()},round(n),b)
def gain(wp,cost,kq=1,ms=q):
  return sum(q[m]*kq*(V.con(m,V.P0(m)+wp/FX[m],0,2)-cost)-q[m]*b[m] for m in ms)/1e4
for m in q: print(m,'소매 1$당',round(V.con(m,V.P0(m)+100/FX[m],0,2)-b[m],1),'/100')
for c in(8.5,11.6):
  print(c,{wp:round(gain(wp,c),1) for wp in(0,10,15,20,25,30,40,50,75,110)},'값 그대로 판매 +5%',round(gain(0,c,1.05),1),'+10%',round(gain(0,c,1.1),1),'웃돈40 판매 -10%',round(gain(40,c,.9),1))
S0=sum(q[m]*(V.con(m,V.P0(m)+1/FX[m],0,2)-b[m]) for m in q)
print('연 만 $ /소매1$',S0/1e4,'본전 웃돈',[round(x*1e4/S0,1) for x in(LO,HI)],[round(S0*w/1e4-(LO+HI)/2,1) for w in(0,20,40,110)], {w:(round(S0*w/1e4-HI,1),round(S0*w/1e4-LO,1)) for w in(0,20,40,110)})
# 안 넣어서 판매가 줄면: 잃는 대수 x 대당손해는 오히려 이득
ms=['AU','EU'];S1=sum(q[m]*(V.con(m,V.P0(m)+1/FX[m],0,2)-b[m]) for m in ms)
print('영국 웃돈 0, 호주·유럽만',{w:(round(S1*w/1e4-HI,1),round(S1*w/1e4-LO,1)) for w in(20,40,110)})
