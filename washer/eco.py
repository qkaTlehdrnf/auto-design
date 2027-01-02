"""eco 40-60 제어표와 에너지·물 어림 (손 계산, 세탁 성능 Iw 모델 없음). 2차 성능 판정 (perf/perf_judgment_0101.md 끝) 의 가정 세 묶음으로 셈.
빨래 밖 물은 CAD 에서 잼 (water.py: z200 까지 3.2 L + 배수 호스·거름망 0.5). python3 eco.py -> eco.json"""
import json,os
from spec import CAP
H=os.path.dirname(os.path.abspath(__file__))
SCE=-0.0025*CAP**2+0.0846*CAP+0.392; A=-0.0391*CAP+0.6918; B=-0.0109*CAP+0.3582; W=(A,B,1-A-B)
# 짐 kg, 본세탁 C, 세탁 분, 드럼 도는 비율, rpm, 담금 헹굼 번, 뿌림 헹굼 번, 끝 탈수 분, 전체 분
T2=[(10.0,31,150,.60,48,3,0,12,236),(5.0,27,112,.55,50,3,0,10,178),(2.5,23,110,.50,52,3,0,9,172)]      # 2차 표
T3=[(10.0,28,165,.60,48,2,1,12,236),(5.0,25,120,.55,50,2,1,10,174),(2.5,23,116,.50,52,2,1,9,174)]      # 3차 표 (세탁 분에 데우기 포함: 10 kg 0.50 kWh 는 2 kW 로 약 15분, 반 짐 여유 6분)
T5=[(10.0,28,168,.60,48,3,0,12,239),(5.0,25,126,.55,50,3,0,10,180),(2.5,23,122,.50,52,3,0,9,180)]      # 5차 표 (성능 판정 eco5): 시간은 한도 가까이 (239/180), 헹굼 담금 3
FIT=1.05      # 시판 6종 라벨에 맞춘 값 = 좋은 쪽 x 1.05 (에너지만; 물 셈은 라벨보다 작게 나와 안 씀)
# 머금는 물 L/kg, 빨래 밖 물 L, 중간 탈수 뒤 남는 물 L/kg, 통 열손실 W/K, 세탁 전력 W
S={'좋은 쪽':(1.9,3.5,.70,0.,87),'안전하게 (성능 부서)':(2.2,3.7,.90,4.,87),'나쁜 쪽':(2.5,5.0,.90,4.,110)}
SPR=(.5,1.0)      # 뿌림 한 번: 빨래 kg 마다 0.5 L + 1 L (탈수하며 새 물을 뿌림)
def run(T,s,ua=None):
    soak,free,keep,UA,Pw=s; UA=UA if ua is None else ua; R=[]
    for m,Tw,tw,du,rpm,nd,ns,ts,tt in T:
        eh=((soak*m+free)*4.186+1.4*m+9*.5+8*1.7)*(Tw-15)/3600; el=UA*max(Tw-23,0)*tw/60/1000
        em=Pw*du*(tw+(nd+ns)*9)/60/1000; es=.025+.025*m/10; ec=.03*tt/236
        w=soak*m+free+nd*((soak-keep)*m+free)+ns*(SPR[0]*m+SPR[1])
        c=15.*keep*m/(soak*m+free)*(keep*m/(soak*m+free))**nd*(1-.7*SPR[0]/(SPR[0]+keep))**ns      # 남는 세제 g/kg: 15 g/kg 넣고 고르게 섞인다고 봄, 뿌림은 70 % 만 섞임
        R.append(dict(짐=m,본세탁_C=Tw,세탁_분=tw,드럼_비율=du,rpm=rpm,담금_헹굼=nd,뿌림_헹굼=ns,전체_분=tt,가열=round(eh,3),열손실=round(el,3),모터=round(em,3),합=round(eh+el+em+es+ec,3),물_L=round(w,1),남는_세제_g_kg=round(c,2)))
    EW=sum(a*r['합'] for a,r in zip(W,R)); WW=sum(a*r['물_L'] for a,r in zip(W,R)); return R,dict(EW=round(EW,3),EEI=round(100*EW/SCE,1),WW=round(WW,1))
if __name__=='__main__':
    out={}
    for tn,T in (('2차 표',T2),('3차 표',T3),('5차 표',T5)):
        for n,s in S.items(): R,q=run(T,s); out[f'{tn}, {n}']=dict(표=R,합=q); print(tn,n,q,[r['물_L'] for r in R],[r['남는_세제_g_kg'] for r in R])
    R,q=run(T5,S['좋은 쪽']); f=dict(EEI=round(q['EEI']*FIT,1),kWh=[round(r['합']*FIT,2) for r in R],물_계획_평균_L=50,물_가장_나쁜_L=52.5,물_목표_L=[46,48]); out['5차 맞춘 값']=f; print('5차 맞춘 값',f)
    for n,s in S.items(): print('3차 + 수조 단열 2.5 W/K',n,run(T3,s,min(s[3],2.5))[1])
    print('한도: A 52, B 60, 물 %.1f L, 시간 %.0f / 180 분'%(2.25*CAP+30,137+10.2*CAP))
    json.dump(out,open(H+'/eco.json','w'),ensure_ascii=False,indent=1)
