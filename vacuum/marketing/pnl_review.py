"""구매 json 을 읽으므로 지금 돌리면 10판 값 (원가 95) 이 나옴; review.md 5절은 앞 값 97. VS1 손익을 마케팅 값 + 구매 원가로 다시 셈 (vcalc.py 와 같은 식). python3 -B pnl_review.py
대수·판촉·나눔 비율은 어림, 견적 없음."""
import json,os
H=os.path.dirname(os.path.abspath(__file__))
J=json.load(open(H+'/../purchasing/cost_vs1_0101.json'))
VAR,VR,TGT=J['variable_with_overhead'],J['variable_with_overhead_range'],J['purchasing_target']
TOOL=J['tooling_mid']/J['amortize_years']; RD,CERT=3.0e6/4,.35e6/3
FX=dict(US=1,CA=.72,KR=1/1340,AU=.66,EU=1.16,UK=1.33)
# 부가세, 유통, 배송, 보증, 운임, 관세
M=dict(US=(0,.30,7,.03,2.0,.125),CA=(0,.30,9,.03,2.2,0),KR=(.10,.25,4,.02,0,0),AU=(.10,.28,8,.03,2.4,0),EU=(.20,.28,6,.03,2.2,0),UK=(.20,.28,6,.03,2.3,0))
SH=dict(US=.35,CA=.05,KR=.15,AU=.07,EU=.28,UK=.10)
DES=dict(US=399,CA=529,KR=549000,AU=629,EU=399,UK=349)
REC=dict(US=279,CA=359,KR=329000,AU=399,EU=259,UK=229)
def con(m,P,mkt=.10,var=VAR,ret=.05,duty=None):
    v,mg,log,war,fr,d=M[m]; d=d if duty is None or m!='US' else duty
    R=P*FX[m]; n=R/(1+v)
    o=dict(소매가=R,부가세=-(R-n),유통=-n*mg,판촉=-n*mkt,배송=-log,반품=-n*ret,보증=-n*war,운임=-fr,관세=-d*var*1.15,원가=-var)
    o['남는 돈']=sum(o.values()); return o
def mix(P,**k): return sum(SH[m]*con(m,P[m],**k)['남는 돈'] for m in M)
def fix(ga=4e6): return TOOL+RD+CERT+ga
V=(10e3,20e3,40e3,80e3,120e3)
def row(n,c,f): print(f"{n:38s} 대당 {c:6.1f} 본전 {f/c if c>0 else float('nan'):9.0f}대 |",*[f"{(c*v-f)/1e4:6.0f}" for v in V])
if __name__=='__main__':
    c=mix(DES,var=80.7); print('설계 재현(-72,390,852):',[round((c*v-(1.9e6/4+RD+CERT+4e6))/1e4) for v in(40e3,80e3,120e3)])
    print('고정비',fix(),'관리비 100만이면',fix(1e6),'| 만$/년 @',V)
    row('설계값 판촉10 구매원가',mix(DES),fix())
    row('설계값 판촉20',mix(DES,mkt=.2),fix())
    for mk in(.10,.15,.20): row(f'권고값 판촉{mk}',mix(REC,mkt=mk),fix())
    for var in(*VR,TGT,70,60): row(f'권고값 판촉.15 원가{var}',mix(REC,mkt=.15,var=var),fix())
    row('권고값 .15 원가90 관리비100만',mix(REC,mkt=.15,var=TGT),fix(1e6)); row('권고값 .15 구매원가 관리비100만',mix(REC,mkt=.15),fix(1e6))
    row('권고값 .15 관세15%',mix(REC,mkt=.15,duty=.15),fix())
    for nm,P,mk in(('설계값 판촉10',DES,.10),('권고값 판촉15',REC,.15)):
        print(nm); [print(' ',m,{k:round(x) for k,x in con(m,P[m],mkt=mk).items()}) for m in M]
    for v in(20e3,80e3): print('고정비 대당',v,{k:round(x/v,1) for k,x in dict(금형=TOOL,개발=RD,인증=CERT,관리=4e6).items()})
    rev=sum(SH[m]*REC[m]*FX[m] for m in M); print('평균 소매',round(rev),'8만대 소매액 M$',rev*.08,'세계 비중',rev*80e3/4.24e9,'미국 28천/177만',28/1772.7)
    print('--- 관리비 두 줄 (가정): 혼자 400 / 다섯 제품 80 / 둘만 200')
    for nm,P,mk,var in(('권고값 판촉15 구매원가',REC,.15,VAR),('권고값 판촉15 원가90',REC,.15,TGT),('권고값 판촉15 원가70',REC,.15,70),('권고값 판촉15 원가60',REC,.15,60),('설계값 판촉10 구매원가',DES,.10,VAR),('설계값 판촉20 구매원가',DES,.20,VAR)):
        for ga in(4e6,8e5,2e6): row(f'{nm} 관리{ga/1e4:.0f}',mix(P,mkt=mk,var=var),fix(ga))
