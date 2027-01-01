# 냉매가 빠졌을 때 압축기 몸통이 과열 차단 (비교기 115±3 °C, 가장 낮은 쪽 112) 에 닿는지. 성능 r1231e 의 토출·압축기 켜짐 기록을 넣은 한 덩어리 열 모형 (전장, 측정 없음, 열전달 값은 모두 가정)
import csv, itertools, sys
R={}
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')):
    q=R.setdefault(r['경우'],[]); q.append((float(r['분']),float(r['압축기']),float(r['토출_C']) if r['토출_C'] else (q[-1][2] if q else 25.)))   # 멈춘 동안은 빈칸
G=list(itertools.product((2,5,10,20),(1.5,3),(0,20,50),(.3,.45,.55),(7,10)))   # 가스-몸통 W/K (냉매가 적으면 2 까지), 몸통-주변 W/K, 가스로 안 가는 전동기 열 W, 모듈 공기, 몸통 kg
for name,tr in R.items():
    amb=35. if '35C' in name else 23.; top=[]
    for UAg,UAa,P,k,m in G:
        s=amb; a=amb; pk=0; tp=0; t112=None
        for (t0,on,d),(t1,_,_) in zip(tr,tr[1:]):
            n=max(1,int((t1-t0)*2))
            for _ in range(n):
                dt=(t1-t0)*60/n; a+=(amb+k*(d-amb)-a)*dt/900; s+=((UAg if on else 1.)*(d-s)-UAa*(s-a)+(P if on else 0))*dt/(m*480)
                if s>pk: pk=s
            if t112 is None and s>=112: t112=t1
        top.append((pk,t112,UAg,UAa,P))
    v=sorted(x[0] for x in top); f=[x for x in top if x[1] is not None]; off=sum(1 for (a,b) in zip(tr,tr[1:]) if a[1]>0 and b[1]==0)
    print(f"{name}: 토출 최고 {max(x[2] for x in tr):.0f}, 정지 {off}번, 몸통 최고 중앙값 {v[len(v)//2]:.0f}, 가장 높은 값 {v[-1]:.0f}, 112 °C 에 닿은 가정 {len(f)}/{len(top)}"+(f", 가장 이른 때 {min(x[1] for x in f):.0f}분 (UAg, UAa, P = {min(f,key=lambda x:x[1])[2:]})" if f else ''))
