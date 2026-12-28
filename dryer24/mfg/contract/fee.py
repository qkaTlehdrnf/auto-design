# 위탁 가공비와 연 비용 다시 계산 (어림, 견적 아님)
WAGE=121126/8; FX=1450; LOAD=1.6           # 중소제조업 생산직 평균 일급 (2026-11 보도), 환율·부대비 배수는 가정
std=2127/3600; paid=std/.85/.94*1.08       # 표준 35.5분, 효율 85 %, 균형 94 %, 모델 바꿈·교육 8 %
for n,burden,mat,small in(('낮음',1.35,.15,1.0),('가운데',1.6,.20,1.1),('높음',1.9,.25,1.25)):
    r=WAGE*LOAD*burden/FX; a=paid*r; m=mat*r
    print(n,'임율 $/h',round(r,1),'조립·시험',round(a,1),'자재 취급',round(m,1),'소모품·재작업 1.5','소량 가산',small,'합',round((a+m+1.5)*small,1))
print('사는 시간 h/대',round(paid,2))
EQ=470880/5; STAFF=200000; AUD=15000; CAL=10000; AREA=90000
LAB={8383:32.2,9250:32.2,14800:30.1}
for V in LAB:
    own=LAB[V]*V+1.025e6; ref=LAB[V]*V+5e5
    print(V,'지금 모델(간접비 그대로)',round(own/1e4,1),'간접비 맞춤 가정',round(ref/1e4,1),{f:round((f*V+EQ+STAFF+AUD+CAL+AREA)/1e4,1) for f in(31,39,48)},'대당 설비',round(EQ/V,1),'관리 3명',round(STAFF/V,1))
    print('   맞춤 가정과 같아지는 가공비',round((ref-EQ-STAFF-AUD-CAL-AREA)/V,1))
print('첫해 약정 1만대, 3,400대 판매 때 미달 부담 만$',round((10000-3400)*39/1e4,1))
