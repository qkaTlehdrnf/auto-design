"""서비스) 24인치 세탁기 W10 2차: 부품마다 떼고 다시 다는 시간, 여섯 시장 보증비. python3 time_warranty.py -> time_warranty.json, .md. 계산값이지 실측이 아님.
시간 자: 건조기 disasm.py 와 같음 (나사 20초, M6 이상 30, 혀·클립 12, 커넥터 15), 호스 30 (집게까지), 떼고 다시 다는 값. 길과 나사 수는 CAD (check5.py, check6.py).
근거 있는 입력: 첫해 방문율 24인치 세탁기 5.72 % (GE 3.20, Miele 6.45, Bosch 7.75, 미국 Yale Appliance, 2025-11~2026-10 판매분 https://blog.yaleappliance.com/most-reliable-compact-washers).
  고장 몫은 오스트리아 수리 업체 2016년 진단 수 (평균 12년 넘은 제품, 솔 모터 시절. https://pmc.ncbi.nlm.nih.gov/articles/PMC6472650/) 에서 탄소 솔을 뺀 것. 새 제품의 몫과 다를 수 있음.
  영국 Which? 는 드럼·베어링을 모든 고장의 12 % 로 적음 (Bosch 면, https://www.which.co.uk/reviews/washing-machines/article/which-washing-machine-brand/bosch-washing-machines-rated).
가정: 공임·방문비·배송은 건조기 warranty.py, 2년째부터 첫해의 70 %, 해마다 4 % 잃음, 현장은 계산 시간의 1.5배, 두 번째 방문 30 %. 방문율에 고장 아닌 방문도 든 것으로 봄 (건조기는 따로 더했음)."""
import json,os
H=os.path.dirname(os.path.abspath(__file__)); S,M6,C,E,W=20,30,12,15,30
# 공통 묶음 (초)
PULL=240                      # 플러그, 물 잠금, 앞으로 당김, 되돌려 수평 맞춤 (손 값 어림)
DRAIN=180                     # 작은 호스로 남은 물 빼기
TEST=600                      # 물 넣어 샘 보고 배수·탈수 (새는 곳을 건드린 일만)
KICK=5+2*C; TOPP=40+2*S; REARP=60+12*S; UI=30+2*S+2*E; DRW=10
DOOR=40+4*S                   # 경첩 나사 넷, 문 (4.8 kg) 을 떼고 높이 다시 맞춤
GLIP=90                       # 문 고무 앞 테두리 (철사 띠) 빼고 끼움
FRONT=PULL+KICK+TOPP+UI+DRW+GLIP+2*S+120+2*E     # 앞판: 지금 CAD 는 16 mm 들어야 해서 윗판·조작부·서랍까지 뗌
FRONT2=KICK+GLIP+2*S+120+2*E                     # 앞판을 내려서 빼게 바꾸면
BELT=40
REP=dict(  # 이름: (몫 셈에 쓰는 진단 수, 지금 CAD 초, 고친 뒤 초, 부품값 $ (cost.py), 일의 내용)
 배수펌프=(24,PULL+DRAIN+KICK+300+3*S+2*W+W+2*E+60+TEST, DRAIN+KICK+3*S+2*W+W+2*E+60+TEST,5.9,'지금: 나사 셋이 바닥 밑 → 75 kg 을 뒤로 눕힘 (5분, 두 사람)'),
 걸린것=(25,DRAIN+KICK+90,DRAIN+KICK+90,0,'거름망 청소, 고객도 할 수 있음'),
 문잠금=(20,GLIP+2*S+E+60,GLIP+2*S+E+60,2.6,'문 열고 고무 앞 테두리만 뺌'),
 문_경첩_고무=(21,DOOR+GLIP+120,DOOR+GLIP+120,8.,'고무는 앞판을 안 떼고 문만 떼면 나옴'),
 댐퍼_스프링=(30,.5*(FRONT+4*C+60)+.5*(PULL+REARP+4*C+60),.5*(FRONT2+4*C+60)+.5*(PULL+REARP+4*C+60),2.5,'앞 둘은 앞판, 뒤 둘은 뒤판'),
 베어링_축실=(19,PULL+DRAIN+REARP+BELT+3*M6+E+60+4*C+4*C+4*W+15*S+300+30+900+60+TEST,)*1,
 기판=(19,PULL+TOPP+4*C+10*E+60,PULL+TOPP+4*C+10*E+60,19.8,'윗판 떼고 뚜껑 여니 위로 나옴'),
 급수밸브=(17,PULL+REARP+TOPP+2*S+180+2*W+3*E+60+TEST,PULL+TOPP+2*S+2*W+3*E+60+TEST,3.9,'지금: 나사 둘이 뒤 가로대 접은 면에 가림 (굽은 공구 3분)'),
 모터=(18,PULL+REARP+BELT+3*M6+E+60,PULL+REARP+BELT+3*M6+E+60,22.5,'뒤판만'),
 히터_온도=(15,DRAIN+FRONT+S+3*E+60+TEST,DRAIN+FRONT2+S+3*E+60+TEST,4.5,'앞판'),
 호스_배수=(11,PULL+DRAIN+REARP+2*W+TEST,PULL+DRAIN+REARP+2*W+TEST,2.5,'뒤판'),
 벨트=(5,PULL+REARP+BELT,PULL+REARP+BELT,1.7,'뒤판 (몫은 가정, 자료에 없음)'),
 통_드럼=(6,0,0,0,'제품 교환'))
t=REP['베어링_축실'][1]; REP['베어링_축실']=(19,t,t,12.,'뒤에서만. 뒤 반쪽 13.7 kg, 작업대 일 15분 포함')
N=sum(v[0] for v in REP.values())
R=dict(미국=(120,1.5,1.5,74,.25,175,1),캐나다=(120,1.5,1.5,79,0,160,1),한국=(25,.5,1.2,0,0,30,1),호주=(93,1.2,1.5,42,0,115,2),유럽=(93,1.2,1.5,44,0,90,2),영국=(93,1.2,1.5,47,0,82,2))  # 방문, 분당 공임, 부품 곱, 배, 관세, 집까지 교환, 보증 해
VAR=json.load(open(os.path.join(H,'../../../washer/cost.json')))['VAR']; RATE=.0572
LAW=dict(호주={3:1.},영국={1:1.},유럽={0:.688,1:.237,3:.074})   # 2년 뒤 법정으로 더 고쳐 주는 해 (statutory.py)
Q=json.load(open(os.path.join(H,'../../../washer/cost.json')))['Q']; QK=dict(미국='US',캐나다='CA',한국='KR',호주='AU',유럽='EU',영국='UK')
def one(k,i):
    v,l,pk,sh,du,sw,_=R[k]; swap=VAR*(1+du*1.1)+sh+sw+.5*v; o={}
    for n,(w,a,b,p,_m) in REP.items():
        m=(a,b)[i]/60; c=swap if n=='통_드럼' else v*1.3+l*(20+1.5*m)+pk*p; o[n]=(w/N,min(c,swap))
    return o
def war(k,i,mult): s=sum(w*c for w,c in one(k,i).values()); y=R[k][6]; return RATE*mult*s*sum((1 if j==1 else .7)*.96**(j-1) for j in range(1,y+1)),s
def law(k,i,mult,claim):
    s=war(k,i,1)[1]; return sum(f*sum(RATE*mult*.7*.96**(y-1)*s*claim for y in range(3,3+n)) for n,f in LAW.get(k,{}).items())
out=dict(분={n:[round(v[1]/60,1),round(v[2]/60,1)] for n,v in REP.items()},시장={})
for k in R: out['시장'][k]=dict(한건평균=round(war(k,0,1)[1]),회사보증={m:[round(war(k,i,m)[0],1) for i in(0,1)] for m in(1,2,3)},법정추가=[round(law(k,0,2,.5),1),round(law(k,0,3,1.),1)],베어링한건=round(one(k,0)['베어링_축실'][1]),펌프한건=[round(one(k,i)['배수펌프'][1]) for i in(0,1)])
T=lambda ks,m,l:round(sum(Q[QK[k]]*(out['시장'][k]['회사보증'][m][0]+(out['시장'][k]['법정추가'][l] if l is not None else 0)) for k in ks)/1e4,1)
out['연만달러 호주유럽영국']={'시판품 수준':T(('호주','유럽','영국'),1,None),'새 제품 2배 + 법정 보통':T(('호주','유럽','영국'),2,0),'나쁨 3배 + 법정 높음':T(('호주','유럽','영국'),3,1)}
out['연만달러 모두']={'1배':T(R,1,None),'2배+법정':T(R,2,0),'3배+법정':T(R,3,1)}
json.dump(out,open(os.path.join(H,'time_warranty.json'),'w'),ensure_ascii=False,indent=1)
if __name__=='__main__': print(json.dumps(out,ensure_ascii=False,indent=1))
