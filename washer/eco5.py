"""5차 첫 과제: EU 에너지 A (EEI 52 이하) 와 물 길 (시간 239/180/180). 온도 셋 x 헹굼 셋 x 바꿈. eco.py 식, 견줌은 eco_check.py. -> eco5.json"""
import eco,json,os
S=eco.S; good,safe=S['좋은 쪽'],S['안전하게 (성능 부서)']
TE={'28/25/23 (지금)':(28,25,23),'31/27/23 (삼성 9 kg 급)':(31,27,23),'33/27/23':(33,27,23),'35/28/23 (보쉬 10 kg 급)':(35,28,23)}
RN={'담금 2 + 뿌림 1 (지금)':(2,1),'담금 2 + 뿌림 2':(2,2),'담금 3':(3,0)}
def T(t,r,du=(.60,.55,.50)): return [(m,a,x,d,rp,*r,ts,tt) for m,a,x,d,rp,ts,tt in zip((10.,5.,2.5),t,(168,126,122),du,(48,50,52),(12,10,9),(239,180,180))]
LV={'그대로':lambda s:s,
 '수조 바닥 물 줄이는 덩어리 (-0.8 L)':lambda s:(s[0],s[1]-.8,*s[2:]),
 '수조 둘레 단열 (열손실 2.5)':lambda s:(*s[:3],min(s[3],2.5),s[4]),
 '돌려 뿌리는 펌프 (본세탁 물 -0.3 L/kg)':lambda s:s}
def q(t,r,s,ws=0):
    R,a=eco.run(T(t,r),s)
    if ws:   # 본세탁 물만 줄임: 가열과 첫 물에서 뺌
        d=[ws*x['짐']*4.186*(x['본세탁_C']-15)/3600 for x in R]; a=dict(a,EW=a['EW']-sum(k*v for k,v in zip(eco.W,d))); a['EEI']=round(100*a['EW']/eco.SCE,1)
    return a
out={}
print('온도 x 헹굼: EEI 좋은/안전, 물 좋은/안전')
for tn,t in TE.items():
    for rn,r in RN.items():
        a,b=q(t,r,good),q(t,r,safe); out[f'{tn} | {rn}']=dict(좋은=a,안전=b); print(f"{tn:24s} {rn:18s} {a['EEI']} / {b['EEI']}   {a['WW']} / {b['WW']}")
print('바꿈 하나씩 (31/27/23, 담금 3, 안전):')
for n,f in LV.items():
    a=q((31,27,23),(3,0),f(safe),.3 if '펌프' in n else 0); out['바꿈 '+n]=a; print(f"  {n}: EEI {a['EEI']} 물 {a['WW']}")
# 온도 여유: 가득 짐 온도를 올리면 EEI 52 에 닿는 자리
for n,s in (('좋은',good),('안전',safe)):
    for k in range(280,420):
        if q((k/10,27,23),(3,0),s)['EEI']>52: print(n,'가득 짐 한도 온도',k/10,'(반 27, 4분의 1 23)'); out['가득 한도 '+n]=k/10; break
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/eco5.json','w'),ensure_ascii=False,indent=1)
