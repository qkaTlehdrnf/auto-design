"""서비스) 24인치 세탁기 문 고무만 바꾸는 시간과 보증비 차이 (2027-01-02). 계산값, 실측 아님. python3 -B gasket_time.py
한 단계의 초는 손으로 넣은 어림. 뒤 테 끼우기는 실물 모형 전이라 5분 (보통) / 20분 (생산기술 한도)."""
import json, time_warranty as T
OPEN=10; FC=45+45                  # 앞 테 빼고 끼움 (집게)
RC_OFF=60; OUT=60; CLEAN=90; SEAT=150; FOLD=40; FL=90; LEAK=600; PUT=PUT=60
base=OPEN+FC+RC_OFF+OUT+CLEAN+SEAT+FOLD+FL+PUT+LEAK+T.DRAIN+T.KICK
o={}
for n,rc in(('보통',300),('한도',1200)): o['앞판 둔 채 '+n]=round((base+rc)/60,1)
fp=T.FRONT-T.GLIP-T.KICK
o['앞판 뗌 (뒤 테 3분)']=round((base+180+fp)/60,1); o['앞판 뗌, 내려서 빼는 앞판이면']=round((base+180+T.FRONT2-T.GLIP-T.KICK)/60,1)
print('샘 확인 10분 포함',o)
for k in T.R:
    v,l,pk,sh,du,sw,y=T.R[k]; d=[]
    for m in o.values():
        add=l*1.5*(m-T.REP['문_경첩_고무'][1]/60); f=.5*21/T.N*T.RATE*2*sum((1 if j==1 else .7)*.96**(j-1) for j in range(1,y+1)); d.append(round(add*f,2))
    print(k,'한 건 더 드는 공임 $',[round(l*1.5*(m-T.REP['문_경첩_고무'][1]/60)) for m in o.values()],'대당 더함 $',d)
