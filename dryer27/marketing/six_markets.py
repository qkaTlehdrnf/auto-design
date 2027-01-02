"""27인치 여섯 시장 손익 (사용자 결정 2027-01-02 10:07 KST "여섯 시장 모두 설계"). 설계의 cost/pnl27.py 를 값·대수만 바꿔 셈. 실행: python3 -B six_markets.py"""
import sys,io,contextlib
sys.path.insert(0,'/mnt/project-files/dryer27/cost'); import pnl27 as p
P={'미국':1299,'캐나다':1399,'한국':790000,'호주':2199,'유럽':649,'영국':549}
Q={'미국':1500,'캐나다':150,'한국':500,'호주':200,'유럽':50,'영국':100}
LO={'미국':800,'캐나다':80,'한국':250,'호주':100,'유럽':25,'영국':50}
u=lambda m,pr=None:p.row(m,pr or P[m])[0]['한대남는돈']
def yr(pr=P,q=Q,cut=0,ms=None):
    ms=ms or list(q); n=sum(q[m] for m in ms); t=sum((u(m,pr[m])+cut)*q[m] for m in ms)-p.FIX; return round(t/1e4,1),n,round(-t/n)
if __name__=='__main__':
    print('원가',p.c.out['total27'],'고정비',p.FIX)
    for m in P: print(m,P[m],p.M[m][1],'우리 손',round(p.row(m,P[m])[0]['우리손']),'대당',round(u(m)),'대수',Q[m],'연 만$',round(u(m)*Q[m]/1e4,1),'설계 값',p.M[m][0],round(u(m,p.M[m][0])),'본전 소매',next(x for x in (P[m]*k/1000 for k in range(500,4000)) if u(m,x)>=0))
    T=['미국','캐나다','호주']
    for nm,a in (('보통',{}),('미국 1,399',dict(pr=dict(P,미국=1399))),('미국 1,199',dict(pr=dict(P,미국=1199))),('낮음',dict(q=LO)),('깎기 50.8',dict(cut=50.8)),('세 시장만',dict(ms=T)),('한국만 더',dict(ms=T+['한국'])),('유럽·영국만 더',dict(ms=T+['유럽','영국'])),('유럽·영국 설계 값',dict(pr=dict(P,유럽=799,영국=849)))): print(nm,yr(**a))
    # 자동 세척 (구매 24인치 값: 부품 5.26~6.38 $/대, 품번 .55~.95만, 금형 1.3~1.9만/5, 시험 .06~.2만)
    W=['호주','유럽','영국']; n=sum(Q[m] for m in W); F=(.55+.26+.06,.95+.38+.2); c=[a*n/1e4+f for a,f in zip((5.26,6.38),F)]
    s=sum(Q[m]*(u(m,P[m]*1.01)-u(m))/(P[m]*.01*p.M[m][2]) for m in W)
    print('세척 연',c,'대당',[x*1e4/n for x in c],'본전 웃돈 소매$',[x*1e4/s for x in c],'40$ 면 연',[40*s/1e4-x for x in c],'받는 비율',s/n,'40$ 본전 대수',[f*1e4/(40*s/n-a) for a,f in zip((5.26,6.38),F)])
